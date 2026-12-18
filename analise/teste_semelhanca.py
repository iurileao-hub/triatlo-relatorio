"""Testes de `analise/semelhanca.py` (T3') com dados SINTÉTICOS. Uso: ~/.venv/bin/python analise/teste_semelhanca.py
Parte pura sempre; fumaça dos dois modelos (DINOv2 e Harrier) se estiverem disponíveis."""
from __future__ import annotations

import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semelhanca as S  # noqa: E402

FALHAS = []


def ok(cond, msg):
    if not cond:
        FALHAS.append(msg)


def unit(*v):
    n = math.sqrt(sum(x * x for x in v))
    return [x / n for x in v]


rot = {c: {"braco": c[0], "papel": "placar"} for c in ("A1", "B1", "C1", "D1", "E1", "F1")}
# irmãs quase iguais, famílias em eixos ortogonais
vet = {"A1": unit(1, 0, 0), "B1": unit(1, .1, 0), "C1": unit(0, 1, 0), "D1": unit(.1, 1, 0),
       "E1": unit(0, 0, 1), "F1": unit(0, .1, 1)}
r = S.distancias(vet, rot)
ok(r["so_placar"]["irma"]["n"] == 3 and r["so_placar"]["outra"]["n"] == 12, "3 irmãs e 12 outras")
ok(r["irmas_mais_proximas"] and r["so_placar"]["irma"]["media"] < 0.01, "irmãs próximas")
ok(abs(S.distancias(vet, rot)["pares"][0]["distancia"] - (1 - unit(1, .1, 0)[0])) < 1e-4,
   "distância A1–B1 = 1 − cos (par 0 em ordem alfabética)")
# trocar as irmãs de lugar inverte a regra
vet2 = {"A1": unit(1, 0, 0), "B1": unit(0, 1, 0), "C1": unit(0, 0, 1), "D1": unit(1, 0, 0), "E1": unit(0, 1, 0),
        "F1": unit(0, 0, 1)}
ok(not S.distancias(vet2, rot)["irmas_mais_proximas"], "irmãs distantes")
# extra do braço A: réplica; não entra no só-placar
rot3 = {**rot, "A2": {"braco": "A", "papel": "extra"}}
r = S.distancias({**vet, "A2": unit(1, 0, .05)}, rot3)
ok(r["com_extras"]["replica"]["n"] == 1 and r["so_placar"]["replica"]["n"] == 0, "réplica só com extras")
ok(r["com_extras"]["irma"]["n"] == 4, "extra de A forma par irmã com B")
# rótulo errado (dois do mesmo braço no placar) → recusa
try:
    S.distancias(vet, {**rot, "B1": {"braco": "A", "papel": "placar"}})
    FALHAS.append("placar com réplica não recusou")
except SystemExit:
    pass
ok(S.categoria({"braco": "C"}, {"braco": "D"}) == "irma" and S.categoria({"braco": "A"}, {"braco": "E"}) == "outra",
   "categoria")

# fumaça dos modelos com entradas sintéticas (nenhuma peça)
try:
    from PIL import Image, ImageDraw
    s = S.sessao_dino()
    with tempfile.TemporaryDirectory() as d:
        def poster(nome, faixa):
            im = Image.new("RGB", (990, 1400), "white")
            dr = ImageDraw.Draw(im)
            dr.rectangle([0, 0, 990, faixa], fill="navy")
            dr.ellipse([300, 500, 700, 900], fill="orange")
            im.save(Path(d) / nome)
            return Path(d) / nome
        a, a2, b = poster("a.png", 200), poster("a2.png", 210), poster("b.png", 1300)
        va, va2, vb = (S.vetor_imagem(p, s) for p in (a, a2, b))
        ok(len(va) == 384 and abs(sum(x * x for x in va) - 1) < 1e-4, "DINOv2: 384 dims, L2")
        d_quase = 1 - sum(x * y for x, y in zip(va, va2))
        d_outro = 1 - sum(x * y for x, y in zip(va, vb))
        ok(d_quase < d_outro, f"DINOv2: pôster quase igual mais perto ({d_quase:.4f}) que diferente ({d_outro:.4f})")
    print("fumaça DINOv2: ok")
except ImportError as e:
    print("fumaça DINOv2 pulada:", e)
try:
    sys.path.insert(0, str(S.EMBEDDINGS))
    t1 = "# Chuva de verão\n\nA chuva de verão é forte e curta. " * 30
    t2 = "# Chuva de verão\n\nA chuva de verão é intensa e breve. " * 30
    t3 = "# Juros compostos\n\nO montante cresce de forma exponencial com o tempo. " * 30
    v1, v2, v3 = S.vetor_texto(t1), S.vetor_texto(t2), S.vetor_texto(t3)
    ok(len(v1) == 640, "Harrier: 640 dims")
    ok(1 - sum(x * y for x, y in zip(v1, v2)) < 1 - sum(x * y for x, y in zip(v1, v3)), "Harrier: tema igual mais perto")
    print("fumaça Harrier: ok")
except ImportError as e:
    print("fumaça Harrier pulada:", e)

print("FALHAS:" if FALHAS else "OK: todos os casos passaram", *FALHAS, sep="\n- ")
sys.exit(1 if FALHAS else 0)
