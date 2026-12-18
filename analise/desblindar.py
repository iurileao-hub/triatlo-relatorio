"""Desblindagem e placar final (mecânica §6; E1 §5.7; E3; E4). Um comando, sem intervenção manual.

T1 pela E5 (`placar_e5.py`): exige as travas do Opus, do Sol e do Neon (sem prazo desde o D13); o Q1 é o combinado e o
placar da E4 (só Opus) sai ao lado. Sol incompleto só desblinda com `{"sem_sol": true}` em `--decisoes`; antes de
10/12/2026 20h, só com o Neon completo.

Ordem (mecânica §6): (1) confere as travas: vereditos da T1 (`analise/travas/t1-vereditos*.sha256`) e notas de Iúri
na T2/T3 (`analise/travas/iuri-t2|t3.sha256`, hash da parte travada do estado do artefato); (2) abre as chaves;
(3) calcula Q1 (placar_e5), Q2 e Q3 (nota de Iúri − penalidades de script), composto, regra de decisão, palpites
de família e medida contemplativa; (4) grava `placar.json` e `placar.md` na pasta de saída.

Q2/Q3 (E3 §1–§2): nota bruta = Σ nível/4 × peso (pesos da rubrica, o mesmo parser da página de Iúri). Penalidades:
  T2 (rubrica, "Portões automáticos", E1 §3): não renderiza → 0 · tela fora das duas → −5 · texto fora da tela ou
     sobreposto → −2 cada, teto −10 · corpo < 24 px (DOM + contagem de Iúri nas peças com canvas) → −1 cada, teto −5
     · contraste abaixo da tabela única → −1 cada, teto −5 · nome ocultado → −5 · fonte fora de `fontes/` ou imagem
     externa → DESCLASSIFICAÇÃO (nota 0) só com decisão registrada em `--decisoes`; sem ela, a peça sai marcada e o
     placar sai PROVISÓRIO.
  T3 (rubrica, "Penalidades fixas"): referência que Iúri marcou "inventada" → −3 cada, teto −15 · tamanho fora de
     3.000–5.000 palavras → −2 por faixa de 10 % começada, teto −10; < 1.500 ou > 7.500 → −10 · roteiro ausente →
     C5 = 0 e −5.
  Nota final = max(0, bruta − penalidades). O ranking de Iúri só desempata notas finais iguais (E3 §2.4).
Empate técnico: T1 pelo placar_t1 (< 5 ou IC cruzando zero); T2/T3 diferença < 5 (E3 §3). Vence a prova quem lidera
fora do empate técnico com todos os outros (protocolo §9). Braço P fora da tabela dos seis (D7).
D11 (autor, 03/12): se o líder da T1 muda conforme o juiz, a T1 é EMPATE (ninguém vence por margem). Compara-se o líder
do Q1 de cada juiz sozinho (os juízes do modo em vigor); sensibilidades (sem o juiz da casa, encontro das fusões) e o
placar combinado não entram na comparação. O líder combinado segue publicado.

Uso:
  python3 analise/desblindar.py hash-trava --iuri <backup> --prova t2|t3   (no momento da trava; commitar a saída)
  python3 analise/desblindar.py --iuri <backup> --saida <pasta> [--decisoes arq.json] [--boot 2000]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import artefato_iuri as AI  # noqa: E402
import medidas_e6 as M6  # noqa: E402
import pacotes as PK  # noqa: E402
import placar_e5 as P5  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
CEGO = Path("/srv/triatlo/cego")
TRAVAS = REPO / "analise" / "travas"
SEIS = ("A", "B", "C", "D", "E", "F")
FAM = PK.FAMILIA_BRACO
TRAVADO = ("notas", "refs", "canvas", "ranking", "trava", "notas_final")
EMPATE = 5.0
PORTOES_T2 = ("renderiza", "tela", "fora_da_tela", "sobreposicao", "corpo_minimo", "contraste", "fontes")


# ------------------------------------------------------------------------------------------------- travas
def hash_trava(estado: dict) -> str:
    """Hash da parte travada do estado (o que vem depois da trava, palpite e contemplativa, fica fora)."""
    sub = {k: estado.get(k) for k in TRAVADO}
    return hashlib.sha256(json.dumps(sub, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def ler_estado(iuri: Path, prova: str) -> dict:
    return json.loads((iuri / "julgamento" / f"{prova}.json").read_text())


def conferir_travas(iuri: Path, travas: Path = TRAVAS, base_t1: Path | None = None, sem_sol: bool = False,
                    agora=None) -> list[str]:
    erros = []
    if base_t1 is not None:
        erros += P5.preparar(base_t1, travas, sem_sol, agora)[0]
    for prova in ("t2", "t3"):
        e = ler_estado(iuri, prova)
        if not e.get("trava"):
            erros.append(f"{prova}: notas de Iúri não travadas")
            continue
        arq = travas / f"iuri-{prova}.sha256"
        if not arq.exists():
            erros.append(f"{prova}: hash da trava não commitado ({arq.name})")
        elif arq.read_text().split()[0] != hash_trava(e):
            erros.append(f"{prova}: notas de Iúri diferem da trava commitada")
    return erros


# ------------------------------------------------------------------------------------------------- notas
def pesos(prova: str) -> dict:
    md = (REPO / "tarefas" / {"t2": "t2-infografico", "t3": "t3-aula"}[prova] / "rubrica.md").read_text()
    return {c["id"]: c["peso"] for c in AI.rubrica(md)}


def bruta(niveis: dict, w: dict) -> float:
    falta = sorted(set(w) - set(niveis))
    if falta:
        raise SystemExit(f"nota incompleta: faltam {falta}")
    return sum(niveis[c] / 4 * w[c] for c in w)


def _teto(n: int, por: float, teto: float) -> float:
    return min(teto, max(0, n) * por)


def pen_t2(info: dict, portoes: dict | None, canvas_abaixo: int | None, desclassificar: bool) -> tuple[float | None, dict]:
    """Devolve (penalidade, detalhe); penalidade None = nota 0 (não renderiza ou desclassificada)."""
    d = {}
    p = (portoes or {}).get("portoes", {})
    if info.get("render_ok") is False or (portoes is not None and not p.get("renderiza", {}).get("ok", False)):
        return None, {"nao_renderiza": True}  # sem render: nota 0 (rubrica), com ou sem os demais portões
    fontes = p.get("fontes", {})
    externas = [s for s in (portoes or {}).get("imagens_referenciadas", []) if s and not s.startswith(("data:", "#"))]
    d["desclassificacao_candidata"] = bool(fontes.get("src_fora_de_fontes") or externas)
    if desclassificar:
        return None, {**d, "desclassificada": True}
    tela_ok = info.get("tela") in ("4950x7000", "7000x4950") and p.get("tela", {}).get("ok", True)
    d["tela"] = 0 if tela_ok else 5
    d["fora_ou_sobreposto"] = _teto(p.get("fora_da_tela", {}).get("violacoes", 0)
                                    + p.get("sobreposicao", {}).get("pares", 0), 2, 10)
    d["corpo"] = _teto(p.get("corpo_minimo", {}).get("violacoes", 0) + (canvas_abaixo or 0), 1, 5)
    d["contraste"] = _teto(p.get("contraste", {}).get("abaixo_do_minimo", 0), 1, 5)
    d["nome_ocultado"] = 5 if info.get("nomes_ocultados") else 0
    return sum(v for k, v in d.items() if k != "desclassificacao_candidata"), d


def pen_tamanho(palavras: int) -> float:
    if palavras < 1500 or palavras > 7500:
        return 10
    if 3000 <= palavras <= 5000:
        return 0
    fora = (3000 - palavras) / 3000 if palavras < 3000 else (palavras - 5000) / 5000
    return min(10, 2 * math.ceil(round(fora / 0.10, 9)))


def pen_t3(refs: dict, palavras: int, tem_roteiro: bool) -> tuple[float, dict]:
    d = {"inventadas": _teto(sum(v == "inventada" for v in (refs or {}).values()), 3, 15),
         "tamanho": pen_tamanho(palavras), "roteiro_ausente": 0 if tem_roteiro else 5}
    return sum(d.values()), d


def ordenar(notas: dict, ranking: list) -> list:
    pos = {c: i for i, c in enumerate(ranking)}
    return sorted(notas, key=lambda c: (-notas[c], pos.get(c, len(pos))))


def prova_iuri(prova: str, estado: dict, chave: dict, pacote: Path, portoes_dir: Path, decis: dict) -> dict:
    w = pesos(prova)
    cods = [c for c, v in chave.items() if v.get("papel") == "placar" and v.get("versao") == "v2"
            and v.get("braco") in SEIS]
    linhas = {}
    for c in cods:
        v = chave[c]
        niv = dict((estado["notas"].get(c) or {}).get("n") or {})
        if prova == "t2":
            port_f = portoes_dir / f"{v['id']}.json"
            port = json.loads(port_f.read_text()) if port_f.exists() else None
            cv = (estado.get("canvas", {}).get(c) or {}).get("abaixo") if v.get("requer_inspecao") else None
            pen, det = pen_t2(v, port, cv, c in decis.get("desclassificar", []))
            # falha fechada: portões ausentes, com erro ou sem algum portão → placar PROVISÓRIO (nunca "sem penalidade")
            if port is None or port.get("erro") or set(PORTOES_T2) - set(port.get("portoes", {})):
                det["portoes_incompletos"] = True
        else:
            dirs = list(pacote.glob(f"*-{c}"))
            tb = (dirs[0] / "texto-base.md").read_text() if dirs else ""
            rt = dirs[0] / "roteiro.md" if dirs else None
            tem_rt = bool(rt and rt.exists() and rt.read_text().strip())
            if not tem_rt:
                niv["C5"] = 0  # rubrica: roteiro ausente → C5 = 0 e −5
            pen, det = pen_t3(estado.get("refs", {}).get(c), PK.contar_palavras(tb), tem_rt)
            det["palavras"] = PK.contar_palavras(tb)
            det["sem_roteiro"] = not tem_rt
        b = bruta(niv, w)
        final = 0.0 if pen is None else max(0.0, b - pen)
        linhas[c] = {"braco": v["braco"], "bruta": round(b, 2), "penalidade": None if pen is None else round(pen, 2),
                     "final": round(final, 2), "detalhe": det}
    notas = {c: x["final"] for c, x in linhas.items()}
    ordem = ordenar(notas, estado.get("ranking") or [])
    Q = {linhas[c]["braco"]: notas[c] for c in ordem}
    return {"Q": Q, "ordem_bracos": [linhas[c]["braco"] for c in ordem], "pecas": linhas,
            "provisorio": any((x["detalhe"].get("desclassificacao_candidata") and not x["detalhe"].get("desclassificada"))
                              or x["detalhe"].get("portoes_incompletos") for x in linhas.values())}


# ------------------------------------------------------------------------------------------------- decisão
def vencedor(ordem: list, Q: dict, empate_t1: dict | None = None, por_juiz: dict | None = None) -> dict:
    lider = ordem[0]
    if empate_t1 is not None:
        empatados = [b for b, e in empate_t1.items() if e["empate_tecnico"]]
    else:
        empatados = [b for b in ordem[1:] if Q[lider] - Q[b] < EMPATE]
    r = {"lider": lider, "empatados_com_lider": empatados, "vence_por_margem": lider if not empatados else None}
    if por_juiz is not None:  # D11: líder diferente de juiz para juiz = empate
        r["lider_por_juiz"] = por_juiz
        r["troca_por_juiz"] = len(set(por_juiz.values())) > 1
        if r["troca_por_juiz"]:
            r["vence_por_margem"] = None
            r["empatados_com_lider"] = sorted(set(empatados) | (set(por_juiz.values()) - {lider}))
    return r


def palpites(estado: dict, chave: dict) -> dict:
    """Matriz família autora × palpite de Iúri, acerto e índice de Bang por família ((acertos − erros) / n)."""
    m, conf = {}, []
    for c, p in (estado.get("pos") or {}).items():
        if c not in chave or not p.get("familia"):
            continue
        f = FAM[chave[c]["braco"]]
        m.setdefault(f, {}).setdefault(p["familia"], 0)
        m[f][p["familia"]] += 1
        conf.append(p.get("confianca"))
    out = {"matriz": m}
    for f, lin in m.items():
        n = sum(lin.values())
        ac = lin.get(f, 0)
        er = n - ac - lin.get("nao_sei", 0)
        out[f] = {"n": n, "acertos": ac, "bang": round((ac - er) / n, 3) if n else None}
    n = sum(sum(l.values()) for l in m.values())
    out["total"] = {"n": n, "acertos": sum(m[f].get(f, 0) for f in m)}
    return out


def contemplativa(estado: dict, chave: dict) -> dict:
    return {chave[c]["braco"]: p.get("contemplativa") for c, p in (estado.get("pos") or {}).items() if c in chave}


# ------------------------------------------------------------------------------------------------- relatório
def relatorio(r: dict) -> str:
    L = ["# Placar do Triatlo (desblindado)", ""]
    if r["provisorio"]:
        L += ["**PROVISÓRIO:** há peça da T2 candidata a desclassificação sem decisão registrada, ou com portões "
              "ausentes/incompletos (rodar `analise/portoes_t2.py --refazer`).", ""]
    L += ["| braço | família | Q1 (T1) | Q2 (T2) | Q3 (T3) | composto |", "|---|---|---|---|---|---|"]
    for b in sorted(SEIS, key=lambda x: -r["composto"].get(x, 0)):
        L.append(f"| {b} | {FAM[b]} | {r['Q1'].get(b, 0):.2f} | {r['Q2'].get(b, 0):.2f} | {r['Q3'].get(b, 0):.2f} "
                 f"| {r['composto'].get(b, 0):.2f} |")
    L += ["", "## Regra de decisão (protocolo §9)", ""]
    for p in ("t1", "t2", "t3"):
        v = r["decisao"][p]
        L.append(f"- **{p.upper()}**: líder {v['lider']}; " + (f"vence por margem: **{v['vence_por_margem']}**"
                 if v["vence_por_margem"] else f"empate técnico com {', '.join(v['empatados_com_lider'])}")
                 + (" (D11: o líder muda conforme o juiz: " + ", ".join(f"{j} → {b}" for j, b in v["lider_por_juiz"].items())
                    + ")" if v.get("troca_por_juiz") else ""))
    L += P5.relatorio_e5(r["t1"], SEIS)
    L += ["", "Composto = média simples de Q1, Q2 e Q3 (manchete, não conclusão; mecânica §4).", ""]
    if r.get("e6"):
        L += M6.relatorio(r["e6"], {p: {c: x["braco"] for c, x in r[p]["pecas"].items()} for p in ("t2", "t3")})
    return "\n".join(L)


def desblindar(iuri: Path, saida: Path, chaves: Path = CEGO, portoes_dir: Path | None = None,
               base_t1: Path | None = None, decisoes: dict | None = None, boot: int = 2000,
               travas: Path = TRAVAS, pacotes_t1: Path | None = None, agora=None, base_e6: Path | None = None) -> dict:
    base_t1 = base_t1 or Path("/srv/triatlo/julgamentos/placar/t1")
    portoes_dir = portoes_dir or Path("/srv/triatlo/julgamentos/portoes")
    base_e6 = base_e6 or M6.BASE
    sem_sol = bool((decisoes or {}).get("sem_sol"))
    erros = conferir_travas(iuri, travas, base_t1, sem_sol, agora)
    # E6 §4: notas dos juízes secundários de T2/T3 conferidas ANTES da chave (códigos pelo pacote do autor)
    cods6 = {p: M6.codigos(chaves, p) for p in ("t2", "t3")}
    e6_erros, e6_juizes = M6.conferir(base_e6, travas, cods6, P5.conferir_hashes)
    erros += e6_erros
    if erros:
        raise SystemExit("NÃO desblindo (mecânica §6):\n- " + "\n- ".join(erros))
    ch = {p: json.loads((chaves / f"chave-{p}.json").read_text()) for p in ("t1", "t2", "t3")}
    _, prep = P5.preparar(base_t1, travas, sem_sol, agora)
    t1 = P5.placar_e5(base_t1, ch["t1"], prep, pacotes_t1 or chaves / "t1" / "painel", boot)
    Q1 = {b: q for b, q in t1["Q1"].items() if b in SEIS}
    est = {p: ler_estado(iuri, p) for p in ("t2", "t3")}
    pr = {p: prova_iuri(p, est[p], ch[p], chaves / p / "iuri", portoes_dir, decisoes or {}) for p in ("t2", "t3")}
    composto = {b: round((Q1.get(b, 0) + pr["t2"]["Q"].get(b, 0) + pr["t3"]["Q"].get(b, 0)) / 3, 2) for b in SEIS}
    ordem1 = sorted(Q1, key=lambda b: -Q1[b])
    emp1 = {b: e for b, e in t1["empate_com_lider"].items() if b in SEIS}
    r = {"Q1": Q1, "Q2": pr["t2"]["Q"], "Q3": pr["t3"]["Q"], "composto": composto,
         "decisao": {"t1": vencedor(ordem1, Q1, emp1 if ordem1[0] == t1["lider"] else None,
                                    {j: t1["por_juiz"][j]["lider"] for j in t1["juizes"]}),
                     "t2": vencedor(pr["t2"]["ordem_bracos"], pr["t2"]["Q"]),
                     "t3": vencedor(pr["t3"]["ordem_bracos"], pr["t3"]["Q"])},
         "t1": t1, "Q1_e4": {b: q for b, q in t1["e4"]["Q1"].items() if b in SEIS}, "t2": pr["t2"], "t3": pr["t3"],
         "palpite_iuri": {p: palpites(est[p], ch[p]) for p in ("t2", "t3")},
         "contemplativa_t3": contemplativa(est["t3"], ch["t3"]),
         "provisorio": pr["t2"]["provisorio"]}
    # E6: medidas secundárias; não tocam Q, decisão nem composto
    sem_rot = {c for c, x in pr["t3"]["pecas"].items() if x["detalhe"].get("sem_roteiro")}  # mesma regra de prova_iuri
    r["e6"] = {p: M6.medidas(p, ch[p], FAM, pesos(p), est[p], sem_rot if p == "t3" else set(), base_e6, e6_juizes,
                             cods6[p]) for p in ("t2", "t3")}
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "placar.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    (saida / "placar.md").write_text(relatorio(r))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="desblindar")
    ap.add_argument("--iuri", type=Path, required=True)
    ap.add_argument("--prova")
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--decisoes", type=Path)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    if a.cmd == "hash-trava":
        e = ler_estado(a.iuri, a.prova)
        if not e.get("trava"):
            raise SystemExit(f"{a.prova}: ainda não travada no artefato")
        print(f"{hash_trava(e)}  iuri-{a.prova} (trava {e['trava'].get('em')})")
        return
    dec = json.loads(a.decisoes.read_text()) if a.decisoes else {}
    r = desblindar(a.iuri, a.saida, decisoes=dec, boot=a.boot)
    print(relatorio(r))


if __name__ == "__main__":
    main()
