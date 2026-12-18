"""Teste das medidas da E6 com juízes FICTÍCIOS (cenário de teste_desblindar.montar) e respostas calculadas à mão.
Roda antes de qualquer leitura das notas reais e da chave. Nada fora de um diretório temporário é tocado.

T2 (pesos 25/25/15/15/15/5; níveis iguais em todos os critérios → bruta = nível × 25):
  Iúri  TA 100 · TB 75 · TC 50 · TD 100 · TE 75 · TF 75; ranking TA, TF, TE, TB, TC, TD
        → ordem por nota com desempate: TA, TD, TF, TE, TB, TC
  Opus  TA 100 · TB 100 · TC 50 · TD 75 · TE 75 · TF 50
  Sol   TA 75 · TB 75 · TC 100 · TD 100 · TE 75 · TF 75
  Famílias: TA, TB anthropic · TC, TD openai · TE, TF google.
  Opus − Iúri: 0, +25, 0, −25, 0, −25 → média −4,17; nível igual em TA, TC, TE → 0,5; |dif.| de nível 0,5.
  Opus − Sol: +25, +25, −50, −25, 0, −25 → média −8,33.
  Autopreferência Opus (anthropic): vs Sol casa (25 + 25)/2 = 25, fora (−50 − 25 + 0 − 25)/4 = −25 → 50;
                                    vs Iúri casa 12,5, fora (0 − 25 + 0 − 25)/4 = −12,5 → 25.
  Autopreferência Sol (openai):     vs Opus casa (50 + 25)/2 = 37,5, fora (−25 − 25 + 0 + 25)/4 = −6,25 → 43,75;
                                    vs Iúri casa (50 + 0)/2 = 25, fora (−25 + 0 + 0 + 0)/4 = −6,25 → 31,25.
  Cegamento Opus: acertos TA, TB, TC, TE = 4/6; chutes "anthropic" 2; Bang anthropic 1, openai 0, google 0,5.
  Cegamento Sol: acertos TC, TD, TF = 3/6; chutes "openai" 3 (TB, TC, TD).
T3 (pesos 25/15/15/15/10/10/10; UE sem roteiro → C5 = 0 para TODOS os avaliadores):
  Iúri UE 67,5 · Opus (4s) UE 90, demais 100 · Sol (2s) UE 45, demais 50.
  Contemplativa: Iúri só em UA ("chegou"); Opus "chegou" → 1/1; Sol "chegou_perto" → 0/1.
Neon presente (3º juiz): Opus vs outros = média de Sol e Neon. Neon T2: TA–TD 50, TE, TF 100.
  Opus Δ vs média(Sol, Neon): TA 100 − 62,5 = 37,5 · TB 37,5 · TC 50 − 75 = −25 · TD 75 − 75 = 0 · TE 75 − 87,5 =
  −12,5 · TF 50 − 87,5 = −37,5 → casa 37,5, fora (−25 + 0 − 12,5 − 37,5)/4 = −18,75 → 56,25.
"""
import shutil
import sys
import tempfile
from pathlib import Path

from scipy.stats import kendalltau

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desblindar as D  # noqa: E402
import medidas_e6 as M6  # noqa: E402
import teste_desblindar as TD  # noqa: E402

falhas = []


