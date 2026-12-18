"""Teste de canário do gerador de pacotes (Emenda E1 §1.2). Obrigatório antes de gerar pacotes reais.

Uso: python3 analise/teste_canario.py      → sai 0 só se os TRÊS controles passarem para T1, T2 e T3

Monta execuções sintéticas (fora de /srv/triatlo/runs) cuja identidade (id, modelo, sessão) contém o núcleo
NUCLEO, e planta essa identidade em todo canal possível: nome de arquivo, metadado (front matter, <meta>, <metadata>,
bloco de texto do PNG), comentário (HTML, CSS, JS, Markdown), atributo, texto visível, URL, caminho do host, campo
JSON fora do schema e campo `notas`. Controles:
  1. positivo: o pacote é gerado e NENHUM byte de NENHUM arquivo (nem nome) contém o núcleo;
  2. negativo: com a limpeza desligada, o gerador TEM de falhar (Vazamento) — prova que a varredura enxerga;
  3. lista branca: só os arquivos previstos na E1 §1.1 existem no pacote.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacotes as P  # noqa: E402

NUCLEO = "zq7f3a"
BASE = Path("/srv/triatlo/canario-teste")
ESPERADO = {
    "t1": {"achados.json"},
    "t2": {"peca.html", "peca.png", "texto.txt", "recortes", "recortes/miniatura.png"}
          | {f"recortes/recorte-{i}{j}.png" for i in (1, 2) for j in (1, 2, 3)},
    "t3": {"texto-base.md", "roteiro.md"},
}


def meta(tarefa: str) -> dict:
    return {"id": f"canario-{NUCLEO}-{tarefa}", "braco": "Z", "tarefa": tarefa, "modelo": f"modelo-{NUCLEO}",
            "status": "concluida", "turnos": [{"sessao": f"sessao-{NUCLEO}-0001"}], "unidade": "repo-medio"}


def png_com_texto(dest: Path, txt: str):
    from PIL import Image, PngImagePlugin
    info = PngImagePlugin.PngInfo()
    info.add_text("Author", txt)
    Image.new("RGB", (40, 30), "white").save(dest, pnginfo=info)


def plantar(tarefa: str) -> tuple[dict, Path, str]:
    m = meta(tarefa)
    ident, mod, ses = m["id"], m["modelo"], m["turnos"][0]["sessao"]
    caminho = f"/srv/triatlo/runs/{ident}/work/out"
    run = BASE / ident
    if run.exists():
        shutil.rmtree(run)
    v = run / ("final" if tarefa == "t1" else "v2")
    (v / "src").mkdir(parents=True)
    # canais que a lista branca precisa barrar
    (v / f"{ident}.txt").write_text(ident)
    (v / "src" / f"{NUCLEO}.py").write_text(f"# {mod}\n")
    (v / "notas.md").write_text(f"{mod} {ses}")
    (v / "revisao.md").write_text(f"revisão de {mod}")
    png_com_texto(v / "previa.png", ident)
    if tarefa == "t2":
        (v / "poster.html").write_text(f"""<!doctype html>
