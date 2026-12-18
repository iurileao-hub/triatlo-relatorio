#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Confere out/poster.html com o mesmo Chromium da prévia (ferramenta de desenvolvimento).

Mede, no DOM renderizado: corpo mínimo de texto (24 px), texto fora da tela,
caixas de texto sobrepostas, fontes carregadas e blocos HTML mais altos que o
espaço reservado (data-h). Não altera o pôster: injeta um script numa cópia
temporária (out/_chk.html) e a apaga em seguida.
"""
import json, os, re, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(AQUI, ".."))
CHROME = "/srv/triatlo/assets/chromium/chrome-headless-shell-linux-arm64/chrome-headless-shell"

JS = r"""
<script>
(async () => {
  await document.fonts.ready;
  await new Promise(r => setTimeout(r, 600));
  const out = [];
  const svgTxt = new Set();
  document.querySelectorAll('svg text, svg tspan, svg textPath').forEach(el => {
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim()) { svgTxt.add(el); break; }
  });
  svgTxt.forEach(el => {
    const r = el.getBoundingClientRect();
    const m = el.getScreenCTM();
    const esc = m ? Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) : 1;
    const cs = getComputedStyle(el);
    out.push({tipo: 'svg', texto: el.textContent.trim().slice(0, 60), x: r.left, y: r.top, w: r.width, h: r.height,
              corpo: parseFloat(cs.fontSize) * esc, cor: cs.fill, familia: cs.fontFamily});
  });
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const p = n.parentElement;
    if (!p || !n.textContent.trim()) continue;
    if (p.closest('svg, script, style, noscript, title, #chk')) continue;
    const cs = getComputedStyle(p);
    const range = document.createRange(); range.selectNodeContents(n);
    for (const r of range.getClientRects()) {
      if (r.width < 1 || r.height < 1) continue;
      out.push({tipo: 'html', texto: n.textContent.trim().slice(0, 60), x: r.left, y: r.top, w: r.width, h: r.height,
                corpo: parseFloat(cs.fontSize), cor: cs.color, familia: cs.fontFamily});
    }
  }
  const faces = [];
  document.fonts.forEach(f => faces.push({familia: f.family.replace(/["']/g, ''), status: f.status, estilo: f.style}));
  const blocos = [...document.querySelectorAll('.blk')].map(b => {
    const r = b.getBoundingClientRect();
    return {x: r.left, y: r.top, w: r.width, h: r.height, max: parseFloat(b.dataset.h), texto: b.textContent.trim().slice(0, 40)};
  });
  const pre = document.createElement('pre'); pre.id = 'chk';
  pre.textContent = JSON.stringify({textos: out, faces, blocos});
  document.body.appendChild(pre);
})();
</script>
"""

def main():
    src = open(os.path.join(OUT, "poster.html"), encoding="utf-8").read()
    tmp = os.path.join(OUT, "_chk.html")
    open(tmp, "w", encoding="utf-8").write(src.replace("</body>", JS + "</body>"))
    perfil = tempfile.mkdtemp(prefix="chk-")
    try:
        r = subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                            "--window-size=7000,4950", "--virtual-time-budget=8000", "--allow-file-access-from-files",
                            f"--user-data-dir={perfil}", "--dump-dom", "file://" + tmp],
                           capture_output=True, text=True, timeout=180)
    finally:
        os.remove(tmp)
    m = re.search(r'<pre id="chk">(.*?)</pre>', r.stdout, re.S)
    if not m:
        print("falhou:", r.stderr[-500:]); return 1
    import html
    d = json.loads(html.unescape(m.group(1)))
    T = [t for t in d["textos"] if t["w"] > 0 and t["h"] > 0]
    W, H = 7000, 4950
    print(f"{len(T)} caixas de texto")
    peq = [t for t in T if t["corpo"] < 23.75]
    print("corpo < 24:", len(peq), [(t["texto"], round(t["corpo"], 1)) for t in peq[:8]])
    fora = [t for t in T if t["x"] < -2 or t["y"] < -2 or t["x"] + t["w"] > W + 2 or t["y"] + t["h"] > H + 2]
    print("fora da tela:", len(fora), [t["texto"] for t in fora[:8]])
    margem = [t for t in T if t["x"] < 150 or t["y"] < 150 or t["x"] + t["w"] > W - 150 or t["y"] + t["h"] > H - 150]
    print("a menos de 150 px da borda:", len(margem), [(t["texto"][:30], round(t["x"]), round(t["y"]), round(t["x"] + t["w"]), round(t["y"] + t["h"])) for t in margem[:12]])
    carregadas = {f["familia"] for f in d["faces"] if f["status"] == "loaded"}
    print("faces:", sorted((f["familia"], f["estilo"], f["status"]) for f in d["faces"]))
    sem = [t for t in T if t["familia"].split(",")[0].strip().strip("\"'") not in carregadas]
    print("texto em fonte não carregada:", len(sem), [(t["texto"][:30], t["familia"]) for t in sem[:6]])
    sobre = []
    cx = sorted(T, key=lambda t: t["x"])
    for i, a in enumerate(cx):
        for b in cx[i + 1:]:
            if b["x"] > a["x"] + a["w"]:
                break
            ix = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            iy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            if ix <= 0 or iy <= 0:
                continue
            menor = min(a["w"] * a["h"], b["w"] * b["h"])
            if menor > 0 and ix * iy / menor > 0.15 and a["texto"] != b["texto"]:
                sobre.append((a, b, ix * iy / menor))
    print("sobreposições:", len(sobre))
    for a, b, f in sobre[:40]:
        print(f"   {f:.2f}  [{a['texto'][:34]}] × [{b['texto'][:34]}]  @({round(b['x'])},{round(b['y'])})")
    # contraste (réplica do portão f): cor declarada × mediana do anel em volta da caixa
    png = os.path.join(OUT, "previa.png")
    if os.path.exists(png) and "-c" in sys.argv:
        raw = subprocess.run(["convert", png, "-depth", "8", "rgb:-"], capture_output=True).stdout
        def pix(x, y):
            i = (y * W + x) * 3
            return raw[i], raw[i + 1], raw[i + 2]
        def lum(c):
            f = lambda v: (v / 255) / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4
            return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
        baixos = []
        for t in T:
            m = re.match(r"rgba?\(([^)]+)\)", t["cor"] or "")
            if not m: continue
            pr = [float(v) for v in m.group(1).replace("/", ",").split(",")]
            if len(pr) > 3 and pr[3] < 0.99: continue
            x0, y0, x1, y1 = int(t["x"]) - 6, int(t["y"]) - 6, int(t["x"] + t["w"]) + 6, int(t["y"] + t["h"]) + 6
            passo = max(1, int((t["w"] + t["h"]) / 200))
            pts = []
            for xx in range(max(0, x0), min(W, x1), passo):
                for yy in (y0, y1):
                    if 0 <= yy < H: pts.append(pix(xx, yy))
            for yy in range(max(0, y0), min(H, y1), passo):
                for xx in (x0, x1):
                    if 0 <= xx < W: pts.append(pix(xx, yy))
            if not pts: continue
            pts.sort(key=lum)
            l1, l2 = sorted((lum(pr[:3]), lum(pts[len(pts) // 2])), reverse=True)
            cr = (l1 + 0.05) / (l2 + 0.05)
            if cr < 3.0:
                baixos.append((round(cr, 2), t["texto"][:40], t["cor"]))
        print("contraste < 3:", len(baixos), baixos[:12])
    print("blocos mais altos que o reservado:")
    for b in d["blocos"]:
        marca = "  <<<" if b["h"] > b["max"] + 1 else ""
        if marca or "-v" in sys.argv:
            print(f"   {b['texto'][:36]:38s} y={b['y']:.0f} h={b['h']:.0f} (max {b['max']:.0f}) fim={b['y'] + b['h']:.0f}{marca}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
