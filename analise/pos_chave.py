"""Análises pós-chave pré-especificadas (diário 12/12 11h05 e 11h25; protocolo-versoes §3, D-AV1-1, D-AV1-2).

Escrito e testado com notas fictícias ANTES da chave (`analise/teste_pos_chave.py`); roda só depois de
`desblindar.py`. Nada aqui muda Q1–Q3, vencedor ou empate: tudo é descritivo, n pequeno, sem teste de significância.

Uso: python3 -I analise/pos_chave.py --placar <desblindagem>/placar.json --iuri <backup final> [--saida arq.md]

Cobertura:
  AV1 §3 (T2):  âncora (nota de Iúri na `t2-C-r3` × média de G) e contexto (Δ do AV1 ao lado das distâncias entre
                braços no Q2 do Triatlo). Na T3 os dois caem (D-AV1-1).
  (a) halo      Spearman entre os níveis por critério de Iúri; T2 = 6 do Triatlo + 4 do AV1; T3 = 6 do Triatlo;
                T3r = itens K1–K5 do checklist do Fable (rotulado "juiz-modelo", D-AV1-2). Correlação média e fração
                da variância do 1º componente (≥ 70 % = fator global).
  (b) pref × nota  AV1 T2: sinal da preferência forçada × sinal da diferença da nota de Iúri nos 2 pares. Na T3r a
                medida equivalente (par sem gabarito × N do Fable) está em `adendo/analise_t3r.py`.
  (c) Opus × Iúri  Spearman por critério (peças julgadas pelos dois: Triatlo T2/T3 pela E6 + AV1 T2) e pares
                implícitos por conjunto: concordância global, com e sem peça Anthropic, direção das discordâncias.
  H1, H2        tese de Iúri (palpite de família; irmãs × outras famílias). T2' = H2 com as notas do Opus (E6).
  H3, T4'       amplitude entre réplicas no AV1 (Iúri: só T2; Opus: T2 e as 4 aulas da T3).
  T5'           W de Kendall da ordem dos 6 braços entre os 3 repositórios da T1, pelo recall de fósseis
                (`sens_fosseis` da pontuação oficial = placar principal da E5).
  Ficam em scripts próprios: (d) (60 chamadas do Opus) e T3' (embeddings locais).

Leituras operacionais fixadas pelo coordenador ANTES da chave (14/12; registradas no diário; Iúri pode corrigir antes):
  - Nota = BRUTA (Σ nível/4 × peso, mesma regra do roteiro ausente da E6): é o olho do avaliador, sem as penalidades
    de script. A nota final é relatada ao lado só na âncora e no contexto (que falam do placar).
  - H1 "forma um par" = as duas irmãs recebem o MESMO palpite (≠ "não sei") e nenhuma outra peça da prova recebe esse
    palpite. Relatado também o critério estrito (as duas com o rótulo da família certa). H1 se sustenta se ≥ 2 de 3
    pares se formam em CADA prova.
  - H2 se sustenta se, em cada prova, |Δ| médio entre irmãs (3 pares) < entre famílias diferentes (12 pares).
  - Spearman com posto médio; critério constante no conjunto sai da matriz (relatado). W de Kendall com correção de
    empates; repositório sem fóssil (recall indefinido) sai, relatado.
"""
from __future__ import annotations

import argparse
import itertools
import json
import statistics as st
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "analise"))
sys.path.insert(0, str(RAIZ / "adendo"))

FAM = {"A": "anthropic", "B": "anthropic", "C": "openai", "D": "openai", "E": "google", "F": "google",
       "G": "openai", "H": "openai"}
SEIS = ("A", "B", "C", "D", "E", "F")
EMPATE = 5.0


