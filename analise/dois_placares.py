"""Dois placares (autor, 15/12 15h57): o dele e o dos juízes-modelo na T2 e na T3. Pós-chave, descritivo.

Uso: python3 analise/dois_placares.py > relatorio/dois-placares.md

- T1: uma nota só, comum aos dois (maioria de Opus, Sol e Neon); Iúri não julgou código.
- T2/T3, placar do leitor: nota de Iúri (E3); é o que decide (E6 §1). Placar dos modelos: média simples de Opus, Sol
  e Neon. Os dois descontam as mesmas penalidades automáticas.
- Sensibilidades do placar dos modelos: sem o Neon (que julgou depois da chave), cada juiz sozinho, e só juízes de
  fora da casa da peça.
- Registro (protocolo §8): nota = 50 % painel (dois juízes de fora da casa) + 50 % Iúri. Aproximação: o painel aqui é
  Opus, Sol e Neon (o previsto era outro trio), sem a regra de discrepância, com uma peça por modelo.
Fonte das notas: `custo_eficiencia.notas()` (confere que a coluna de Iúri reproduz o placar oficial).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import custo_eficiencia as CE  # noqa: E402
import medidas_e6 as M  # noqa: E402

BR, NOME, br = CE.BR, CE.NOME, CE.br
CASA_JUIZ = {"opus": "AB", "sol": "CD", "neon": "EF"}
EMPATE = 5.0


def fontes(N: dict) -> dict:
    """fontes[nome][prova][braço], T2 e T3."""
    media = lambda n, js, b: sum(n[j][b] for j in js) / len(js)  # noqa: E731
    fora = lambda b: [j for j, c in CASA_JUIZ.items() if b not in c]  # noqa: E731
    F = {}
    for p in ("t2", "t3"):
        n = N[p]
        col = {"Iúri": n["Iúri"], "três juízes": {b: media(n, CASA_JUIZ, b) for b in BR},
               "Opus e Sol": {b: media(n, ("opus", "sol"), b) for b in BR},
               "só Opus": n["opus"], "só Sol": n["sol"], "só Neon": n["neon"],
               "só juízes de fora da casa": {b: media(n, fora(b), b) for b in BR}}
        col["registro aproximado (50/50)"] = {b: (n["Iúri"][b] + media(n, fora(b), b)) / 2 for b in BR}
        for k, v in col.items():
            F.setdefault(k, {})[p] = v
    return F


def main():
    N = CE.notas()
    t1 = N["t1"]["juízes (combinado)"]
    F = fontes(N)
    for b in BR:  # o placar do leitor tem de ser o oficial
        assert abs((t1[b] + F["Iúri"]["t2"][b] + F["Iúri"]["t3"][b]) / 3 - CE.P["composto"][b]) < 0.01
    print("# Dois placares: leitor e juízes-modelo\n\nGerado por `analise/dois_placares.py`.\n")
    for nome, f in F.items():
        comp = {b: (t1[b] + f["t2"][b] + f["t3"][b]) / 3 for b in BR}
        print(f"## {nome}\n\n| modelo | T1 | T2 | T3 | composto |\n|---|---|---|---|---|")
        for b in sorted(BR, key=lambda b: -comp[b]):
            print(f"| {NOME[b]} | {br(t1[b])} | {br(f['t2'][b])} | {br(f['t3'][b])} | {br(comp[b])} |")
        for p in ("t2", "t3"):
            o = sorted(BR, key=lambda b: -f[p][b])
            emp = [NOME[b] for b in o if f[p][o[0]] - f[p][b] < EMPATE]
            print(f"\n{p.upper()}: {' > '.join(NOME[b] for b in o)}; margem {br(f[p][o[0]] - f[p][o[1]])}; a menos de 5 do líder: "
                  f"{', '.join(emp)}; τ-b com Iúri {br(M.tau_b([f[p][b] for b in BR], [F['Iúri'][p][b] for b in BR]))}.")
        print()


if __name__ == "__main__":
    main()
