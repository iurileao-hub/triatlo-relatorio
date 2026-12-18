"""Testes da parte pura de `analise/curto_longo.py` (dados FICTÍCIOS). Uso: python3 -I analise/teste_curto_longo.py"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import curto_longo as CL  # noqa: E402

FALHAS = []


def ok(cond, msg):
    if not cond:
        FALHAS.append(msg)


# consistência: AB mostra a como 1, BA mostra b como 1
ok(CL.vencedor_consistente("1", "2", "a", "b") == "a", "a nas duas ordens")
ok(CL.vencedor_consistente("2", "1", "a", "b") == "b", "b nas duas ordens")
ok(CL.vencedor_consistente("1", "1", "a", "b") is None, "viés de posição (sempre a 1ª) = inconsistente")
ok(CL.vencedor_consistente("2", "2", "a", "b") is None, "viés de posição (sempre a 2ª) = inconsistente")

# BT: dois objetos, i vence 3 de 4 → p_i / p_j = 3
p = CL.bradley_terry(["i", "j"], {("i", "j"): 3.0, ("j", "i"): 1.0})
ok(abs(p["i"] / p["j"] - 3.0) < 1e-6, "BT razão 3")


def resultados(ordem_verdadeira, inconsistentes=()):
    """Juiz fictício que escolhe a peça mais alta na `ordem_verdadeira`; nos pares de `inconsistentes`, sempre '1'."""
    pos = {c: i for i, c in enumerate(ordem_verdadeira)}
    out = []
    for a, b in itertools.combinations(sorted(ordem_verdadeira), 2):
        melhor = a if pos[a] < pos[b] else b
        for primeira, segunda in ((a, b), (b, a)):
            v = "1" if (a, b) in inconsistentes else ("1" if melhor == primeira else "2")
            out.append({"_par": [a, b], "_primeira": primeira, "melhor": v})
    return out


iu = ["p3", "p1", "p5", "p2", "p6", "p4"]
op = {"p3": 90, "p1": 80, "p5": 70, "p2": 60, "p6": 50, "p4": 40}
r = CL.analisar_prova(resultados(iu), iu, op)
ok(r["pares"] == 15 and r["consistentes"] == 15, "15 pares consistentes")
ok(r["ordem_curta"] == iu, "ordem curta = ordem verdadeira (BT finito com a regularização)")
ok(r["tau_curto_x_iuri"] == 1.0 and r["tau_curto_x_opus_longo"] == 1.0, "τ = 1")
ok(all(0 < v < float("inf") for v in r["forca_bt"].values()), "forças finitas com uma peça invicta")
r = CL.analisar_prova(resultados(list(reversed(iu))), iu, op)
ok(r["tau_curto_x_iuri"] == -1.0 and r["leitura_contra_iuri"].startswith("não reproduz"), "τ = −1")
r = CL.analisar_prova(resultados(iu, inconsistentes={("p1", "p3")}), iu, op)
ok(r["consistentes"] == 14, "par com viés de posição não conta")
# a curta concorda com o Opus longo e não com Iúri: as duas medidas se separam
op2 = {c: 100 - 10 * i for i, c in enumerate(reversed(iu))}
r = CL.analisar_prova(resultados(list(reversed(iu))), iu, op2)
ok(r["tau_curto_x_iuri"] == -1.0 and r["tau_curto_x_opus_longo"] == 1.0, "separa curto×longo de Opus×Iúri")
try:
    CL.analisar_prova(resultados(iu)[:-1], iu, op)
    FALHAS.append("par com uma ordem só não recusou")
except SystemExit:
    pass

print("FALHAS:" if FALHAS else "OK: todos os casos passaram", *FALHAS, sep="\n- ")
sys.exit(1 if FALHAS else 0)