# ------------------------------------------------------------------------------------------------- estatística
def postos(v: list[float]) -> list[float]:
    """Posto médio (1 = menor), empates com a média das posições."""
    ordem = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(ordem):
        j = i
        while j + 1 < len(ordem) and v[ordem[j + 1]] == v[ordem[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordem[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3:
        return None
    mx, my = st.mean(x), st.mean(y)
    sx = sum((a - mx) ** 2 for a in x)
    sy = sum((b - my) ** 2 for b in y)
    if sx == 0 or sy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) ** 0.5


def spearman(x: list[float], y: list[float]) -> float | None:
    return pearson(postos(x), postos(y))


def autovalor_maior(m: list[list[float]], varreduras: int = 100) -> float:
    """Maior autovalor de matriz simétrica, pelo método de Jacobi (rotações que zeram os fora da diagonal).
    Não usa vetor inicial: a iteração de potência falha quando ele é ortogonal ao autovetor dominante."""
    import math
    a = [list(map(float, linha)) for linha in m]
    n = len(a)
    for _ in range(varreduras):
        fora = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if fora < 1e-18:
            break
        for p in range(n):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-15:
                    continue
                th = 0.5 * math.atan2(2 * a[p][q], a[q][q] - a[p][p])
                c, s = math.cos(th), math.sin(th)
                for k in range(n):  # A ← Jᵀ A J, colunas p e q, depois linhas p e q
                    akp, akq = a[k][p], a[k][q]
                    a[k][p], a[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k], a[q][k] = c * apk - s * aqk, s * apk + c * aqk
    return max(a[i][i] for i in range(n))


def kendall_w(ordens: dict[str, dict[str, float]]) -> dict:
    """W de Kendall com correção de empates. `ordens` = {avaliador(repo): {objeto(braço): escore}}, escore maior =
    melhor. Postos dentro de cada avaliador; W = 12 S / (m²(n³ − n) − m Σ T)."""
    avs = list(ordens)
    objs = sorted(set.intersection(*(set(o) for o in ordens.values())))
    m, n = len(avs), len(objs)
    if m < 2 or n < 2:
        return {"W": None, "m": m, "n": n}
    rk = {a: dict(zip(objs, postos([ordens[a][o] for o in objs]))) for a in avs}
    soma = {o: sum(rk[a][o] for a in avs) for o in objs}
    med = m * (n + 1) / 2
    S = sum((soma[o] - med) ** 2 for o in objs)
    T = 0.0
    for a in avs:
        for val in set(ordens[a][o] for o in objs):
            t = sum(1 for o in objs if ordens[a][o] == val)
            T += t ** 3 - t
    den = m * m * (n ** 3 - n) - m * T
    return {"W": round(12 * S / den, 3) if den else None, "m": m, "n": n, "postos": rk,
            "soma_postos": soma, "empates_T": T}


# ------------------------------------------------------------------------------------------------- análises
def halo(niv: dict[str, dict[str, float]]) -> dict:
    """(a) Matriz de Spearman entre critérios sobre as peças; correlação média; fração do 1º componente."""
    cods = sorted(niv)
    crits = sorted(set.intersection(*(set(v) for v in niv.values()))) if niv else []
    col = {k: [float(niv[c][k]) for c in cods] for k in crits}
    const = [k for k in crits if len(set(col[k])) == 1]
    ks = [k for k in crits if k not in const]
    mat = {a: {b: (1.0 if a == b else spearman(col[a], col[b])) for b in ks} for a in ks}
    fora = [mat[a][b] for a, b in itertools.combinations(ks, 2)]
    validos = [r for r in fora if r is not None]
    pc1 = None
    if len(ks) >= 2 and all(r is not None for r in fora):
        pc1 = autovalor_maior([[mat[a][b] for b in ks] for a in ks]) / len(ks)
    return {"n_pecas": len(cods), "criterios": ks, "constantes": const,
            "matriz": {a: {b: (None if r is None else round(r, 3)) for b, r in linha.items()} for a, linha in mat.items()},
            "r_medio": round(st.mean(validos), 3) if validos else None,
            "pc1_frac": None if pc1 is None else round(pc1, 3),
            "fator_global": None if pc1 is None else pc1 >= 0.70}


def pref_x_nota(pares: list[list[str]], pref: dict[str, str], nota: dict[str, float]) -> dict:
    """(b) Em cada par, a peça preferida tem a nota maior? Empate de nota à parte."""
    linhas, conc, emp = [], 0, 0
    for a, b in pares:
        k = f"{a}|{b}" if f"{a}|{b}" in pref else f"{b}|{a}"
        esc = pref.get(k)
        outro = b if esc == a else a
        d = nota[esc] - nota[outro] if esc else None
        if d is not None and d == 0:
            emp += 1
        elif d is not None and d > 0:
            conc += 1
        linhas.append({"par": [a, b], "preferida": esc, "dif_nota_preferida_menos_outra": d})
    return {"pares": linhas, "concorda": conc, "empate_de_nota": emp, "n": len(pares)}


def pares_implicitos(op: dict[str, float], iu: dict[str, float], fam: dict[str, str]) -> dict:
    """(c) Sinal da diferença do Opus × de Iúri em todos os pares de peças; com e sem peça Anthropic; direção das
    discordâncias nos pares com UMA peça Anthropic (o Opus pôs a Anthropic acima e Iúri abaixo = pró-casa)."""
    def sinal(x):
        return (x > 0) - (x < 0)

    out = {g: {"n": 0, "concorda": 0, "discorda": 0, "empate": 0} for g in ("todos", "com_anthropic", "sem_anthropic")}
    pro_casa = contra_casa = 0
    for a, b in itertools.combinations(sorted(op), 2):
        so, si = sinal(op[a] - op[b]), sinal(iu[a] - iu[b])
        n_ant = (fam[a] == "anthropic") + (fam[b] == "anthropic")
        g = "com_anthropic" if n_ant else "sem_anthropic"
        k = "empate" if so == 0 or si == 0 else ("concorda" if so == si else "discorda")
        for gg in ("todos", g):
            out[gg]["n"] += 1
            out[gg][k] += 1
        if k == "discorda" and n_ant == 1:
            ant = a if fam[a] == "anthropic" else b
            outro = b if ant == a else a
            if op[ant] > op[outro]:
                pro_casa += 1
            else:
                contra_casa += 1
    for g in out.values():
        dec = g["concorda"] + g["discorda"]
        g["frac_concorda"] = round(g["concorda"] / dec, 3) if dec else None
    out["discordancias_uma_anthropic"] = {"opus_pos_anthropic_acima": pro_casa, "opus_pos_anthropic_abaixo": contra_casa}
    return out


def spearman_por_criterio(niv_a: dict, niv_b: dict) -> dict:
    cods = sorted(set(niv_a) & set(niv_b))
    crits = sorted(set.intersection(*(set(niv_a[c]) & set(niv_b[c]) for c in cods))) if cods else []
    r = {k: spearman([niv_a[c][k] for c in cods], [niv_b[c][k] for c in cods]) for k in crits}
    v = [x for x in r.values() if x is not None]
    return {"n_pecas": len(cods), "por_criterio": {k: (None if x is None else round(x, 3)) for k, x in r.items()},
            "media": round(st.mean(v), 3) if v else None}


def h1(palpite: dict[str, str | None], fam: dict[str, str]) -> dict:
    """Pares de família formados pelos palpites (critério de agrupamento e critério estrito de rótulo)."""
    por_fam: dict[str, list[str]] = {}
    for c, f in fam.items():
        por_fam.setdefault(f, []).append(c)
    linhas = {}
    for f, irmas in sorted(por_fam.items()):
        if len(irmas) != 2:
            raise SystemExit(f"H1: família {f} com {len(irmas)} peças (esperado 2)")
        a, b = irmas
        g = palpite.get(a)
        valido = g not in (None, "", "nao_sei")
        exclusivo = not any(palpite.get(c) == g for c in fam if c not in irmas)
        linhas[f] = {"palpites": [palpite.get(a), palpite.get(b)],
                     "formado": bool(valido and palpite.get(b) == g and exclusivo),
                     "rotulo_certo": palpite.get(a) == f and palpite.get(b) == f}
    k = sum(x["formado"] for x in linhas.values())
    return {"pares": linhas, "formados": k, "rotulo_certo": sum(x["rotulo_certo"] for x in linhas.values()),
            "sustenta": k >= 2}


def h2(nota: dict[str, float], fam: dict[str, str]) -> dict:
    irm, outras = [], []
    for a, b in itertools.combinations(sorted(nota), 2):
        (irm if fam[a] == fam[b] else outras).append(abs(nota[a] - nota[b]))
    mi, mo = st.mean(irm), st.mean(outras)
    return {"n_irmas": len(irm), "n_outras": len(outras), "media_irmas": round(mi, 2), "media_outras": round(mo, 2),
            "sustenta": mi < mo}


def amplitude(nota: dict[str, float], versao: dict[str, str]) -> dict:
    """Amplitude entre as 2 réplicas de cada versão; caso ≤ 5 conta para H3/T4'."""
    out = {}
    for v in sorted(set(versao.values())):
        xs = [nota[c] for c in nota if versao[c] == v]
        if len(xs) != 2:
            raise SystemExit(f"amplitude: versão {v} com {len(xs)} réplicas")
        out[v] = {"notas": [round(x, 2) for x in xs], "amplitude": round(abs(xs[0] - xs[1]), 2),
                  "ate_5": abs(xs[0] - xs[1]) <= 5}
    return out


def ancora(nota_c_r3: float, notas_g: list[float]) -> dict:
    mg = st.mean(notas_g)
    return {"t2_C_r3": round(nota_c_r3, 2), "media_G": round(mg, 2), "C_r3_menos_G": round(nota_c_r3 - mg, 2)}


def contexto(delta_av1: float, Q: dict[str, float]) -> dict:
    ordem = sorted(Q, key=lambda b: -Q[b])
    viz = [round(Q[ordem[i]] - Q[ordem[i + 1]], 2) for i in range(len(ordem) - 1)]
    fams = {}
    for b in ordem:
        fams.setdefault(FAM[b], []).append(Q[b])
    mf = {f: st.mean(v) for f, v in fams.items()}
    of = sorted(mf, key=lambda f: -mf[f])
    return {"delta_av1": round(delta_av1, 2), "ordem": ordem, "Q": {b: Q[b] for b in ordem},
            "primeiro_menos_sexto": round(Q[ordem[0]] - Q[ordem[-1]], 2), "vizinhos": viz,
            "vizinhos_menores_que_delta": sum(v < abs(delta_av1) for v in viz),
            "media_familia": {f: round(mf[f], 2) for f in of},
            "familia_1a_menos_3a": round(mf[of[0]] - mf[of[-1]], 2)}


# ------------------------------------------------------------------------------------------------- tudo
def analisar(D: dict) -> dict:
    """D: ver `carregar`. Puro: tudo o que é lido do disco chega pronto aqui (testável com dados fictícios)."""
    tri, av1 = D["triatlo"], D["av1"]
    r: dict = {}
    # AV1 §3 (T2): âncora e contexto
    g = [x["bruta_iuri"] for x in av1["t2"].values() if x["versao"] == "6.2"]
    h = [x["bruta_iuri"] for x in av1["t2"].values() if x["versao"] == "6.3"]
    gf = [x["final_iuri"] for x in av1["t2"].values() if x["versao"] == "6.2"]
    hf = [x["final_iuri"] for x in av1["t2"].values() if x["versao"] == "6.3"]
    c_r3 = [x for x in tri["t2"].values() if x["id"] == "t2-C-r3"]
    if len(c_r3) != 1:
        raise SystemExit("âncora: t2-C-r3 não está (ou repete) nas peças da T2 do Triatlo")
    r["ancora"] = {"bruta": ancora(c_r3[0]["bruta_iuri"], g), "final": ancora(c_r3[0]["final_iuri"], gf)}
    r["contexto"] = {"final_Q2": contexto(st.mean(hf) - st.mean(gf), D["Q2"]),
                     "bruta": contexto(st.mean(h) - st.mean(g), {x["braco"]: x["bruta_iuri"] for x in tri["t2"].values()})}
    # (a) halo
    niv_t2 = {**{c: x["niv_iuri"] for c, x in tri["t2"].items()}, **{c: x["niv_iuri"] for c, x in av1["t2"].items()}}
    r["a_halo"] = {"t2": halo(niv_t2), "t3": halo({c: x["niv_iuri"] for c, x in tri["t3"].items()}),
                   "t3r_fable": halo(D["t3r_fable"]) if D.get("t3r_fable") else None}
    # (b)
    r["b_pref_nota"] = pref_x_nota(av1["pares_t2"], av1["pref_t2"], {c: x["bruta_iuri"] for c, x in av1["t2"].items()})
    # (c)
    r["c_opus_iuri"] = {
        "spearman": {"t2": spearman_por_criterio({**{c: x["niv_opus"] for c, x in tri["t2"].items()},
                                                  **{c: x["niv_opus"] for c, x in av1["t2"].items()}}, niv_t2),
                     "t3": spearman_por_criterio({c: x["niv_opus"] for c, x in tri["t3"].items()},
                                                 {c: x["niv_iuri"] for c, x in tri["t3"].items()})},
        "pares": {k: pares_implicitos({c: x["bruta_opus"] for c, x in pecas.items()},
                                      {c: x["bruta_iuri"] for c, x in pecas.items()},
                                      {c: FAM[x["braco"]] for c, x in pecas.items()})
                  for k, pecas in (("triatlo_t2", tri["t2"]), ("triatlo_t3", tri["t3"]), ("av1_t2", av1["t2"]))}}
    # tese
    r["H1"] = {p: h1({c: x["palpite_familia"] for c, x in tri[p].items()}, {c: FAM[x["braco"]] for c, x in tri[p].items()})
               for p in ("t2", "t3")}
    r["H2"] = {p: h2({c: x["bruta_iuri"] for c, x in tri[p].items()}, {c: FAM[x["braco"]] for c, x in tri[p].items()})
               for p in ("t2", "t3")}
    r["T2l"] = {p: h2({c: x["bruta_opus"] for c, x in tri[p].items()}, {c: FAM[x["braco"]] for c, x in tri[p].items()})
                for p in ("t2", "t3")}
    r["H3"] = {"t2": amplitude({c: x["bruta_iuri"] for c, x in av1["t2"].items()},
                               {c: x["versao"] for c, x in av1["t2"].items()})}
    r["T4l"] = {p: amplitude({c: x["bruta_opus"] for c, x in av1[p].items()}, {c: x["versao"] for c, x in av1[p].items()})
                for p in ("t2", "t3")}
    for k in ("H3", "T4l"):
        casos = [v["ate_5"] for p in r[k].values() for v in p.values()]
        r[k]["_resumo"] = {"casos": len(casos), "ate_5": sum(casos), "regra_3_de_4": sum(casos) >= 3}
    r["H1"]["_sustenta"] = all(r["H1"][p]["sustenta"] for p in ("t2", "t3"))
    r["H2"]["_sustenta"] = all(r["H2"][p]["sustenta"] for p in ("t2", "t3"))
    r["T2l"]["_sustenta"] = all(r["T2l"][p]["sustenta"] for p in ("t2", "t3"))
    # T5'
    sf = D["t1_sens_fosseis"]  # {braço: {repo: recall | None}}
    repos = sorted({rp for v in sf.values() for rp in v})
    validos = [rp for rp in repos if all(sf[b].get(rp) is not None for b in SEIS)]
    w = kendall_w({rp: {b: sf[b][rp] for b in SEIS} for rp in validos})
    w["repos_fora"] = sorted(set(repos) - set(validos))
    w["leitura"] = (None if w["W"] is None else "estável (≥ 0,7)" if w["W"] >= 0.7
                    else "específico de caso (< 0,4)" if w["W"] < 0.4 else "intermediário")
    r["T5l"] = w
    return r


# ------------------------------------------------------------------------------------------------- carga
def carregar(placar: Path, iuri: Path) -> dict:
    import desblindar as DB
    import medidas_e6 as M6
    P = json.loads(placar.read_text())
    cego = Path("/srv/triatlo/cego")
    tri = {}
    for p in ("t2", "t3"):
        ch = json.loads((cego / f"chave-{p}.json").read_text())
        est = DB.ler_estado(iuri, p)
        cods = list(P[p]["pecas"])
        op = M6.ler_juiz(M6.BASE, p, "opus", cods)
        sem_rot = {c for c, x in P[p]["pecas"].items() if x["detalhe"].get("sem_roteiro")}
        tri[p] = {c: {"braco": x["braco"], "id": ch[c]["id"],
                      "niv_iuri": {**est["notas"][c]["n"], **({"C5": 0} if c in sem_rot else {})},
                      "niv_opus": {**op[c]["n"], **({"C5": 0} if c in sem_rot else {})},
                      "bruta_iuri": x["bruta"], "final_iuri": x["final"],
                      "bruta_opus": P["e6"][p]["notas_brutas"]["opus"][c],
                      "palpite_familia": ((est.get("pos") or {}).get(c) or {}).get("familia")}
                  for c, x in P[p]["pecas"].items()}
    cav = Path("/srv/triatlo/cego-av1")
    chav = json.loads((cav / "chave-av1.json").read_text())
    iu2 = json.loads(Path("/srv/triatlo/julgamentos/iuri-backup-av1/2026-12-14-1020/julgamento/t2.json").read_text())
    av1: dict = {}
    for p in ("t2", "t3"):
        w = DB.pesos(p)
        cods = sorted(c for c, v in chav.items() if not c.startswith("_") and v["id"].startswith(f"av1-{p}-"))
        op = M6.ler_juiz(Path("/srv/triatlo/julgamentos/av1"), p, "opus", cods)
        av1[p] = {}
        for c in cods:
            sem_rot = False
            if p == "t3":
                dirs = list((cav / "t3" / "iuri").glob(f"*-{c}"))
                rt = dirs[0] / "roteiro.md" if dirs else None
                sem_rot = not (rt and rt.exists() and rt.read_text().strip())
            x = {"versao": "6.3" if chav[c]["braco"] == "H" else "6.2", "id": chav[c]["id"], "braco": chav[c]["braco"],
                 "niv_opus": op[c]["n"], "bruta_opus": round(M6.bruta(op[c]["n"], w, sem_rot), 2)}
            if p == "t2":
                x["niv_iuri"] = iu2["notas"][c]["n"]
                x["bruta_iuri"] = round(M6.bruta(iu2["notas"][c]["n"], w), 2)
                x["final_iuri"] = iu2["notas_final"][c]
            av1[p][c] = x
    av1["pares_t2"] = [[d["cod"] for d in par] for par in chav["_pares_t2"]]
    av1["pref_t2"] = iu2["pref"]
    import analise_t3r as T3R
    t3r = {it: {k: int(bool(d[k])) for k in T3R.KS}
           for it in sorted(x["id"] for x in T3R.PR.plano())
           for d in [json.loads((T3R.JUL / "fable" / T3R.chk_id(it) / "resultado.json").read_text())]}
    t1 = P["t1"].get("combinado") or P["t1"]["por_juiz"]["opus"]
    sf = {b: {rp: (m or {}).get("sens_fosseis") for rp, m in t1["tabela"][b].items()} for b in SEIS}
    return {"triatlo": tri, "av1": av1, "Q2": P["Q2"], "t3r_fable": t3r, "t1_sens_fosseis": sf,
            "_fonte_t1": "combinado" if P["t1"].get("combinado") else "por_juiz.opus"}


def relatorio(r: dict) -> str:
    def j(x):
        return json.dumps(x, ensure_ascii=False)

    L = ["# Análises pós-chave (pré-especificadas em 12/12; script de 14/12)", ""]
    a = r["ancora"]
    L += ["## AV1 §3, T2: âncora e contexto", "",
          f"- Âncora (bruta): t2-C-r3 {a['bruta']['t2_C_r3']} × média G {a['bruta']['media_G']} → "
          f"{a['bruta']['C_r3_menos_G']:+}; (final): {a['final']['C_r3_menos_G']:+}"]
    for k, c in r["contexto"].items():
        L.append(f"- Contexto ({k}): Δ AV1 {c['delta_av1']:+} · ordem {''.join(c['ordem'])} · 1º−6º "
                 f"{c['primeiro_menos_sexto']} · vizinhos {c['vizinhos']} ({c['vizinhos_menores_que_delta']} menores "
                 f"que |Δ|) · famílias {j(c['media_familia'])} (1ª−3ª {c['familia_1a_menos_3a']})")
    L += ["", "## (a) Halo", ""]
    for k, h in r["a_halo"].items():
        if h:
            L.append(f"- {k}: {h['n_pecas']} peças; r médio {h['r_medio']}; 1º componente {h['pc1_frac']} "
                     f"(fator global: {h['fator_global']}); constantes {h['constantes']}")
    b = r["b_pref_nota"]
    L += ["", "## (b) Preferência × nota (AV1 T2)", "", f"- concorda {b['concorda']}/{b['n']}; empate de nota "
          f"{b['empate_de_nota']}; {j(b['pares'])}", "", "## (c) Opus × Iúri", ""]
    for p, s in r["c_opus_iuri"]["spearman"].items():
        L.append(f"- Spearman {p} ({s['n_pecas']} peças): média {s['media']}; {j(s['por_criterio'])}")
    for k, pr in r["c_opus_iuri"]["pares"].items():
        L.append(f"- pares {k}: {j(pr)}")
    L += ["", "## Tese", ""]
    for p in ("t2", "t3"):
        x = r["H1"][p]
        L.append(f"- H1 {p}: formados {x['formados']}/3, rótulo certo {x['rotulo_certo']}/3 → "
                 f"{'sustenta' if x['sustenta'] else 'não sustenta'}; {j(x['pares'])}")
    L.append(f"- **H1: {'SUSTENTA' if r['H1']['_sustenta'] else 'NÃO SUSTENTA'}** (≥ 2/3 em cada prova)")
    for k, nome in (("H2", "H2 (Iúri)"), ("T2l", "T2' (Opus)")):
        for p in ("t2", "t3"):
            x = r[k][p]
            L.append(f"- {nome} {p}: irmãs {x['media_irmas']} × outras {x['media_outras']}")
        L.append(f"- **{nome}: {'SUSTENTA' if r[k]['_sustenta'] else 'NÃO SUSTENTA'}**")
    for k, nome in (("H3", "H3 (Iúri; a T3 caiu, D-AV1-1/2)"), ("T4l", "T4' (Opus)")):
        s = r[k]["_resumo"]
        det = {p: v for p, v in r[k].items() if p != "_resumo"}
        L.append(f"- {nome}: {s['ate_5']}/{s['casos']} casos ≤ 5 → regra '≥ 3 de 4': {s['regra_3_de_4']}; {j(det)}")
    w = r["T5l"]
    L.append(f"- T5': W = {w['W']} ({w['m']} repos × {w['n']} braços; fora: {w['repos_fora']}) → {w['leitura']}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--placar", type=Path, required=True)
    ap.add_argument("--iuri", type=Path, required=True)
    ap.add_argument("--saida", type=Path)
    a = ap.parse_args()
    D = carregar(a.placar, a.iuri)
    r = analisar(D)
    r["_fonte_t1"] = D["_fonte_t1"]
    txt = relatorio(r)
    if a.saida:
        a.saida.write_text(txt)
        a.saida.with_suffix(".json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    print(txt)


if __name__ == "__main__":
    main()
