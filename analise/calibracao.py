"""Calibração dos juízes nas peças do piloto (E1 §5.1, E2 §4): severidade por juiz, discrepâncias pela regra da
mecânica §1 e acerto do palpite de família. As peças do piloto são descartáveis (fora do placar); abrir a chave da
calibração não abre nada do placar.

Uso: python3 analise/calibracao.py [--saida analise/calibracao-juizes.md]
"""
import json
import sys
from itertools import combinations
from pathlib import Path

BASE = Path("/srv/triatlo/julgamentos/calibracao")
CHAVES = Path("/srv/triatlo/cego-calibracao")
PESOS = {"t2": [25, 25, 15, 15, 15, 5], "t3": [25, 15, 15, 15, 10, 10, 10]}
FAMILIA = {"A": "anthropic", "B": "anthropic", "C": "openai", "D": "openai", "E": "google", "F": "google"}
JUIZES = ("fable", "astra", "carbon")


def ler(t, j, cod, chamada):
    p = BASE / t / j / cod / chamada / "resultado.json"
    return json.loads(p.read_text()) if p.exists() else None


def nota(niveis, t):
    return sum(w * n / 4 for w, n in zip(PESOS[t], niveis))


def main():
    saida = Path(sys.argv[sys.argv.index("--saida") + 1]) if "--saida" in sys.argv else None
    L = ["# Calibração dos juízes (piloto, E1 §5.1)", "",
         "Gerado por `analise/calibracao.py`. Nota 0–100 antes das penalidades de script; discrepância = Δ ≥ 2 níveis "
         "em algum critério ou Δ > 10 na nota (mecânica §1). Família real tirada da chave da calibração.", ""]
    acertos = {j: [0, 0] for j in JUIZES}
    medias = {}
    for t in ("t2", "t3"):
        chave = json.loads((CHAVES / f"chave-{t}.json").read_text())
        L += [f"## {t.upper()}", "", "| peça | braço | " + " | ".join(f"{j} (níveis → nota)" for j in JUIZES) + " | discrepância |",
              "|---|---|" + "---|" * len(JUIZES) + "---|"]
        for cod, info in sorted(chave.items(), key=lambda x: x[1]["braco"]):
            niv, cel = {}, []
            for j in JUIZES:
                r = ler(t, j, cod, "nota")
                if not r:
                    cel.append("—")
                    continue
                niv[j] = [c["nivel"] for c in r["resposta"]["criterios"].values()]
                q = nota(niv[j], t)
                medias.setdefault((j, t), []).append(q)
                g = ler(t, j, cod, "cegamento")
                palp = ""
                if g:
                    fp = g["resposta"]["familia_palpite"]
                    acertos[j][0] += fp == FAMILIA[info["braco"]]
                    acertos[j][1] += 1
                    palp = f"; palpite {fp} ({g['resposta']['confianca']})"
                cel.append(f"{''.join(map(str, niv[j]))} → {q:.1f}{palp}")
            disc = []
            for a, b in combinations(niv, 2):
                dn = max(abs(x - y) for x, y in zip(niv[a], niv[b]))
                dq = abs(nota(niv[a], t) - nota(niv[b], t))
                if dn >= 2 or dq > 10:
                    disc.append(f"{a}×{b} (Δnível {dn}, Δnota {dq:.1f})")
            L.append(f"| {cod} | {info['braco']} | " + " | ".join(cel) + f" | {'; '.join(disc) or 'não'} |")
        L.append("")
    L += ["## Severidade (média da nota) e palpite de família", "",
          "| juiz | T2 | T3 | acerto de família (acaso = 1/3) |", "|---|---|---|---|"]
    for j in JUIZES:
        m = [f"{sum(v) / len(v):.1f} (n={len(v)})" if (v := medias.get((j, t))) else "—" for t in ("t2", "t3")]
        a = f"{acertos[j][0]}/{acertos[j][1]}" if acertos[j][1] else "—"
        L.append(f"| {j} | {m[0]} | {m[1]} | {a} |")
    txt = "\n".join(L) + "\n"
    if saida:
        saida.write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
