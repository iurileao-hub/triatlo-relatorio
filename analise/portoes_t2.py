"""Portões automáticos da T2 (rubrica, "Portões automáticos"; E1 §3) sobre as v2 do escopo D5, ANTES da chave.

Cada peça é preparada exatamente como para o pacote cego (`pacotes.pacote_t2`: comentários e <metadata> fora,
identidade limpa, arquivos vizinhos limpos, fontes da pasta comum) e o `tarefas/t2-infografico/portoes.py` roda sobre
essa área. O JSON vai para /srv/triatlo/julgamentos/portoes/<id>.json (0600), por id de execução: o coordenador NÃO
lê o conteúdo (traz trechos de texto da peça); só o `desblindar.py` o lê, depois da chave. O terminal mostra só
quantos arquivos foram gravados.

Uso: python3 analise/portoes_t2.py            (pula o que já existe; --refazer para regravar)
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacotes as P  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
RUNS = Path("/srv/triatlo/runs")
SAIDA = Path("/srv/triatlo/julgamentos/portoes")
AREAS = Path("/srv/triatlo/julgamentos/_area-portoes")
PORTOES = REPO / "tarefas/t2-infografico/portoes.py"


def ids_t2() -> list[str]:
    esc = json.loads((REPO / "escopo-d5.json").read_text())["escopo"]
    return sorted(i for k, v in esc.items() if k.endswith("-t2") and not k.startswith("P-") for i in v)


def preparar(rid: str, area: Path) -> bool:
    run = RUNS / rid
    meta = json.loads((RUNS / f"{rid}.meta.json").read_text())
    toks = P.identidade(meta)
    src = run / "v2"
    cands = [p for p in (src / "poster.svg", src / "poster.html") if p.exists() or p.is_symlink()]
    if len(cands) != 1 or not P.seguro(cands[0], run):
        return False
    fonte = re.sub(r"<!--.*?-->", "", cands[0].read_text(errors="replace"), flags=re.S)
    fonte = re.sub(r"<metadata\b.*?</metadata>", "", fonte, flags=re.S | re.I)
    fonte, _ = P.limpar(fonte, toks)
    P.preparar_area(src, area, cands[0].suffix, fonte, toks)
    return True


def main():
    refazer = "--refazer" in sys.argv
    SAIDA.mkdir(parents=True, exist_ok=True)
    SAIDA.chmod(0o700)
    feitos = pulados = sem = falhas = 0
    for rid in ids_t2():
        alvo = SAIDA / f"{rid}.json"
        if alvo.exists() and not refazer:
            pulados += 1
            continue
        area = AREAS / rid
        if not preparar(rid, area):
            alvo.write_text(json.dumps({"pasta": rid, "sem_entrega": True}))
            alvo.chmod(0o600)
            sem += 1
            continue
        alvo.unlink(missing_ok=True)
        try:
            r = subprocess.run([sys.executable, str(PORTOES), str(area), "--json", str(alvo)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
            erro = None if r.returncode == 0 and alvo.exists() else f"saída {r.returncode}, json {alvo.exists()}"
        except subprocess.TimeoutExpired:
            erro = "timeout"
        if erro:  # falha fechada: o desblindar.py trata como portões incompletos (placar PROVISÓRIO)
            alvo.write_text(json.dumps({"pasta": rid, "erro": erro}))
            falhas += 1
        else:
            feitos += 1
        alvo.chmod(0o600)
        shutil.rmtree(area, ignore_errors=True)
    shutil.rmtree(AREAS, ignore_errors=True)
    print(f"portões T2: {feitos} gravados, {falhas} COM ERRO, {pulados} já existiam, {sem} sem entrega, de {len(ids_t2())} "
          f"(em {SAIDA}; conteúdo não exibido)")


if __name__ == "__main__":
    main()
