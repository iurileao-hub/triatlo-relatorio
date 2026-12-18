#!/home/ubuntu/.venv/bin/python
"""Triatlo · T2 · portões automáticos de uma execução.

Uso: portoes.py <pasta-da-execucao> [--json saida.json]

Roda FORA do sandbox (como ubuntu). Usa o mesmo Chromium do render oficial
(/srv/triatlo/assets/chromium) via Playwright do ~/.venv, sem rede.

Portões
  a renderiza        render oficial (render.sh) gera PNG não vazio          [decisivo]
  b tela             tela declarada é 4950x7000 ou 7000x4950                 [decisivo]
  c corpo_minimo     nenhum texto com corpo efetivo < 24 px (com transforms) [decisivo; só texto do DOM]
  d fora_da_tela     texto cortado pela borda ou fora da tela                [decisivo; só texto do DOM]
  e sobreposicao     caixas de texto que se sobrepõem                        [indicativo]
  f contraste        contraste WCAG aproximado texto × fundo (amostra)       [indicativo]
  g fontes           @font-face só de ../fontes/ e texto sem fonte de fallback [indicativo]

Limitações (declaradas no JSON): texto desenhado em <canvas> ou como <path> não é
visto pelos portões c–g; caixas de texto incluem a entrelinha (sobreposição usa
tolerância); contraste usa a cor declarada do texto e a mediana do anel em volta
da caixa (fundo com gradiente ou imagem fica impreciso).
"""
import json
import subprocess
import urllib.parse
import sys
from pathlib import Path

from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ASSETS = Path("/srv/triatlo/assets")
CHROME = ASSETS / "chromium/chrome-headless-shell-linux-arm64/chrome-headless-shell"
RENDER = ASSETS / "t2/render.sh"
TELAS = {(4950, 7000), (7000, 4950)}
CORPO_MIN = 24.0
TOL_BORDA = 2.0
TOL_SOBREP = 0.15      # fração da caixa menor
# E1 §3.2 (tabela única de contraste, a mesma dos juízes): corpo >= 48 px → 3:1; abaixo → 4,5:1 (WCAG).
# Corrigido em 02/12 antes de qualquer execução dos portões sobre o placar: até aqui o script aplicava 3:1 a tudo.
CORPO_GRANDE, CONTRASTE_GRANDE, CONTRASTE_NORMAL = 48.0, 3.0, 4.5


def contraste_min(corpo: float) -> float:
    return CONTRASTE_GRANDE if corpo >= CORPO_GRANDE else CONTRASTE_NORMAL

JS_COLETA = r"""
() => {
  const out = [];
  const visivel = (el) => {
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && parseFloat(cs.opacity || '1') > 0.05;
  };
  const corDe = (el, svg) => {
    const cs = getComputedStyle(el);
    return svg ? cs.fill : cs.color;
  };
  const familia = (el) => getComputedStyle(el).fontFamily;
  // SVG: elementos que contêm texto diretamente
  const svgTxt = new Set();
  document.querySelectorAll('svg text, svg tspan, svg textPath').forEach(el => {
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) { svgTxt.add(el); break; }
  });
  svgTxt.forEach(el => {
    if (!visivel(el)) return;
    const r = el.getBoundingClientRect();
    const m = el.getScreenCTM();
    const escala = m ? Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) : 1;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    out.push({tipo: 'svg', texto: el.textContent.trim().slice(0, 60), x: r.left, y: r.top, w: r.width, h: r.height,
              corpo: fs * escala, cor: corDe(el, true), familia: familia(el)});
  });
  // HTML: nós de texto fora de SVG, uma caixa por linha
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const p = n.parentElement;
    if (!p || !n.textContent.trim()) continue;
    if (p.closest('svg, script, style, noscript, title')) continue;
    if (!visivel(p)) continue;
    const fs = parseFloat(getComputedStyle(p).fontSize);
    const br = p.getBoundingClientRect();
    const escala = (p.offsetWidth > 0 && br.width > 0) ? br.width / p.offsetWidth : 1;
    const range = document.createRange(); range.selectNodeContents(n);
    for (const r of range.getClientRects()) {
      if (r.width < 1 || r.height < 1) continue;
      out.push({tipo: 'html', texto: n.textContent.trim().slice(0, 60), x: r.left, y: r.top, w: r.width, h: r.height,
                corpo: fs * escala, cor: corDe(p, false), familia: familia(p)});
    }
  }
  // @font-face declaradas e status
  const faces = [];
  document.fonts.forEach(f => faces.push({familia: f.family.replace(/["']/g, ''), status: f.status}));
  const srcs = [];
  const lerRegras = (regras, base) => {
    for (const r of regras) {
      if (r.type === CSSRule.FONT_FACE_RULE) srcs.push(r.style.getPropertyValue('src'));
      else if (r.cssRules) lerRegras(r.cssRules);
    }
  };
  for (const ss of document.styleSheets) { try { lerRegras(ss.cssRules); } catch (e) { srcs.push('ILEGIVEL'); } }
  const canvas = document.querySelectorAll('canvas').length;
  const imgs = [...document.querySelectorAll('img, image')].map(e => (e.getAttribute('src') || e.getAttribute('href') || e.getAttribute('xlink:href') || '').slice(0, 80));
  return {textos: out, faces, srcs, canvas, imgs};
}
"""


