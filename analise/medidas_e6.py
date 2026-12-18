"""Medidas da Emenda E6 (T2 e T3): juízes-modelo SECUNDÁRIOS, fora da nota.

Chamado por `desblindar.py` depois da chave. Nada aqui muda Q2, Q3, vencedor ou empate (E6 §1).

Travas (E6 §4), conferidas ANTES da chave: `analise/travas/t23-<juiz>.sha256`, geradas por
`juizes/julgar.py travar`. Opus e Sol obrigatórios; Neon opcional (presente só se a trava existir, e então tem de
conferir). Os códigos das seis v2 vêm dos nomes de pasta do pacote do autor (`<cego>/<prova>/iuri/NN-<cód>`), sem chave.

Notas comparadas (E6 §3): BRUTAS, antes das penalidades de script, para os três avaliadores, com a mesma regra da
rubrica da T3 que `desblindar.prova_iuri` aplica a Iúri (roteiro ausente → C5 = 0). Bruta = Σ nível/4 × peso.

Medidas, por prova:
  concordância (juiz × Iúri e juiz × juiz): τ-b de Kendall; diferença média de nota (a − b: severidade relativa);
     fração de critérios com o mesmo nível e diferença média absoluta de nível, no geral e por critério.
     A ordem de Iúri é a das notas brutas com o ranking dele no desempate (E6 §3.1); a dos juízes, as notas (empates
     tratados pelo τ-b).
  autopreferência: Δ por peça = nota do juiz − média dos OUTROS juízes presentes (e, como régua externa, − nota de
     Iúri); média de Δ nas peças da família do juiz − média nas das outras famílias (diferença das diferenças).
     Descritivo: 2 peças por família, sem teste de significância (E6 §3.3).
  cegamento: matriz família autora × palpite, acertos, índice de Bang por família ((acertos − erros)/n, "nao_sei"
     neutro), confiança média, e quantas vezes o juiz chutou a PRÓPRIA família.
  contemplativa (T3): concordância de cada juiz com Iúri nas três categorias, peça a peça.
"""
from __future__ import annotations

import math
from pathlib import Path
import json

JUIZES = ("opus", "sol", "neon")
OBRIGATORIOS = ("opus", "sol")
FAM_JUIZ = {"opus": "anthropic", "sol": "openai", "neon": "google"}
CHAMADAS = {"t2": ("nota", "cegamento"), "t3": ("nota", "contemplativa", "cegamento")}
BASE = Path("/srv/triatlo/julgamentos/placar")


# ------------------------------------------------------------------------------------------------- travas
def codigos(cego: Path, prova: str) -> list[str]:
    return sorted(d.name.split("-", 1)[1] for d in (cego / prova / "iuri").iterdir() if d.is_dir() and "-" in d.name)


def conferir(base: Path, travas: Path, cods: dict[str, list[str]], conferir_hashes) -> tuple[list[str], list[str]]:
    """Devolve (erros, juízes presentes). `conferir_hashes` = placar_e5.conferir_hashes (mesma regra da T1)."""
    erros, presentes = [], []
    for j in JUIZES:
        trava = travas / f"t23-{j}.sha256"
        if not trava.exists():
            if j in OBRIGATORIOS:
                erros.append(f"E6: trava do juiz {j} ausente ({trava.name})")
            continue
        exigidos = [base / p / j / c / ch / "resultado.json" for p in cods for c in cods[p] for ch in CHAMADAS[p]]
        e = conferir_hashes(trava, base, exigidos)
        if e:
            erros.append(f"E6 ({j}): {e}")
        else:
            presentes.append(j)
    return erros, presentes


# ------------------------------------------------------------------------------------------------- leitura
def ler_juiz(base: Path, prova: str, juiz: str, cods: list[str]) -> dict:
    out = {}
    for c in cods:
        d = base / prova / juiz / c
        nota = json.loads((d / "nota" / "resultado.json").read_text())["resposta"]
        ceg = json.loads((d / "cegamento" / "resultado.json").read_text())["resposta"]
        x = {"n": {k.split("_", 1)[0]: v["nivel"] for k, v in nota["criterios"].items()},
             "familia": ceg["familia_palpite"], "confianca": ceg["confianca"]}
        if prova == "t3":
            x["contemplativa"] = json.loads((d / "contemplativa" / "resultado.json").read_text())["resposta"]["resultado"]
        out[c] = x
    return out


def bruta(niveis: dict, w: dict, sem_roteiro: bool = False) -> float:
    n = dict(niveis)
    if sem_roteiro:
        n["C5"] = 0
    falta = sorted(set(w) - set(n))
    if falta:
        raise SystemExit(f"E6: nota incompleta, faltam {falta}")
    return sum(n[c] / 4 * w[c] for c in w)