def ok(cond, msg):
    print(("ok   " if cond else "FALHA") + " " + msg)
    if not cond:
        falhas.append(msg)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="teste-e6-"))
    kw, _ = TD.montar(tmp)
    r = D.desblindar(saida=tmp / "saida", boot=50, **kw)
    t2, t3 = r["e6"]["t2"], r["e6"]["t3"]
    nb = t2["notas_brutas"]
    ok(nb["iuri"] == {"TA": 100, "TB": 75, "TC": 50, "TD": 100, "TE": 75, "TF": 75}, f"brutas de Iúri T2 {nb['iuri']}")
    ok(nb["opus"] == {"TA": 100, "TB": 100, "TC": 50, "TD": 75, "TE": 75, "TF": 50}, "brutas do Opus T2")
    ok(t2["ordem_iuri"] == ["TA", "TD", "TF", "TE", "TB", "TC"], f"ordem de Iúri com desempate {t2['ordem_iuri']}")
    oi = t2["concordancia"]["opus_x_iuri"]
    ok(oi["dif_media"] == -4.17 and oi["nivel_igual"] == 0.5 and oi["nivel_dif_abs"] == 0.5, f"Opus × Iúri {oi}")
    cods = ["TA", "TB", "TC", "TD", "TE", "TF"]
    esc = {c: 6 - t2["ordem_iuri"].index(c) for c in cods}
    ref = kendalltau([nb["opus"][c] for c in cods], [esc[c] for c in cods]).statistic
    ok(abs(oi["tau_b"] - ref) < 1e-3, f"τ-b Opus × Iúri confere com scipy ({oi['tau_b']} × {ref:.3f})")
    ref2 = kendalltau([nb["opus"][c] for c in cods], [nb["sol"][c] for c in cods]).statistic
    os_ = t2["concordancia"]["opus_x_sol"]
    ok(abs(os_["tau_b"] - ref2) < 1e-3 and os_["dif_media"] == -8.33, f"Opus × Sol τ-b e diferença ({os_})")
    ao, as_ = t2["autopreferencia"]["opus"], t2["autopreferencia"]["sol"]
    ok(ao["vs_outros_juizes"] == {"casa": 25, "fora": -25, "dif_das_difs": 50, "n_casa": 2, "n_fora": 4},
       f"autopreferência Opus vs Sol {ao['vs_outros_juizes']}")
    ok(ao["vs_iuri"]["dif_das_difs"] == 25, f"autopreferência Opus vs Iúri {ao['vs_iuri']}")
    ok(as_["vs_outros_juizes"]["dif_das_difs"] == 43.75 and as_["vs_iuri"]["dif_das_difs"] == 31.25,
       f"autopreferência Sol ({as_['vs_outros_juizes']['dif_das_difs']}, {as_['vs_iuri']['dif_das_difs']})")
    co, cs = t2["cegamento"]["opus"], t2["cegamento"]["sol"]
    ok(co["total"] == {"n": 6, "acertos": 4} and co["chutes_na_propria_familia"] == 2
       and co["anthropic"]["bang"] == 1 and co["openai"]["bang"] == 0 and co["google"]["bang"] == 0.5,
       f"cegamento Opus {co}")
    ok(cs["total"]["acertos"] == 3 and cs["chutes_na_propria_familia"] == 3, f"cegamento Sol {cs['total']}")
    nb3 = t3["notas_brutas"]
    ok(nb3["iuri"]["UE"] == 67.5 and nb3["opus"]["UE"] == 90 and nb3["opus"]["UA"] == 100 and nb3["sol"]["UE"] == 45,
       "T3: roteiro ausente → C5 = 0 para Iúri e para os juízes")
    ok(t3["contemplativa"]["opus_x_iuri"] == {"n": 1, "iguais": 1}
       and t3["contemplativa"]["sol_x_iuri"] == {"n": 1, "iguais": 0}, "contemplativa × Iúri")
    md = (tmp / "saida" / "placar.md").read_text()
    ok("## E6" in md and "NÃO entram na nota" in md and "opus × iuri" in md, "seção da E6 no placar.md")
    ok(r["Q2"] == {"A": 100.0, "F": 75.0, "E": 75.0, "B": 61.0, "C": 40.0, "D": 0.0}
       and r["decisao"]["t2"]["vence_por_margem"] == "A", "E6 não toca Q2 nem a decisão")

    # Neon presente: entra como terceiro juiz e muda a régua "outros juízes"
    TD.juizes_e6(kw["base_e6"], kw["travas"], ("neon",))
    rn = D.desblindar(saida=tmp / "saida-neon", boot=20, **kw)
    an = rn["e6"]["t2"]["autopreferencia"]["opus"]["vs_outros_juizes"]
    ok(rn["e6"]["t2"]["juizes"] == ["opus", "sol", "neon"] and an["dif_das_difs"] == 56.25,
       f"Neon presente: Opus vs média(Sol, Neon) = 56,25 ({an})")
    ok("opus_x_neon" in rn["e6"]["t2"]["concordancia"] and "sol_x_neon" in rn["e6"]["t2"]["concordancia"],
       "pares com o Neon")
    (kw["travas"] / "t23-neon.sha256").unlink()

    # travas: nota de juiz mudada, trava do Sol ausente, chamada faltando → não desblinda
    f = kw["base_e6"] / "t2" / "opus" / "TC" / "nota" / "resultado.json"
    g = f.read_text()
    f.write_text(g.replace('"nivel": 2', '"nivel": 4'))
    e = M6.conferir(kw["base_e6"], kw["travas"], {p: M6.codigos(kw["chaves"], p) for p in ("t2", "t3")},
                    D.P5.conferir_hashes)[0]
    ok(any("opus" in x and "não confere" in x for x in e), f"nota do juiz mudada depois da trava ({e})")
    try:
        D.desblindar(saida=tmp / "s-mudada", boot=10, **kw)
        ok(False, "nota de juiz mudada: deveria parar")
    except SystemExit:
        ok(not (tmp / "s-mudada").exists(), "nota de juiz mudada: não desblinda")
    f.write_text(g)
    ts = kw["travas"] / "t23-sol.sha256"
    gs = ts.read_text()
    ts.unlink()
    e = M6.conferir(kw["base_e6"], kw["travas"], {p: M6.codigos(kw["chaves"], p) for p in ("t2", "t3")},
                    D.P5.conferir_hashes)[0]
    ok(any("sol" in x and "ausente" in x for x in e), "trava do Sol ausente: erro")
    ts.write_text("\n".join(l for l in gs.splitlines() if "t3/sol/UF/cegamento" not in l) + "\n")
    e = M6.conferir(kw["base_e6"], kw["travas"], {p: M6.codigos(kw["chaves"], p) for p in ("t2", "t3")},
                    D.P5.conferir_hashes)[0]
    ok(any("sol" in x for x in e), f"trava sem uma chamada exigida: erro ({e})")
    ts.write_text(gs)
    ok(M6.conferir(kw["base_e6"], kw["travas"], {p: M6.codigos(kw["chaves"], p) for p in ("t2", "t3")},
                   D.P5.conferir_hashes) == ([], ["opus", "sol"]), "restaurado: confere, Neon ausente é permitido")

    ok(M6.tau_b([1, 2, 3], [1, 2, 3]) == 1 and M6.tau_b([1, 2, 3], [3, 2, 1]) == -1 and M6.tau_b([1, 1], [1, 2]) is None,
       "τ-b: extremos e caso degenerado")
    shutil.rmtree(tmp)
    print("RESULTADO:", "PASSOU" if not falhas else f"FALHOU ({len(falhas)})")
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main())
