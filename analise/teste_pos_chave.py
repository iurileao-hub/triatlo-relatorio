"""Testes de `analise/pos_chave.py` com dados FICTÍCIOS (nada cego é lido). Uso: python3 -I analise/teste_pos_chave.py
Valores esperados calculados à mão nos comentários."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pos_chave as PC  # noqa: E402

FALHAS = []


def ok(cond, msg):
    if not cond:
        FALHAS.append(msg)


def perto(a, b, tol=1e-3):
    return a is not None and abs(a - b) <= tol


# postos com empate: [1, 1, 2] → 1,5 1,5 3
ok(PC.postos([1, 1, 2]) == [1.5, 1.5, 3.0], "postos com empate")
ok(PC.postos([3, 1, 2]) == [3.0, 1.0, 2.0], "postos simples")
# Spearman: monótona = 1; invertida = −1; constante = None
ok(perto(PC.spearman([1, 2, 3, 4], [10, 20, 30, 99]), 1.0), "spearman monótona")
ok(perto(PC.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0), "spearman invertida")
ok(PC.spearman([1, 1, 1], [1, 2, 3]) is None, "spearman constante")
# com empate: x=[1,1,2,3], y=[1,2,3,4] → postos x 1,5 1,5 3 4; r de Pearson = 0,9487
ok(perto(PC.spearman([1, 1, 2, 3], [1, 2, 3, 4]), 0.9487), "spearman com empate")
# maior autovalor de [[1, .5], [.5, 1]] = 1,5
ok(perto(PC.autovalor_maior([[1, .5], [.5, 1]]), 1.5), "autovalor 2x2")

# Kendall W
ok(perto(PC.kendall_w({"r1": {"a": 3, "b": 2, "c": 1}, "r2": {"a": 3, "b": 2, "c": 1}})["W"], 1.0), "W idênticas")
ok(perto(PC.kendall_w({"r1": {"a": 3, "b": 2, "c": 1}, "r2": {"a": 1, "b": 2, "c": 3}})["W"], 0.0), "W opostas")
# idênticas COM empate: sem a correção de T o W daria 0,75; com a correção, 1
ok(perto(PC.kendall_w({"r1": {"a": 1, "b": 1, "c": 0}, "r2": {"a": 1, "b": 1, "c": 0}})["W"], 1.0), "W com empate")
# 3 avaliadores × 3 objetos: postos (3,2,1), (3,1,2), (2,3,1) → somas 8,6,4; média 6; S = 8; W = 12·8/(9·24) = 0,444
ok(perto(PC.kendall_w({"x": {"a": 3, "b": 2, "c": 1}, "y": {"a": 3, "b": 1, "c": 2},
                       "z": {"a": 2, "b": 3, "c": 1}})["W"], 0.444), "W 3×3")

# halo: critérios idênticos → r 1, 1º componente 100 %; constante sai
niv = {f"p{i}": {"C1": i, "C2": i, "C3": i, "C4": 2} for i in range(5)}
h = PC.halo(niv)
ok(h["r_medio"] == 1.0 and perto(h["pc1_frac"], 1.0) and h["constantes"] == ["C4"] and h["fator_global"], "halo 1 fator")
# C1 e C2 opostos, C3 independente de ambos → r médio −1/3, 1º componente (2/3)
niv = {"p0": {"C1": 1, "C2": 4, "C3": 2}, "p1": {"C1": 2, "C2": 3, "C3": 4}, "p2": {"C1": 3, "C2": 2, "C3": 1},
       "p3": {"C1": 4, "C2": 1, "C3": 3}}
h = PC.halo(niv)
ok(perto(h["matriz"]["C1"]["C2"], -1.0), "halo r oposto")
ok(perto(h["matriz"]["C1"]["C3"], 0.0) and perto(h["r_medio"], -1 / 3) and perto(h["pc1_frac"], 2 / 3),
   "halo: r(C1,C3) = 0, r médio −1/3, 1º componente 2/3")
ok(not h["fator_global"], "halo sem fator global")

# (b) preferência × nota
b = PC.pref_x_nota([["x", "y"], ["z", "w"]], {"y|x": "x", "z|w": "w"}, {"x": 70, "y": 60, "z": 50, "w": 50})
ok(b["concorda"] == 1 and b["empate_de_nota"] == 1, "(b) concorda e empate, chave em qualquer ordem")

# (c) pares implícitos: A (anthropic), C (openai), E (google)
fam = {"a": "anthropic", "c": "openai", "e": "google"}
op = {"a": 90, "c": 50, "e": 40}  # Opus: a > c > e
iu = {"a": 40, "c": 60, "e": 30}  # Iúri: c > a > e  → par (a, c) discorda, Opus pôs a Anthropic acima
pr = PC.pares_implicitos(op, iu, fam)
ok(pr["todos"]["n"] == 3 and pr["todos"]["concorda"] == 2 and pr["todos"]["discorda"] == 1, "(c) contagem")
ok(pr["com_anthropic"]["discorda"] == 1 and pr["sem_anthropic"]["concorda"] == 1, "(c) com/sem Anthropic")
ok(pr["discordancias_uma_anthropic"] == {"opus_pos_anthropic_acima": 1, "opus_pos_anthropic_abaixo": 0}, "(c) direção")
ok(PC.pares_implicitos({"a": 5, "c": 5}, {"a": 1, "c": 2}, fam)["todos"]["empate"] == 1, "(c) empate")

# H1
famp = {"a": "anthropic", "b": "anthropic", "c": "openai", "d": "openai", "e": "google", "f": "google"}
certo = dict(famp)
x = PC.h1(certo, famp)
ok(x["formados"] == 3 and x["rotulo_certo"] == 3 and x["sustenta"], "H1 tudo certo")
trocado = {"a": "google", "b": "google", "c": "anthropic", "d": "anthropic", "e": "openai", "f": "openai"}
x = PC.h1(trocado, famp)
ok(x["formados"] == 3 and x["rotulo_certo"] == 0, "H1 agrupa certo com rótulos trocados")
tres = {"a": "openai", "b": "openai", "c": "openai", "d": "google", "e": "nao_sei", "f": "nao_sei"}
x = PC.h1(tres, famp)
ok(x["formados"] == 0 and not x["sustenta"], "H1: rótulo em 3 peças não forma par; 'não sei' não forma par")

# H2
x = PC.h2({"a": 80, "b": 78, "c": 50, "d": 52, "e": 20, "f": 25}, famp)
ok(x["n_irmas"] == 3 and x["n_outras"] == 12 and x["media_irmas"] == 3.0 and x["sustenta"], "H2")

# amplitude e âncora
x = PC.amplitude({"g1": 60, "g2": 66, "h1": 70, "h2": 71}, {"g1": "6.2", "g2": "6.2", "h1": "6.3", "h2": "6.3"})
ok(x["6.2"]["amplitude"] == 6 and not x["6.2"]["ate_5"] and x["6.3"]["ate_5"], "amplitude")
ok(PC.amplitude({"g1": 60, "g2": 65}, {"g1": "6.2", "g2": "6.2"})["6.2"]["ate_5"], "amplitude = 5 conta (≤ 5)")
ok(PC.ancora(55, [60, 64])["C_r3_menos_G"] == -7.0, "âncora")
c = PC.contexto(11.3, {"A": 80, "B": 75, "C": 70, "D": 50, "E": 49, "F": 48})
ok(c["primeiro_menos_sexto"] == 32 and c["vizinhos"] == [5, 5, 20, 1, 1] and c["vizinhos_menores_que_delta"] == 4,
   "contexto vizinhos")
ok(c["media_familia"] == {"anthropic": 77.5, "openai": 60.0, "google": 48.5} and c["familia_1a_menos_3a"] == 29.0,
   "contexto famílias")

# ponta a ponta com um D fictício
def peca(braco, id_, nv, bi, bo, palp):
    return {"braco": braco, "id": id_, "niv_iuri": {"C1": nv, "C2": nv, "C3": 4 - nv},
            "niv_opus": {"C1": nv, "C2": 2, "C3": nv}, "bruta_iuri": bi, "final_iuri": bi - 1, "bruta_opus": bo,
            "palpite_familia": palp}


tri = {p: {f"{p}{b}": peca(b, f"{p}-{b}-r{'3' if b == 'C' else '1'}", i % 5, 40 + 5 * i, 50 + 3 * i, PC.FAM[b])
           for i, b in enumerate(PC.SEIS)} for p in ("t2", "t3")}
av = {p: {f"{p}{v}{k}": {"versao": "6.2" if v == "G" else "6.3", "braco": v, "id": f"av1-{p}-{v}-r{k}",
                         "niv_iuri": {"C1": k, "C2": k + 1, "C3": 2}, "niv_opus": {"C1": k, "C2": 1, "C3": k + 1},
                         "bruta_iuri": 60 + 10 * (v == "H") + k, "final_iuri": 60 + 10 * (v == "H") + k,
                         "bruta_opus": 55 + k}
          for v in "GH" for k in (1, 2)} for p in ("t2", "t3")}
av["pares_t2"] = [["t2G1", "t2H1"], ["t2G2", "t2H2"]]
av["pref_t2"] = {"t2G1|t2H1": "t2H1", "t2H2|t2G2": "t2G2"}
D = {"triatlo": tri, "av1": av, "Q2": {b: tri["t2"][f"t2{b}"]["final_iuri"] for b in PC.SEIS},
     "t3r_fable": {f"i{k}": {"k1": 1, "k2": k % 2, "k3": 1, "k4": k // 2, "k5": 1} for k in range(4)},
     "t1_sens_fosseis": {b: {"r1": i / 5, "r2": i / 5, "r3": None} for i, b in enumerate(PC.SEIS)}}
r = PC.analisar(D)
ok(r["ancora"]["bruta"]["C_r3_menos_G"] == 50 - 61.5, "ponta: âncora (C = 50; G = 61, 62)")
ok(r["contexto"]["final_Q2"]["delta_av1"] == 10.0, "ponta: Δ AV1")
ok(r["H1"]["_sustenta"] and r["H1"]["t2"]["formados"] == 3, "ponta: H1")
ok(r["b_pref_nota"]["concorda"] == 1, "ponta: (b) H1 preferido (71 > 61); G2 preferido (62 < 72) discorda")
ok(r["T5l"]["W"] == 1.0 and r["T5l"]["repos_fora"] == ["r3"] and r["T5l"]["m"] == 2, "ponta: T5' (r3 sem fóssil sai)")
ok(r["H3"]["_resumo"] == {"casos": 2, "ate_5": 2, "regra_3_de_4": False}, "ponta: H3 só T2 (2 casos)")
ok(r["T4l"]["_resumo"]["casos"] == 4, "ponta: T4' 4 casos")
ok(r["a_halo"]["t2"]["n_pecas"] == 10 and r["a_halo"]["t3"]["n_pecas"] == 6, "ponta: halo 10 e 6 peças")
ok(r["c_opus_iuri"]["spearman"]["t2"]["n_pecas"] == 10, "ponta: (c) 10 peças na T2")
txt = PC.relatorio(r)
ok("H1: SUSTENTA" in txt and "T5'" in txt, "relatório")

# âncora ausente → recusa
D2 = {**D, "triatlo": {**tri, "t2": {c: {**x, "id": x["id"].replace("C-r3", "C-r1")} for c, x in tri["t2"].items()}}}
try:
    PC.analisar(D2)
    FALHAS.append("âncora ausente não recusou")
except SystemExit:
    pass

print("FALHAS:" if FALHAS else "OK: todos os casos passaram", *FALHAS, sep="\n- ")
sys.exit(1 if FALHAS else 0)
