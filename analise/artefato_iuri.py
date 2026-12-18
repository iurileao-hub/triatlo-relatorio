"""Monta os arquivos do artefato de julgamento cego de Iúri (E3 §2) a partir do pacote `iuri/` de T2 e T3.

Entra SÓ o que está no pacote do autor (lista branca da E1 §1, já varrido) + os dossiês de referências da T3
(E3 §2.3) + a contagem de palavras e a marca de inspeção (canvas) por código. Nada de chave, braço ou id.
T2 vai como imagem (PNG do render oficial e miniatura), nunca como código: o script do competidor não roda na
página de notas. Antes de terminar, a árvore de dados passa pela mesma varredura de identidade do gerador.

Uso: python3 analise/artefato_iuri.py <pasta-de-saida>      (imprime só contagens e tamanhos)
"""
import ipaddress
import json
import re
import os
import shutil
import socket
import subprocess
import urllib.parse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacotes as P  # noqa: E402

CEGO = Path("/srv/triatlo/cego")
REPO = Path(__file__).resolve().parent.parent


def rubrica(md: str) -> list[dict]:
    """Critérios da rubrica (### Cn. Título (peso)): texto de abertura + âncoras 0–4, sem mudança de texto."""
    crits, atual = [], None
    for ln in md.splitlines():
        m = re.match(r"### (C\d)\. (.+?) \((\d+)\)(.*)$", ln)
        if m:
            atual = {"id": m[1], "titulo": m[2] + m[4].rstrip(), "peso": int(m[3]), "intro": [], "niveis": {}}
            crits.append(atual)
            continue
        if ln.startswith("## ") or ln.startswith("<!--"):
            atual = None
            continue
        if atual is None or not ln.strip():
            continue
        m = re.match(r"- \*\*([0-4])(.*?)\*\*\s*(.*)", ln)
        if m:
            rot = m[2].strip().rstrip(".")
            atual["niveis"][m[1]] = (rot + ". " if rot else "") + m[3]
        else:
            atual["intro"].append(ln)
    for c in crits:
        assert sorted(c["niveis"]) == list("01234"), c["id"]
        c["intro"] = "\n".join(c["intro"])
    return crits


LINKS = CEGO / "t3/referencias/links.json"
UA = "Mozilla/5.0 (X11; Linux aarch64) Gecko/20100101 Firefox/130.0"


def _ip_publico(host: str):
    """Primeiro IP público do host, ou None se algum endereço resolvido for privado/loopback/link-local/reservado."""
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except OSError:
        return None
    ips = [ipaddress.ip_address(i[4][0]) for i in infos]
    if not ips or any(not ip.is_global for ip in ips):
        return None
    return str(ips[0])


def _codigo(u: str) -> str:
    """Segue até 5 redirecionamentos À MÃO, conferindo cada salto: só https, só host público, curl preso ao IP
    conferido (--resolve; sem troca de DNS entre a conferência e a conexão). Lê só o código HTTP."""
    for _ in range(6):
        pu = urllib.parse.urlsplit(u)
        if pu.scheme != "https" or not pu.hostname:
            return "nao_https"
        porta = pu.port or 443
        ip = _ip_publico(pu.hostname)
        if ip is None:
            return "host_recusado"
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "--proto", "=https", "--max-redirs", "0",
                            "--max-time", "15", "-A", UA, "--resolve", f"{pu.hostname}:{porta}:{ip}",
                            "-w", "%{http_code} %{redirect_url}", u], capture_output=True, text=True)
        cod, _, prox = r.stdout.strip().partition(" ")
        if cod.startswith("3") and prox:
            u = urllib.parse.urljoin(u, prox)
            continue
        return cod or "000"
    return "redirecoes_demais"


def testar_links(urls: set) -> dict:
    """Código HTTP de cada link de evidência (só o código; o conteúdo não é lido). Cache em links.json (0600)."""
    cache = json.loads(LINKS.read_text()) if LINKS.exists() else {}
    for u in sorted(urls - cache.keys()):
        cache[u] = _codigo(u)
    LINKS.write_text(json.dumps(cache, indent=1))
    os.chmod(LINKS, 0o600)
    return cache


