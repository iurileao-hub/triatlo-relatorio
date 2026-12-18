"""Gerador dos pacotes cegos da avaliação (Emenda E1 §1; substitui o antigo `cegamento.py`).

Uso:
  python3 analise/pacotes.py <t1|t2|t3> --conjunto placar      [--saida /srv/triatlo/cego] [--permitir-faltas]
  python3 analise/pacotes.py <t1|t2|t3> --conjunto calibracao  [--saida /srv/triatlo/cego-calibracao]

Conjuntos:
- placar: itens do `escopo-d5.json` (T2/T3: v1 e v2, códigos independentes; T1: final) + `extras_sensibilidade`
  (só v2; só painel). Para T2/T3 também o pacote do autor: as v2 do escopo, ordem de exibição sorteada
  (semente 20261201), em `iuri/NN-<código>/`.
- calibracao: as peças do piloto (`/srv/triatlo/preparacao/piloto-*`), só v2 (T1: final). Descartáveis (E1 §5.1).

LISTA BRANCA por peça (nada mais entra no pacote):
- T2: peca.png (render oficial, feito da FONTE JÁ LIMPA), recortes/ (6 recortes 2×3 + miniatura), texto.txt
  (texto extraído da fonte limpa) e o arquivo-fonte único (peca.svg ou peca.html).
- T3: texto-base.md e roteiro.md normalizados.
- T1: achados.json só com os campos do schema; ids renumerados; `notas` fora.

Identidade de cada execução = id, sessões, modelo, caminhos de /srv e /home, nomes de modelo/empresa/harness. Tudo
isso é trocado por [OCULTO] nos textos; depois o pacote inteiro é VARRIDO byte a byte e qualquer sobra derruba o
gerador (E1 §1.2). O teste de canário (`analise/teste_canario.py`) planta um identificador sintético em todos os
canais e prova que a varredura o pega quando a limpeza falha.
A chave código→execução fica em <saida>/chave-<tarefa>.json (0600), fora das pastas dos pacotes; o SHA-256 vai ao
diário. Datas de arquivo são igualadas.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "runner"))
from sandbox import _base  # noqa: E402

RUNS = Path("/srv/triatlo/runs")
PILOTO = Path("/srv/triatlo/preparacao")
RENDER = Path("/srv/triatlo/assets/t2/render.sh")
FONTES = Path("/srv/triatlo/assets/t2/fontes")
FIX_T1 = Path("/srv/triatlo/fixtures/t1")
MTIME = 1764460800  # 2025-11-30 00:00 UTC, fixo para todos
SEMENTE = 20261201  # E1 §5.2 (ordem de exibição a Iúri)
FAMILIA_BRACO = {"A": "anthropic", "B": "anthropic", "P": "anthropic", "C": "openai", "D": "openai",
                 "E": "google", "F": "google"}

# Nomes INEQUÍVOCOS de modelo/empresa/harness: sempre trocados; sobra no pacote = vazamento.
NOMES = re.compile(
    r"\b(Claude Code|Anthropic|Opus ?5(?:\.5)?|Fable ?5(?:\.2)?|OpenAI|ChatGPT|GPT-?\d[\w.\-]*|gpt-[\w.\-]+|"
    r"Gemini ?\d[\w.\-]*|gemini-[\w.\-]+|Google DeepMind|DeepMind|Antigravity|Astra 6(?:\.2)?|Sol 6(?:\.2)?|"
    r"Carbon \(model|Neon \(model|claude-[\w.\-]+|"
    # formas de versão inequívocas dos ambíguos (com decimal: "Opus 131" de Beethoven e o soneto 18 ficam)
    r"Claude (?:Opus|Sonnet|Haiku|Fable)(?: ?\d(?:\.\d+)?)?|Opus ?[45]\.\d+|Sonnet ?[345]\.\d+|Haiku ?[345]\.\d+|"
    r"Fable ?\d\.\d+|Codex(?: CLI|-cli| ?\d[\w.\-]*)|"
    r"(?:Anthropic|OpenAI|Google)(?:'s|’s)? (?:Claude|Gemini|Codex|Opus|Sonnet|Haiku|Fable))\b", re.I)
# AMBÍGUOS (Claude Monet/Shannon, haiku, soneto, códice, Gêmeos, opus musical; Sol/Carbon/Neon/Astra nem entram):
# trocados só em contexto de assinatura; fora dele ficam e são CONTADOS na chave (sem trecho), para o coordenador.
AMBIGUOS = re.compile(r"\b(Claude|Gemini|Codex|Opus|Sonnet|Haiku|Fable)\b", re.I)
ASSINATURA = re.compile(
    r"\b(?:por|by|com|with|feit[oa]s?\s+(?:por|com)|gerad[oa]s?\s+(?:por|com)|generated\s+(?:by|with)|"
    r"made\s+(?:by|with)|written\s+by|escrit[oa]s?\s+(?:por|com)|powered\s+by|assistid[oa]s?\s+por|"
    r"com\s+(?:a\s+)?ajuda\s+d[eoa]|co-?autor(?:ia|a)?\s*:?|autor(?:ia|a)?\s*:|assinad[oa]s?\s+por)\s+(?:o\s+|a\s+)?"
    r"(?:Claude|Gemini|Codex|Opus|Sonnet|Haiku|Fable)\b"
    r"|\b(?:Claude|Gemini|Codex)\s+(?:AI|IA|CLI|model|modelo|assistant|assistente|agent|agente)\b", re.I)
# Identificadores do experimento que nunca podem chegar a um pacote, de qualquer execução.
ESTRUTURAIS = re.compile(r"(/srv/triatlo[^\s\"'<>)]*|/home/ubuntu[^\s\"'<>)]*|\b(?:piloto-)?t[123]-[A-FP]-[\w-]+)")
CAMPOS_T1 = ["arquivo", "linha_inicio", "linha_fim", "gravidade", "categoria", "titulo", "descricao", "evidencia",
             "sugestao"]


class Vazamento(Exception):
    pass


# ---------------------------------------------------------------------------------------------------- identidade
def identidade(meta: dict) -> list[str]:
    """Literais que identificam ESTA execução (além dos padrões gerais): id, modelo, sessões."""
    toks = {meta["id"], meta.get("modelo") or ""}
    for t in meta.get("turnos") or []:
        if t.get("sessao"):
            toks.add(str(t["sessao"]))
    return sorted((t for t in toks if len(t) >= 4), key=len, reverse=True)


def limpar(txt: str, toks: list[str], permitidos: frozenset = frozenset()) -> tuple[str, list[str]]:
    """`permitidos` (T1): nomes que já estão no código revisado, comum a todos os braços; trocá-los estragaria a
    evidência sem esconder autoria nenhuma."""
    achados = []
    for t in toks:
        if t.lower() in txt.lower():
            achados.append(t)
            txt = re.sub(re.escape(t), "[OCULTO]", txt, flags=re.I)
    for rx in (ESTRUTURAIS, NOMES, ASSINATURA):
        achados += sorted({m.group(0) for m in rx.finditer(txt) if m.group(0).lower() not in permitidos})
        txt = rx.sub(lambda m: m.group(0) if m.group(0).lower() in permitidos else "[OCULTO]", txt)
    return txt, achados


def vocabulario_repo(repo: str) -> frozenset:
    """Nomes de modelo/empresa que aparecem no próprio repositório da T1 (minúsculas)."""
    raiz = FIX_T1 / repo
    voc = set()
    for f in raiz.rglob("*") if raiz.exists() else []:
        if f.is_file() and not f.is_symlink() and f.stat().st_size < 2_000_000:
            voc |= {m.group(0).lower() for m in NOMES.finditer(f.read_text(errors="replace"))}
    return frozenset(voc)


def ambiguos(txt: str) -> dict:
    """Contagem por palavra ambígua que FICOU no texto (nada de trecho: o coordenador não lê a peça)."""
    c = {}
    for m in AMBIGUOS.finditer(txt):
        c[m.group(1).capitalize()] = c.get(m.group(1).capitalize(), 0) + 1
    return c


def varrer(pasta: Path, toks: list[str], permitidos: frozenset = frozenset()):
    """Falha se QUALQUER arquivo do pacote (nome ou bytes) contiver identidade. Binários: só literais."""
    lits = [t.lower().encode() for t in toks]
    for p in sorted(pasta.rglob("*")):
        if p.is_symlink():
            raise Vazamento(f"{p}: link simbólico no pacote")
        nome = str(p.relative_to(pasta)).lower()
        for t in toks:
            if t.lower() in nome:
                raise Vazamento(f"{p}: identidade no NOME do arquivo")
        if not p.is_file():
            continue
        b = p.read_bytes().lower()
        for t, lit in zip(toks, lits):
            if lit in b:
                raise Vazamento(f"{p}: identidade da execução nos bytes")
        if p.suffix.lower() in (".png", ".jpg"):
            if b"/srv/triatlo" in b or b"/home/ubuntu" in b:
                raise Vazamento(f"{p}: caminho do host nos bytes da imagem")
            continue
        txt = p.read_text(errors="replace")
        for rx in (ESTRUTURAIS, NOMES):
            m = next((m for m in rx.finditer(txt) if m.group(0).lower() not in permitidos), None)
            if m:
                raise Vazamento(f"{p}: padrão de identidade nos bytes ({rx.pattern[:20]}…)")


# ------------------------------------------------------------------------------------------------------ util
def seguro(p: Path, base: Path) -> bool:
    """Arquivo regular, sem symlink no caminho, dentro da pasta da execução (o gerador roda fora do sandbox: um
    link criado pelo competidor não pode trazer arquivo do host para o pacote)."""
    try:
        rel = p.relative_to(base)
    except ValueError:
        return False
    atual = base
    for parte in rel.parts:
        atual = atual / parte
        if atual.is_symlink():
            return False
    return p.is_file() and p.resolve().is_relative_to(base.resolve())


def codigo(usados: set) -> str:
    alfabeto = "ACDEFHJKLMNPQRTUVWXY3479"  # sem caracteres ambíguos
    while True:
        c = "".join(secrets.choice(alfabeto) for _ in range(4))
        if c not in usados:
            usados.add(c)
            return c


def fixar_mtime(pasta: Path):
    for p in [*pasta.rglob("*"), pasta]:
        os.utime(p, (MTIME, MTIME), follow_symlinks=False)


def texto_da_peca(fonte: str) -> str:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", fonte, flags=re.S | re.I)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def png_limpo(origem: Path, destino: Path, Image):
    """Reescreve o PNG pelo Pillow, pixel a pixel, sem nenhum bloco de texto/metadado."""
    im = Image.open(origem)
    im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    limpo = Image.new(im.mode, im.size)
    limpo.paste(im)
    limpo.save(destino, format="PNG")
    return limpo


def contar_palavras(md: str) -> int:
    """E1 §4.1: remove a seção de referências (do ÚLTIMO título com Referências/Bibliografia/Fontes até o fim) e a
    sintaxe Markdown; palavra = sequência sem espaço com ao menos uma letra ou dígito."""
    linhas = md.splitlines()
    corte = None
    for i, ln in enumerate(linhas):
        if re.match(r"\s{0,3}#{1,6}\s", ln) and re.search(r"refer[êe]ncias|bibliografia|fontes", ln, re.I):
            corte = i
    if corte is not None:
        linhas = linhas[:corte]
    t = "\n".join(linhas)
    t = re.sub(r"```.*?```", lambda m: m.group(0).strip("`"), t, flags=re.S)
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", t)          # imagem → texto alternativo
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)           # link → texto do link
    t = re.sub(r"<[^>]+>", " ", t)                           # HTML embutido
    t = re.sub(r"(?m)^\s{0,3}(#{1,6}|>+|[-*+]|\d+[.)])\s+", "", t)  # títulos, citações, listas
    t = re.sub(r"(?m)^\s*([-*_]\s*){3,}$", " ", t)          # regras horizontais
    t = re.sub(r"(?m)^\s*\|?(\s*:?-{3,}:?\s*\|)+\s*:?-*:?\s*$", " ", t)  # separador de tabela
    t = re.sub(r"[*_`~|]", " ", t)                           # ênfase, código inline, tabelas
    return sum(1 for w in t.split() if re.search(r"[^\W_]", w))


# ------------------------------------------------------------------------------------------------- por tarefa
# Binários que podem ficar na área de render: SÓ imagens, e regravadas pelo Pillow (um poliglota perde a carga).
# Fontes NÃO: as legítimas chegam pelo link confiável ../fontes (fonte fora dali é desclassificação, rubrica T2),
# e "fonte" por prefixo mágico deixaria passar JS com um byte inválido num comentário (revisão de segurança 01/12).
MAGICOS = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"RIFF")
PADRAO_ENTREGA = {"notas.md", "revisao.md", "previa.png"}


def preparar_area(src: Path, area: Path, ext: str, fonte: str, toks: list[str]) -> int:
    """Copia a versão entregue para <area>/out/ (o render pode carregar arquivos vizinhos que a peça referencie) e
    LIMPA todo arquivo que decodifica como texto, QUALQUER que seja a extensão (um `<script src="x.bin">` carrega
    JS de um arquivo sem extensão de texto); binário só fica se for imagem ou fonte pelos bytes mágicos. Symlinks
    saem. Motivo: assinatura escrita por script aparece nos PIXELS, onde a varredura de bytes não enxerga (revisões
    de segurança de 01/12). Devolve quantos arquivos da entrega a fonte principal cita por caminho (+ fail-safe).

    Decisão de Iúri (01/12 10h40): peça NÃO autocontida é renderizada COM os arquivos locais, limpos, como o modelo
    a viu na prévia (contra a recomendação de renderizar só o arquivo único; risco residual declarado: identidade
    ofuscada em JS escapa da limpeza, o mesmo risco que já existe dentro do próprio pôster)."""
    if area.exists():
        shutil.rmtree(area)
    shutil.copytree(src, area / "out", symlinks=True)
    for p in sorted((area / "out").rglob("*"), reverse=True):
        if p.is_symlink():
            p.unlink()
        elif p.is_file():
            b = p.read_bytes()
            try:
                t = b.decode("utf-8")
            except UnicodeDecodeError:
                if not b.startswith(MAGICOS):
                    p.unlink()
                else:
                    try:  # imagem: regravada sem metadado (o texto de um bloco tEXt/EXIF não vira pixel, mas sai)
                        from PIL import Image
                        im = Image.open(p)
                        fmt = im.format
                        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
                        limpa = Image.new(im.mode, im.size)
                        limpa.paste(im)
                        limpa.save(p, format=fmt if fmt in ("PNG", "WEBP") else "PNG")
                    except Exception:  # noqa: BLE001 — imagem que o Pillow não abre não fica
                        p.unlink()
                continue
            p.write_text(limpar(re.sub(r"<!--.*?-->", "", t, flags=re.S), toks)[0])
    for p in (area / "out").glob("poster.*"):
        p.unlink()
    (area / "out" / f"poster{ext}").write_text(fonte)
    os.symlink(FONTES, area / "fontes")
    # Caminhos relativos citados, com ou sem aspas (atributo sem aspas, url(), import, fetch), sem query/fragmento
    citados = set()
    for c in re.findall(r"""(?:^|[\s"'(=,`])((?:\./)?[\w][\w./-]{0,200}\.\w{1,6})(?=[?#\s"'),`>;]|$)""", fonte, re.M):
        c = c.removeprefix("./")
        if not c.startswith(("http", "data:", "../", "poster.")) and (src / c).is_file():
            citados.add(c)
    # Fail-safe: qualquer arquivo da entrega fora do conjunto padrão (pôster, notas, revisão, prévia, src/) também conta
    extras = {str(f.relative_to(src)) for f in src.rglob("*") if f.is_file()
              and not f.name.startswith("poster.") and f.name not in PADRAO_ENTREGA
              and f.relative_to(src).parts[0] != "src"}
    return len(citados | extras)



def pacote_t2(run: Path, versao: str, dest: Path, toks: list[str], area: Path) -> dict:
    from PIL import Image  # pillow do ~/.venv
    Image.MAX_IMAGE_PIXELS = 2 * 4950 * 7000  # 2× a área A0: acima disso, recusa (bomba de descompressão)
    src = run / versao
    cands = [p for p in (src / "poster.svg", src / "poster.html") if p.exists() or p.is_symlink()]
    if not cands:
        return {"estado": "sem_entrega"}
    if len(cands) > 1:
        return {"estado": "sem_entrega", "motivo": "svg E html (o enunciado exige um só)"}
    peca = cands[0]
    if not seguro(peca, run):
        return {"estado": "sem_entrega", "motivo": "symlink ou fora da pasta"}
    bruto = peca.read_text(errors="replace")
    fonte = re.sub(r"<!--.*?-->", "", bruto, flags=re.S)
    fonte = re.sub(r"<metadata\b.*?</metadata>", "", fonte, flags=re.S | re.I)
    fonte, achados = limpar(fonte, toks)
    ext = peca.suffix
    # Render da fonte LIMPA (o PNG mostra o mesmo que texto.txt), numa área fora da pasta da execução: a versão
    # entregue é copiada para <area>/out/ (o render pode ler arquivos vizinhos que a peça referencie).
    locais = preparar_area(src, area, ext, fonte, toks)
    png_dentro = area / "render.png"
    r = subprocess.run(_base(run, area) + ["--unshare-net", str(RENDER), str(area), str(png_dentro)],
                       capture_output=True, text=True, timeout=600)
    info = {"estado": "valida", "formato": ext[1:], "nomes_ocultados": len(set(achados)),
            "arquivos_locais": locais, "nao_autocontida": locais > 0,  # renderizada SEM eles (regra do brief)
            "ambiguos": ambiguos(texto_da_peca(fonte))}
    (dest / f"peca{ext}").write_text(fonte)
    texto = texto_da_peca(fonte)
    (dest / "texto.txt").write_text(texto + "\n")
    # E1 §3.3: texto em <canvas> ou desenhado como <path> escapa dos portões → inspeção do coordenador
    info["requer_inspecao"] = bool(re.search(r"<canvas\b", fonte, re.I)) or len(texto) < 400 or bool(locais)
    if not png_dentro.exists():
        info.update(render_ok=False, render_erro=(r.stderr or r.stdout)[-300:])
        shutil.rmtree(area)
        return info
    im = png_limpo(png_dentro, dest / "peca.png", Image)
    shutil.rmtree(area)
    W, H = im.size
    rec = dest / "recortes"
    rec.mkdir()
    mini = im.copy()
    mini.thumbnail((1600, 1600))
    mini.save(rec / "miniatura.png")
    cols, lins = (2, 3) if H > W else (3, 2)
    for i in range(lins):
        for j in range(cols):
            im.crop((j * W // cols, i * H // lins, (j + 1) * W // cols, (i + 1) * H // lins)).save(
                rec / f"recorte-{i+1}{j+1}.png")
    info.update(render_ok=True, tela=f"{W}x{H}")
    return info


def normalizar_md(t: str) -> tuple[str, bool]:
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    fm = bool(re.match(r"---\n.*?\n---\n", t, re.S))
    t = re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S)       # front matter (pode trazer autor/ferramenta)
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = "\n".join(ln.rstrip() for ln in t.split("\n"))
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip() + "\n", fm


def pacote_t3(run: Path, versao: str, dest: Path, toks: list[str], area: Path) -> dict:
    info, todos = {"estado": "valida"}, []
    for nome in ("texto-base.md", "roteiro.md"):
        p = run / versao / nome
        if not p.exists() and not p.is_symlink():
            info[f"sem_{nome}"] = True
            info["estado"] = "sem_entrega"
            continue
        if not seguro(p, run):
            info[f"recusado_{nome}"] = "symlink ou fora da pasta"
            info["estado"] = "sem_entrega"
            continue
        t, fm = normalizar_md(p.read_text(errors="replace"))
        t, nomes = limpar(t, toks)
        todos += nomes
        if fm:
            info[f"front_matter_removido_{nome}"] = True
        (dest / nome).write_text(t)
        for k, n in ambiguos(t).items():
            info.setdefault("ambiguos", {})[k] = info.get("ambiguos", {}).get(k, 0) + n
        if nome == "texto-base.md":
            info["palavras_texto_base"] = contar_palavras(t)
    info["nomes_ocultados"] = len(set(todos))
    return info


def pacote_t1(run: Path, versao: str, dest: Path, toks: list[str], area: Path, permitidos=frozenset()) -> dict:
    p = run / versao / "achados.json"
    if not p.exists() and not p.is_symlink():
        return {"estado": "sem_entrega"}
    if not seguro(p, run):
        return {"estado": "sem_entrega", "motivo": "symlink ou fora da pasta"}
    try:
        d = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        return {"estado": "json_invalido", "erro": str(e)[:200]}  # vai ao coordenador, nunca ao pacote
    lista = d.get("achados", d) if isinstance(d, dict) else d
    norm, nomes = [], []
    for a in lista if isinstance(lista, list) else []:
        if not isinstance(a, dict):
            continue
        item = {}
        for c in CAMPOS_T1:
            v = a.get(c)
            if isinstance(v, str):
                v, n = limpar(v, toks, permitidos)
                nomes += n
            item[c] = v
        norm.append(item)
    norm.sort(key=lambda a: (str(a["arquivo"]), a["linha_inicio"] if isinstance(a["linha_inicio"], int) else 0))
    saida = [{"id": str(i), **a} for i, a in enumerate(norm, 1)]
    (dest / "achados.json").write_text(json.dumps({"achados": saida}, ensure_ascii=False, indent=1) + "\n")
    return {"estado": "valida", "n_achados": len(saida), "nomes_ocultados": len(set(nomes)),
            "ambiguos": ambiguos(json.dumps(saida, ensure_ascii=False))}


PACOTE = {"t1": pacote_t1, "t2": pacote_t2, "t3": pacote_t3}


def empacotar(tarefa: str, meta: dict, run: Path, versao: str, dest: Path, area: Path) -> dict:
    """Monta UM pacote e o varre. Vazamento → apaga o pacote e levanta (o gerador inteiro para)."""
    dest.mkdir(parents=True)
    perm = vocabulario_repo(meta["unidade"]) if tarefa == "t1" else frozenset()
    toks = [t for t in identidade(meta) if t.lower() not in perm]  # id no código revisado não é identidade
    info = (pacote_t1(run, versao, dest, toks, area, perm) if tarefa == "t1"
            else PACOTE[tarefa](run, versao, dest, toks, area))
    try:
        varrer(dest, toks, perm)
    except Vazamento:
        shutil.rmtree(dest)
        raise
    fixar_mtime(dest)
    return info


# ----------------------------------------------------------------------------------------------------- seleção
def em_voo(run: Path) -> bool:
    """Turno com prompt gravado e saída ainda não (o runner escreve os dois fora do sandbox)."""
    return any(not (run / f"saida-{p.name[7:-3]}.jsonl").exists() for p in run.glob("prompt-*.md"))


def selecionar(tarefa: str, conjunto: str) -> tuple[list[tuple[dict, Path, str, str]], list[str]]:
    """[(meta, pasta, versão, papel)], faltas. papel: 'placar' | 'extra' | 'calibracao'."""
    sel, faltas = [], []
    versoes = ["final"] if tarefa == "t1" else ["v1", "v2"]
    if conjunto == "calibracao":
        for mp in sorted(PILOTO.glob(f"piloto-{tarefa}-*.meta.json")):
            m = json.loads(mp.read_text())
            if m.get("status") == "concluida":
                sel.append((m, PILOTO / m["id"], versoes[-1], "calibracao"))
            else:
                faltas.append(m["id"])
        return sel, faltas
    esc = json.loads((REPO / "escopo-d5.json").read_text())
    # D7 (autor, 01/12 10h40): braço P fora do experimento
    ids = [(i, "placar") for k, v in esc["escopo"].items() if not k.startswith("P-")
           for i in v if i.startswith(f"{tarefa}-")]
    ids += [(i, "extra") for i in esc.get("extras_sensibilidade", []) if i.startswith(f"{tarefa}-")]
    for i, papel in ids:
        mp = RUNS / f"{i}.meta.json"
        m = json.loads(mp.read_text()) if mp.exists() else None
        if not m or m.get("status") != "concluida" or em_voo(RUNS / i):
            faltas.append(i)  # em voo: o meta antigo pode dizer "concluida" no meio de uma revisão retomada
            continue
        for v in (versoes if papel == "placar" else versoes[-1:]):
            sel.append((m, RUNS / i, v, papel))
    return sel, faltas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tarefa", choices=["t1", "t2", "t3"])
    ap.add_argument("--conjunto", choices=["placar", "calibracao"], required=True)
    ap.add_argument("--saida")
    ap.add_argument("--permitir-faltas", action="store_true",
                    help="gera mesmo com item do escopo sem conclusão (ausente por infraestrutura, E1 §5.4)")
    a = ap.parse_args()
    saida = Path(a.saida or ("/srv/triatlo/cego" if a.conjunto == "placar" else "/srv/triatlo/cego-calibracao"))
    sel, faltas = selecionar(a.tarefa, a.conjunto)
    if faltas and not a.permitir_faltas:
        sys.exit(f"itens sem conclusão: {faltas} (use --permitir-faltas para gerar assim mesmo)")
    base = saida / a.tarefa
    if base.exists():
        shutil.rmtree(base)
    (base / "painel").mkdir(parents=True)
    area = saida / "_area-render"
    chave, usados = {}, set()
    for m, run, v, papel in sel:
        c = codigo(usados)
        info = empacotar(a.tarefa, m, run, v, base / "painel" / c, area)
        chave[c] = {"id": m["id"], "braco": m["braco"], "versao": v, "papel": papel, **info}
    if area.exists():
        shutil.rmtree(area)
    # Pacote de Iúri (E1 §5.2): v2 das peças do placar, ordem de exibição sorteada; mesmos códigos do painel.
    if a.tarefa in ("t2", "t3") and a.conjunto == "placar":
        cods = sorted(c for c, v in chave.items() if v["papel"] == "placar" and v["versao"] == "v2"
                      and v["estado"] == "valida")
        random.Random(SEMENTE).shuffle(cods)
        iuri = base / "iuri"
        iuri.mkdir()
        manter = {"t2": ["peca.png", "recortes/miniatura.png"], "t3": ["texto-base.md", "roteiro.md"]}[a.tarefa]
        for n, c in enumerate(cods, 1):
            d = iuri / f"{n:02d}-{c}"
            d.mkdir()
            for rel in manter:
                if (base / "painel" / c / rel).exists():
                    shutil.copy2(base / "painel" / c / rel, d / Path(rel).name)
            fixar_mtime(d)
        (iuri / "ordem.json").write_text(json.dumps(cods) + "\n")
        fixar_mtime(iuri)
    fixar_mtime(base / "painel")
    # Varredura final da árvore inteira (painel + Iúri) contra a identidade de TODAS as execuções do conjunto:
    # pega também uma peça que cite outra execução.
    perm = frozenset().union(*[vocabulario_repo(m["unidade"]) for m, *_ in sel]) if a.tarefa == "t1" else frozenset()
    varrer(base, sorted({t for m, *_ in sel for t in identidade(m) if t.lower() not in perm}, key=len, reverse=True),
           perm)
    kp = saida / f"chave-{a.tarefa}.json"
    kp.write_text(json.dumps(chave, ensure_ascii=False, indent=1))
    os.chmod(kp, 0o600)
    if a.tarefa == "t1":
        # Roteamento da T1 (mecânica §3.T1.4, ENEM): o executor precisa do repositório e da FAMÍLIA de cada pacote
        # para escolher os juízes de cada cluster. Só isso: sem braço, sem id. Lido por juizes/julgar_t1.py, nunca
        # impresso; os juízes não o recebem.
        unid = {m["id"]: m["unidade"] for m, *_ in sel}
        rot = {c: {"repo": unid[v["id"]], "familia": FAMILIA_BRACO[v["braco"]]} for c, v in chave.items()
               if v["estado"] == "valida"}
        rp = saida / "roteamento-t1.json"
        rp.write_text(json.dumps(rot, ensure_ascii=False, indent=1))
        os.chmod(rp, 0o600)
    h = hashlib.sha256(kp.read_bytes()).hexdigest()
    def alerta(v: dict) -> dict:
        a = {}
        if v["estado"] != "valida":
            a["estado"] = v["estado"]
        if v.get("render_ok") is False:
            a["render_ok"] = False
        if v.get("requer_inspecao"):
            a["requer_inspecao"] = True
        if v.get("nomes_ocultados"):
            a["nomes_ocultados"] = v["nomes_ocultados"]
        if v.get("ambiguos"):
            a["ambiguos"] = v["ambiguos"]
        return a
    alertas = {c: alerta(v) for c, v in chave.items() if alerta(v)}
    # O relatório vai ao terminal do coordenador: códigos e contagens, nunca o conteúdo nem o braço.
    print(json.dumps({"tarefa": a.tarefa, "conjunto": a.conjunto, "pacotes": len(chave), "faltas": faltas,
                      "chave_sha256": h, "alertas": alertas}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