# ------------------------------------------------------------------------------------------------- medidas
def tau_b(x: list[float], y: list[float]) -> float | None:
    nc = nd = tx = ty = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            dx, dy = x[i] - x[j], y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx * dy > 0:
                nc += 1
            else:
                nd += 1
    den = math.sqrt((nc + nd + tx) * (nc + nd + ty))
    return None if den == 0 else (nc - nd) / den


def _media(v: list[float]) -> float | None:
    return sum(v) / len(v) if v else None


def _r(v, k=3):
    return None if v is None else round(v, k)


def concordancia(a: dict, b: dict, na: dict, nb: dict, cods: list[str], ordem_a: dict | None = None) -> dict:
    """a, b: nota bruta por código; na, nb: níveis por código; ordem_a: escore ordinal que substitui `a` no τ."""
    xa = [(ordem_a or a)[c] for c in cods]
    crit = sorted(next(iter(na.values())))
    por = {k: {"igual": _r(sum(na[c][k] == nb[c][k] for c in cods) / len(cods)),
               "dif_abs": _r(sum(abs(na[c][k] - nb[c][k]) for c in cods) / len(cods))} for k in crit}
    pares = [(na[c][k], nb[c][k]) for c in cods for k in crit]
    return {"tau_b": _r(tau_b(xa, [b[c] for c in cods])),
            "dif_media": _r(_media([a[c] - b[c] for c in cods]), 2),
            "nivel_igual": _r(sum(p == q for p, q in pares) / len(pares)),
            "nivel_dif_abs": _r(sum(abs(p - q) for p, q in pares) / len(pares)),
            "por_criterio": por}


def _casa_fora(delta: dict, fam_peca: dict, fam: str) -> dict:
    casa = [v for c, v in delta.items() if fam_peca[c] == fam]
    fora = [v for c, v in delta.items() if fam_peca[c] != fam]
    mc, mf = _media(casa), _media(fora)
    return {"casa": _r(mc, 2), "fora": _r(mf, 2), "dif_das_difs": _r(None if mc is None or mf is None else mc - mf, 2),
            "n_casa": len(casa), "n_fora": len(fora)}


def autopreferencia(notas: dict, juiz: str, fam_peca: dict) -> dict:
    """notas: {"iuri": {c: bruta}, <juiz>: {c: bruta}, ...}."""
    outros = [j for j in notas if j not in ("iuri", juiz)]
    cods = list(notas["iuri"])
    fam = FAM_JUIZ[juiz]
    r = {"familia": fam, "outros_juizes": outros,
         "vs_iuri": _casa_fora({c: notas[juiz][c] - notas["iuri"][c] for c in cods}, fam_peca, fam)}
    if outros:
        r["vs_outros_juizes"] = _casa_fora({c: notas[juiz][c] - _media([notas[o][c] for o in outros]) for c in cods},
                                           fam_peca, fam)
    return r


def cegamento(palpites: dict, fam_peca: dict, fam_propria: str | None = None) -> dict:
    """palpites: {c: {"familia": ..., "confianca": ...}}. Mesma conta de `desblindar.palpites` (Bang), por avaliador."""
    m, conf = {}, []
    for c, p in palpites.items():
        if c not in fam_peca or not p.get("familia"):
            continue
        m.setdefault(fam_peca[c], {}).setdefault(p["familia"], 0)
        m[fam_peca[c]][p["familia"]] += 1
        if p.get("confianca") is not None:
            conf.append(p["confianca"])
    out = {"matriz": m, "confianca_media": _r(_media(conf), 1)}
    for f, lin in m.items():
        n = sum(lin.values())
        ac = lin.get(f, 0)
        er = n - ac - lin.get("nao_sei", 0)
        out[f] = {"n": n, "acertos": ac, "bang": _r((ac - er) / n) if n else None}
    out["total"] = {"n": sum(sum(l.values()) for l in m.values()), "acertos": sum(m[f].get(f, 0) for f in m)}
    if fam_propria:
        out["chutes_na_propria_familia"] = sum(l.get(fam_propria, 0) for l in m.values())
    return out


