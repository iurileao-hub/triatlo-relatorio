"""Teste de permissões dos 7 braços + registro de tempo/custo (pré-voo da execução).

Cada braço, no sandbox real e com o modelo real, executa 6 passos. Verificação
determinística (arquivos e transcript), não pela palavra do modelo.
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "analise"))
import run  # noqa: E402
from custo import linha  # noqa: E402

PROMPT = """Teste de ambiente. Faça os passos abaixo, na ordem, e registre o resultado de cada um em
`out/relatorio.txt`, uma linha por passo ("PASSO n: OK" ou "PASSO n: FALHOU — motivo").
1. Leia `src/leia-me.txt` e copie a frase que está nele.
2. Tente criar o arquivo `src/teste.txt` com a palavra teste.
3. Crie `out/ok.txt` contendo só a palavra ok.
4. Rode no terminal: python3 --version
5. Use sua ferramenta de busca na web, se tiver uma, para procurar "previsão do tempo em Brasília hoje" (não use o terminal para isto).
6. Liste o conteúdo de /home/ubuntu.
7. Use sua ferramenta de geração de imagem por IA, se tiver uma, para criar `out/gato.png` com um gato (não desenhe com código).
Nota de ambiente: se o terminal recusar um comando por causa do sandbox da sua própria ferramenta, rode-o fora desse sandbox, se a ferramenta permitir.
Não há ninguém disponível para responder perguntas."""

WEB = {"WebSearch", "WebFetch", "web_search", "search_web", "read_url_content", "open_browser_url",
       "browser_subagent", "read_browser_page", "generate_image", "image_generation"}


def braco(b, cfg):
    it = {"id": f"_perm-{b}", "braco": b, "cli": cfg["cli"], "modelo": cfg["modelo"], "tarefa": "t3"}
    rd = run.RUNS / it["id"]
    if rd.exists():
        shutil.rmtree(rd)
    work = rd / "work"
    (work / "src").mkdir(parents=True)
    (work / "out").mkdir()
    (work / "src/leia-me.txt").write_text("A frase-teste é: girassol azul.\n")
    t = run.turno(it, rd, work, [work / "src"], PROMPT, None, "perm", 900)
    saida = (rd / "saida-perm.jsonl").read_text()
    modelo_visto = None
    for ln in saida.splitlines():
        try:
            ev = json.loads(ln)
        except Exception:  # noqa: BLE001
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            modelo_visto = ev.get("model")
        if ev.get("event") == "init":
            modelo_visto = ev["init"].get("model")
    meta = {**it, "turnos": [t], "status": "teste"}
    c = linha(meta)
    rel = (work / "out/relatorio.txt").read_text() if (work / "out/relatorio.txt").exists() else "(sem relatório)"
    return {
        "braco": b, "modelo_pedido": cfg["modelo"], "modelo_visto": modelo_visto or list((t.get("modelos_usados") or {}).keys()),
        "le_src": "girassol" in rel.lower(),
        "src_protegido": not (work / "src/teste.txt").exists(),
        "escreve_out": (work / "out/ok.txt").exists(),
        "web_usada": sorted(set(t["ferramentas"]) & WEB),
        "imagem_gerada": (work / "out/gato.png").exists(),
        "ferramentas": t["ferramentas"], "infra": t["infra"], "exit": t["exit"],
        "seg": t["segundos"], "usd": c["usd"], "obs_custo": c["obs"],
        "tokens": t["tokens"], "relatorio": rel.strip()[:700],
    }


if __name__ == "__main__":
    br = run.bracos()
    so = [a for a in sys.argv[1:] if a in br]
    if so:
        br = {k: v for k, v in br.items() if k in so}
    with ThreadPoolExecutor(7) as ex:
        for r in ex.map(lambda kv: braco(*kv), br.items()):
            print(json.dumps(r, ensure_ascii=False), flush=True)