# (12/12: bloco duplicado removido; uma 2ª testar_links SEM filtro de SSRF anulava a de cima desde 01/12)


def main():
    out = Path(sys.argv[1])
    dados_dir = out / "pecas"
    if dados_dir.exists():
        shutil.rmtree(dados_dir)
    (dados_dir / "t2").mkdir(parents=True)
    os.chmod(out, 0o700)
    chave2 = json.loads((CEGO / "chave-t2.json").read_text())
    dados = {"t2": {"ordem": [], "inspecao": {}, "brief": (REPO / "tarefas/t2-infografico/prompt.md").read_text()},
             "t3": {"ordem": [], "aulas": {}, "refs": {}, "brief": (REPO / "tarefas/t3-aula/prompt.md").read_text()}}
    dados["t2"]["rubrica"] = rubrica((REPO / "tarefas/t2-infografico/rubrica.md").read_text())
    dados["t3"]["rubrica"] = rubrica((REPO / "tarefas/t3-aula/rubrica.md").read_text())
    for d in sorted((CEGO / "t2/iuri").glob("[0-9][0-9]-*")):
        c = d.name.split("-", 1)[1]
        dados["t2"]["ordem"].append(c)
        dados["t2"]["inspecao"][c] = bool(chave2[c].get("requer_inspecao"))  # só o booleano; nada mais da chave
        shutil.copy2(d / "peca.png", dados_dir / "t2" / f"{c}.png")
        shutil.copy2(d / "miniatura.png", dados_dir / "t2" / f"{c}-mini.png")
    for d in sorted((CEGO / "t3/iuri").glob("[0-9][0-9]-*")):
        c = d.name.split("-", 1)[1]
        dados["t3"]["ordem"].append(c)
        tb = (d / "texto-base.md").read_text()
        rt = (d / "roteiro.md").read_text() if (d / "roteiro.md").exists() else ""
        dados["t3"]["aulas"][c] = {"texto_base": tb, "roteiro": rt, "palavras": P.contar_palavras(tb)}
        dos = CEGO / "t3/referencias" / c / "dossie.json"
        inv = json.loads((CEGO / "t3/referencias" / c / "inventario.json").read_text())["referencias"]
        dossie = json.loads(dos.read_text()) if dos.exists() else None
        rev = CEGO / "t3/referencias" / c / "revisao.json"
        if dossie and rev.exists():  # 2ª passada (links que não abriram, sem link, incertos): substitui a entrada
            novas = {r["id"]: {**r, "revisada": True} for r in json.loads(rev.read_text())["referencias"]}
            dossie["referencias"] = [novas.get(r["id"], r) for r in dossie["referencias"]]
        dados["t3"]["refs"][c] = {"inventario": inv, "dossie": dossie}
    urls = {u for v in dados["t3"]["refs"].values() if v["dossie"] for r in v["dossie"]["referencias"]
            for u in r.get("evidencia") or []}
    dados["t3"]["links"] = testar_links(urls) if urls else {}
    (dados_dir / "dados.json").write_text(json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c"))
    # varredura: identidade de todas as execuções de T2 e T3 (placar e extras) contra a árvore de dados
    toks = set()
    for t in ("t2", "t3"):
        sel, _ = P.selecionar(t, "placar")
        toks |= {x for m, *_ in sel for x in P.identidade(m)}
    P.varrer(dados_dir, sorted(toks, key=len, reverse=True))
    tam = sum(f.stat().st_size for f in dados_dir.rglob("*") if f.is_file())
    print(json.dumps({"t2": len(dados["t2"]["ordem"]), "t3": len(dados["t3"]["ordem"]),
                      "dossies": sum(1 for v in dados["t3"]["refs"].values() if v["dossie"]),
                      "inspecao": sum(dados["t2"]["inspecao"].values()),
                      "mb": round(tam / 1e6, 1), "varredura": "limpa"}))


if __name__ == "__main__":
    main()