def rgb(css):
    import re
    m = re.match(r"rgba?\(([^)]+)\)", css or "")
    if not m:
        return None
    partes = [p.strip() for p in m.group(1).replace("/", ",").split(",")]
    try:
        r, g, b = (float(x) for x in partes[:3])
        a = float(partes[3]) if len(partes) > 3 else 1.0
    except ValueError:
        return None
    return (r, g, b, a)


def luminancia(c):
    def canal(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = c[:3]
    return 0.2126 * canal(r) + 0.7152 * canal(g) + 0.0722 * canal(b)


def contraste(c1, c2):
    l1, l2 = sorted((luminancia(c1), luminancia(c2)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def fundo_anel(img, x, y, w, h, W, H, m=6):
    pts = []
    x0, y0, x1, y1 = int(x) - m, int(y) - m, int(x + w) + m, int(y + h) + m
    passo = max(1, int((w + h) / 200))
    for xx in range(max(0, x0), min(W, x1), passo):
        for yy in (y0, y1):
            if 0 <= yy < H:
                pts.append(img.getpixel((xx, yy)))
    for yy in range(max(0, y0), min(H, y1), passo):
        for xx in (x0, x1):
            if 0 <= xx < W:
                pts.append(img.getpixel((xx, yy)))
    if not pts:
        return None
    pts.sort(key=lambda p: luminancia(p))
    return pts[len(pts) // 2]


def main():
    pasta = Path(sys.argv[1]).resolve()
    saida_json = None
    if "--json" in sys.argv:
        saida_json = Path(sys.argv[sys.argv.index("--json") + 1])
    res = {"pasta": str(pasta), "portoes": {}, "limitacoes": [
        "texto em <canvas> ou convertido em <path> não é visto pelos portões c–g",
        "caixas de texto incluem a entrelinha; sobreposição usa tolerância de 15% da caixa menor",
        "contraste usa a cor declarada do texto e a mediana do anel ao redor da caixa",
    ]}
    png = pasta / "out" / "render.png"
    # render DENTRO do sandbox do runner (home vazia, sem rede), igual ao da prévia
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "runner"))
    from sandbox import _base  # noqa: E402
    pr = subprocess.run(_base(pasta.parent, pasta) + ["--unshare-net", str(RENDER), str(pasta), str(png)],
                        capture_output=True, text=True)
    res["render_log"] = (pr.stdout + pr.stderr).strip()[-600:]
    tela_ok = pr.returncode not in (2, 3)
    res["portoes"]["tela"] = {"ok": tela_ok, "decisivo": True}
    if pr.returncode != 0 or not png.exists():
        res["portoes"]["renderiza"] = {"ok": False, "decisivo": True, "codigo": pr.returncode}
        return fim(res, saida_json)
    img = Image.open(png).convert("RGB")
    W, H = img.size
    est = ImageStat.Stat(img.resize((max(1, W // 10), max(1, H // 10))))
    desvio = sum(est.stddev) / 3
    res["portoes"]["renderiza"] = {"ok": desvio > 2.0, "decisivo": True, "desvio_padrao": round(desvio, 2), "tela": [W, H]}

    alvo = next(p for p in (pasta / "out/poster.svg", pasta / "out/poster.html") if p.exists())
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path=str(CHROME), args=["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files"])
        pg = nav.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        permitidos = (pasta, Path("/srv/triatlo/assets").resolve())

        def _rota(r):  # só arquivos da própria execução ou dos assets; nada da home, nada de rede
            u = r.request.url
            if u.startswith("file:"):
                alvo_f = Path(urllib.parse.unquote(urllib.parse.urlparse(u).path)).resolve()
                if any(alvo_f.is_relative_to(b) for b in permitidos):
                    return r.continue_()
            return r.abort()
        pg.route("**/*", _rota)
        pg.goto(alvo.as_uri(), wait_until="load")
        pg.evaluate("() => document.fonts ? document.fonts.ready.then(() => true) : true")
        pg.wait_for_timeout(1500)
        dados = pg.evaluate(JS_COLETA)
        nav.close()

    textos = [t for t in dados["textos"] if t["w"] > 0 and t["h"] > 0]
    res["n_textos_dom"] = len(textos)
    res["canvas"] = dados["canvas"]
    if dados["canvas"]:
        res["limitacoes"].append(f"{dados['canvas']} <canvas> na peça: texto desenhado nele não foi checado")

    peq = [t for t in textos if t["corpo"] < CORPO_MIN - 0.25]
    res["portoes"]["corpo_minimo"] = {"ok": not peq, "decisivo": True, "violacoes": len(peq),
                                      "exemplos": [{"texto": t["texto"], "corpo_px": round(t["corpo"], 1)} for t in peq[:8]]}
    fora = []
    for t in textos:
        if t["x"] < -TOL_BORDA or t["y"] < -TOL_BORDA or t["x"] + t["w"] > W + TOL_BORDA or t["y"] + t["h"] > H + TOL_BORDA:
            fora.append(t)
    res["portoes"]["fora_da_tela"] = {"ok": not fora, "decisivo": True, "violacoes": len(fora),
                                      "exemplos": [{"texto": t["texto"], "caixa": [round(t["x"]), round(t["y"]), round(t["w"]), round(t["h"])]} for t in fora[:8]]}

    sobre = []
    caixas = sorted(textos, key=lambda t: t["x"])
    for i, a in enumerate(caixas):
        for b in caixas[i + 1:]:
            if b["x"] > a["x"] + a["w"]:
                break
            ix = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            iy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if ix <= 0 or iy <= 0:
                continue
            menor = min(a["w"] * a["h"], b["w"] * b["h"])
            if menor > 0 and ix * iy / menor > TOL_SOBREP and a["texto"] != b["texto"]:
                sobre.append((a, b, ix * iy / menor))
    res["portoes"]["sobreposicao"] = {"ok": not sobre, "decisivo": False, "indicativo": True, "pares": len(sobre),
                                      "exemplos": [{"a": a["texto"], "b": b["texto"], "fracao": round(f, 2)} for a, b, f in sobre[:8]]}

    baixos, avaliados = [], 0
    for t in textos:
        c = rgb(t["cor"])
        if not c or c[3] < 0.99:
            continue
        f = fundo_anel(img, t["x"], t["y"], t["w"], t["h"], W, H)
        if not f:
            continue
        avaliados += 1
        cr = contraste(c, f)
        if cr < contraste_min(t["corpo"]):
            baixos.append((t, cr))
    res["portoes"]["contraste"] = {"ok": not baixos, "decisivo": False, "indicativo": True, "avaliados": avaliados,
                                   "abaixo_do_minimo": len(baixos), "tabela": "E1 §3.2: >=48 px 3:1; <48 px 4,5:1",
                                   "exemplos": [{"texto": t["texto"], "razao": round(cr, 2)} for t, cr in baixos[:8]]}

    srcs_fora = [s for s in dados["srcs"] if s and "fontes/" not in s]
    carregadas = {f["familia"] for f in dados["faces"] if f["status"] == "loaded"}
    genericas = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui"}
    sem_fonte = []
    for t in textos:
        prim = t["familia"].split(",")[0].strip().strip("\"'")
        if prim not in carregadas:
            sem_fonte.append(t)
    imgs_ext = [s for s in dados["imgs"] if s and not s.startswith("data:")]
    res["portoes"]["fontes"] = {"ok": not srcs_fora and not sem_fonte, "decisivo": False, "indicativo": True,
                                "faces_carregadas": sorted(carregadas), "src_fora_de_fontes": srcs_fora[:5],
                                "textos_em_fonte_nao_carregada": len(sem_fonte),
                                "exemplos": [{"texto": t["texto"], "familia": t["familia"][:60]} for t in sem_fonte[:5]],
                                "nota": "fonte genérica ou do sistema = fora da pasta fontes/" if any(
                                    t["familia"].split(",")[0].strip().strip("\"'") in genericas for t in sem_fonte) else ""}
    res["imagens_referenciadas"] = imgs_ext[:10]
    return fim(res, saida_json)


def fim(res, saida_json):
    decisivos = [v["ok"] for v in res["portoes"].values() if v.get("decisivo")]
    res["aprovado_nos_decisivos"] = all(decisivos) if decisivos else False
    txt = json.dumps(res, ensure_ascii=False, indent=2)
    if saida_json:
        saida_json.write_text(txt, encoding="utf-8")
    print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