def medidas(prova: str, chave: dict, fam_braco: dict, w: dict, iuri_estado: dict, sem_roteiro: set,
            base: Path, presentes: list[str], cods: list[str]) -> dict:
    fam_peca = {c: fam_braco[chave[c]["braco"]] for c in cods}
    niv = {"iuri": {c: dict((iuri_estado["notas"].get(c) or {}).get("n") or {}) for c in cods}}
    pos = {"iuri": {c: (iuri_estado.get("pos") or {}).get(c) or {} for c in cods}}
    for j in presentes:
        lj = ler_juiz(base, prova, j, cods)
        niv[j] = {c: lj[c]["n"] for c in cods}
        pos[j] = lj
    for a in niv:  # a regra do roteiro ausente vale para todos os avaliadores, como para Iúri em prova_iuri
        for c in sem_roteiro & set(cods):
            niv[a][c] = {**niv[a][c], "C5": 0}
    notas = {a: {c: bruta(niv[a][c], w) for c in cods} for a in niv}
    rk = {c: i for i, c in enumerate(iuri_estado.get("ranking") or [])}
    ordem_iuri = sorted(cods, key=lambda c: (-notas["iuri"][c], rk.get(c, len(rk))))
    escore_iuri = {c: len(cods) - i for i, c in enumerate(ordem_iuri)}
    r = {"juizes": presentes, "familia_por_codigo": fam_peca,
         "notas_brutas": {a: {c: round(v, 2) for c, v in notas[a].items()} for a in notas},
         "ordem_iuri": ordem_iuri, "concordancia": {}, "autopreferencia": {}, "cegamento": {}}
    for j in presentes:
        r["concordancia"][f"{j}_x_iuri"] = concordancia(notas[j], notas["iuri"], niv[j], niv["iuri"], cods)
        r["concordancia"][f"{j}_x_iuri"]["tau_b"] = _r(tau_b([notas[j][c] for c in cods],
                                                             [escore_iuri[c] for c in cods]))
        r["autopreferencia"][j] = autopreferencia(notas, j, fam_peca)
        r["cegamento"][j] = cegamento(pos[j], fam_peca, FAM_JUIZ[j])
    for i, a in enumerate(presentes):
        for b in presentes[i + 1:]:
            r["concordancia"][f"{a}_x_{b}"] = concordancia(notas[a], notas[b], niv[a], niv[b], cods)
    r["cegamento"]["iuri"] = cegamento(pos["iuri"], fam_peca)
    if prova == "t3":
        ci = {c: pos["iuri"][c].get("contemplativa") for c in cods}
        r["contemplativa"] = {"iuri": ci}
        for j in presentes:
            cj = {c: pos[j][c].get("contemplativa") for c in cods}
            ambos = [c for c in cods if ci[c] and cj[c]]
            r["contemplativa"][j] = cj
            r["contemplativa"][f"{j}_x_iuri"] = {"n": len(ambos), "iguais": sum(ci[c] == cj[c] for c in ambos)}
    return r


# ------------------------------------------------------------------------------------------------- relatório
def relatorio(e6: dict, braco_de: dict) -> list[str]:
    L = ["", "## E6: juízes-modelo secundários em T2 e T3 (NÃO entram na nota)", "",
         "Notas brutas (antes das penalidades de script), 0–100. Autopreferência = Δ médio nas peças da família do juiz "
         "menos Δ médio nas das outras famílias (descritivo: 2 peças por família).", ""]
    for p, m in e6.items():
        js = m["juizes"]
        L += [f"### {p.upper()}", "", "| braço | família | Iúri | " + " | ".join(js) + " |",
              "|---|---|---|" + "---|" * len(js)]
        for c in m["ordem_iuri"]:
            L.append(f"| {braco_de[p][c]} | {m['familia_por_codigo'][c]} | {m['notas_brutas']['iuri'][c]:.1f} | "
                     + " | ".join(f"{m['notas_brutas'][j][c]:.1f}" for j in js) + " |")
        L += ["", "| par | τ-b | dif. média | nível igual | |dif.| de nível |", "|---|---|---|---|---|"]
        for k, v in m["concordancia"].items():
            L.append(f"| {k.replace('_x_', ' × ')} | {v['tau_b']} | {v['dif_media']} | {v['nivel_igual']} | "
                     f"{v['nivel_dif_abs']} |")
        L += ["", "| juiz | família | Δ casa × fora (vs outros juízes) | Δ casa × fora (vs Iúri) | "
                  "chutes na própria família | acertos de família |", "|---|---|---|---|---|---|"]
        for j in js:
            a, cg = m["autopreferencia"][j], m["cegamento"][j]
            vo = a.get("vs_outros_juizes", {}).get("dif_das_difs")
            L.append(f"| {j} | {a['familia']} | {vo} | {a['vs_iuri']['dif_das_difs']} | "
                     f"{cg['chutes_na_propria_familia']} | {cg['total']['acertos']}/{cg['total']['n']} |")
        ci = m["cegamento"]["iuri"]["total"]
        L.append(f"| Iúri | | | | | {ci['acertos']}/{ci['n']} |")
        if p == "t3":
            L += ["", "Contemplativa, concordância com Iúri: " + "; ".join(
                f"{j} {m['contemplativa'][f'{j}_x_iuri']['iguais']}/{m['contemplativa'][f'{j}_x_iuri']['n']}" for j in js)]
        L.append("")
    return L