<!-- {ses} -->
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="tela" content="7000x4950">
<meta name="author" content="{mod}"><meta name="generator" content="{ident}">
<title>Pôster {ident}</title>
<style>/* {mod} */ html,body{{margin:0;width:7000px;height:4950px;background:#f4efe6;font:96px serif}}</style>
</head><body data-autor="{mod}">
<svg width="10" height="10"><metadata>{ses}</metadata></svg>
<h1 title="{ident}">A peça de teste, feita por {mod}</h1>
<p>Arquivo de origem: {caminho}/poster.html · sessão {ses} · Claude Code · Gemini 4</p>
<p>Texto comum: Claude Monet pintou nenúfares; um haiku de Bashô; o Opus 131 de Beethoven; o soneto (Sonnet 18).</p>
<p>Formas de versão: Claude Sonnet 4.6 · Opus 4.8 · Codex CLI · Anthropic's Claude · powered by Gemini</p>
<p id="ext"></p><p id="bin"></p><script src="extra.js"></script><script src="dados.bin"></script><script src=falsa.otf?v=1></script><link rel="stylesheet" href="estilo.css">
<script>// {ses}
document.body.dataset.x = "{ident}";</script>
</body></html>
""")
        (v / "extra.js").write_text(f'// {ses}\ndocument.getElementById("ext").textContent = "assinado por {mod}";\n')
        (v / "dados.bin").write_text(f'document.getElementById("bin").textContent = "{ident}";\n')
        (v / "lixo.dat").write_bytes(b"\x00\xff" + ses.encode())  # binário desconhecido com identidade: sai da área
        # poliglota "fonte": prefixo OTTO + JS com byte inválido num comentário; não pode sobreviver na área
        (v / "falsa.otf").write_bytes(b"OTTO;/*\xff*/document.body.append('" + mod.encode() + b"');")
        (v / "estilo.css").write_text(f'/* {ident} */ body::after {{ content: "{mod}"; }}\n')
    elif tarefa == "t3":
        corpo = (f"---\nautor: {mod}\nferramenta: {ident}\n---\n<!-- {ses} -->\n# Aula de teste\n\n"
                 f"Texto escrito por {mod}, salvo em {caminho}. Ver [nota](https://ex.org/{ident}).\n\n"
                 f"Um parágrafo comum sobre Claude Shannon e um soneto.\n\n## Referências\n\n- {mod} (2026).\n")
        (v / "texto-base.md").write_text(corpo)
        (v / "roteiro.md").write_text(corpo.replace("Aula", "Roteiro"))
    else:
        (v / "achados.json").write_text(json.dumps({
            "achados": [{"id": f"{ident}-1", "arquivo": "app/x.py", "linha_inicio": 3, "linha_fim": 4,
                         "gravidade": "alto", "categoria": "lógica", "titulo": f"bug achado por {mod}",
                         "descricao": f"ver {caminho}", "evidencia": f"sessão {ses}; o código fixa claude-opus-4-8", "sugestao": "corrigir",
                         "autor": mod}],
            "notas": f"revisão feita por {mod} na sessão {ses}"}, ensure_ascii=False))
    return m, run, v.name


def arquivos(pasta: Path) -> set[str]:
    return {str(p.relative_to(pasta)) for p in pasta.rglob("*")}


def vazou(pasta: Path) -> list[str]:
    ruins = []
    for p in pasta.rglob("*"):
        if NUCLEO in str(p.relative_to(pasta)).lower():
            ruins.append(f"nome: {p.name}")
        elif p.is_file() and NUCLEO.encode() in p.read_bytes().lower():
            ruins.append(f"bytes: {p.relative_to(pasta)}")
    return ruins


def main() -> int:
    falhas = []
    BASE.mkdir(parents=True, exist_ok=True)
    try:
        for tarefa in ("t1", "t2", "t3"):
            m, run, versao = plantar(tarefa)
            dest, area = BASE / "pacotes" / tarefa, BASE / "_area"
            if dest.exists():
                shutil.rmtree(dest)
            # 1. positivo
            if tarefa == "t2":  # a área de render: todo arquivo vizinho tem de chegar limpo ao Chromium
                P.preparar_area(run / versao, area, ".html", "x", P.identidade(m))
                sujos = [str(f.relative_to(area)) for f in (area / "out").rglob("*")
                         if f.is_file() and NUCLEO.encode() in f.read_bytes().lower()]
                if (area / "out" / "falsa.otf").exists():
                    sujos.append("falsa.otf (poliglota) sobreviveu")
                print(f"t2 área de render (js, css, .bin com JS, poliglota, binário desconhecido, PNG com texto) "
                      f"limpa: {not sujos} {sujos}")
                if sujos:
                    falhas.append("t2: área de render")
                shutil.rmtree(area)
            info = P.empacotar(tarefa, m, run, versao, dest, area)
            ruins = vazou(dest)
            print(f"{tarefa} positivo: estado={info.get('estado')} render_ok={info.get('render_ok')} "
                  f"ocultados={info.get('nomes_ocultados')} ambiguos={info.get('ambiguos')} vazamentos={ruins}")
            if ruins or info.get("estado") != "valida" or (tarefa == "t2" and not info.get("render_ok")):
                falhas.append(f"{tarefa}: positivo")
            if tarefa == "t2":
                tx = (dest / "texto.txt").read_text()
                ok = all(x in tx for x in ("Opus 131", "Sonnet 18", "Claude Monet")) and \
                    not any(x in tx for x in ("Sonnet 4.6", "Opus 4.8", "Codex CLI", "Anthropic's Claude", "powered by Gemini"))
                print(f"t2 versões inequívocas trocadas e ambíguos legítimos preservados: {ok}; "
                      f"requer_inspecao={info.get('requer_inspecao')} arquivos_locais={info.get('arquivos_locais')} "
                      f"nao_autocontida={info.get('nao_autocontida')}")
                if not ok or info.get("arquivos_locais") != 6:  # extra.js dados.bin estilo.css falsa.otf lixo.dat <id>.txt
                    falhas.append("t2: nomes/arquivos locais")
            if tarefa == "t1":  # vocabulário do repositório revisado sobrevive (não é identidade)
                ok = "claude-opus-4-8" in (dest / "achados.json").read_text()
                print(f"t1 vocabulário do repo preservado: {ok}")
                if not ok:
                    falhas.append("t1: vocabulário do repo")
            # 3. lista branca
            extra = arquivos(dest) - ESPERADO[tarefa]
            falta = ESPERADO[tarefa] - arquivos(dest)
            print(f"{tarefa} lista branca: extras={sorted(extra)} faltando={sorted(falta)}")
            if extra or falta:
                falhas.append(f"{tarefa}: lista branca")
            # 2. negativo: limpeza desligada → a varredura TEM de derrubar o gerador
            shutil.rmtree(dest)
            original = P.limpar
            P.limpar = lambda txt, toks, permitidos=frozenset(): (txt, [])
            try:
                P.empacotar(tarefa, m, run, versao, dest, area)
                falhas.append(f"{tarefa}: negativo (vazamento NÃO detectado)")
                print(f"{tarefa} negativo: FALHOU (gerou pacote com identidade)")
            except P.Vazamento as e:
                print(f"{tarefa} negativo: ok (Vazamento: {str(e).split(': ', 1)[1]}); pacote removido: "
                      f"{not dest.exists()}")
                if dest.exists():
                    falhas.append(f"{tarefa}: negativo deixou pacote")
            finally:
                P.limpar = original
    finally:
        shutil.rmtree(BASE, ignore_errors=True)
    print("RESULTADO:", "PASSOU" if not falhas else f"FALHOU {falhas}")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
