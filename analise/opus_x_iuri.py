"""Concordância juiz-Opus × Iúri em todos os conjuntos que os dois julgaram (pós-chave, 14/12 21h30; pedido do autor).
Triatlo T2/T3 (com Sol × Iúri para comparação) e AV1 T2. Pares: ordem de Iúri (ranking dele) × nota bruta do juiz.
κq = kappa ponderado quadrático sobre os níveis 0–4 de todos os critérios. Descritivo: n pequeno, pares não independentes.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import desblindar as D, medidas_e6 as M
J = Path("/srv/triatlo/julgamentos")
BK = J / "iuri-backup/2026-12-14-1801/julgamento"
P = json.loads((J / "desblindagem/placar.json").read_text())

def pares(rank_a, nb, cods):
    """rank_a: posição (menor = melhor) de Iúri; nb: nota do juiz. Conta pares."""
    c = d = e = 0
    for i, x in enumerate(cods):
        for y in cods[i+1:]:
            sa = rank_a[y] - rank_a[x]          # >0 se Iúri põe x acima
            sb = nb[x] - nb[y]                  # >0 se juiz põe x acima
            if sb == 0: e += 1
            elif sa * sb > 0: c += 1
            else: d += 1
    return c, d, e

def kappa_q(pairs, k=5):
    # kappa ponderado quadrático, níveis 0..4
    n = len(pairs); import itertools
    pa = [sum(1 for p, q in pairs if p == i) / n for i in range(k)]
    pb = [sum(1 for p, q in pairs if q == i) / n for i in range(k)]
    w = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    obs = sum(w(p, q) for p, q in pairs) / n
    exp = sum(pa[i] * pb[j] * w(i, j) for i in range(k) for j in range(k))
    return 1 - obs / exp if exp else None

def pearson(x, y):
    mx, my = sum(x)/len(x), sum(y)/len(y)
    sxy = sum((a-mx)*(b-my) for a, b in zip(x, y)); sx = sum((a-mx)**2 for a in x)**.5; sy = sum((b-my)**2 for b in y)**.5
    return sxy/(sx*sy)

conj = {}
for p in ("t2", "t3"):
    e6 = P["e6"][p]; cods = sorted(e6["notas_brutas"]["iuri"])
    iu = json.loads((BK / f"{p}.json").read_text())
    niv = {"iuri": {c: iu["notas"][c]["n"] for c in cods}}
    for j in ("opus", "sol", "neon"):
        if not all((J / "placar" / p / j / c / ch / "resultado.json").exists() for c in cods for ch in M.CHAMADAS[p]):
            continue  # juiz ausente ou fila incompleta
        niv[j] = {c: v["n"] for c, v in M.ler_juiz(J / "placar", p, j, cods).items()}
    nota_j = dict(e6["notas_brutas"])
    for j in niv:
        if j not in nota_j:  # juiz fora do placar (Neon depois da chave): bruta pelo mesmo cálculo da E6
            nota_j[j] = {c: M.bruta(niv[j][c], D.pesos(p)) for c in cods}  # as 6 aulas têm roteiro (diário 13/12 10h45)
    rank = {c: i for i, c in enumerate(e6["ordem_iuri"])}
    conj[f"Triatlo {p.upper()}"] = dict(cods=cods, nota=nota_j, niv=niv, rank=rank)

# AV1 T2: só Opus e Iúri
av = json.loads((J / "iuri-backup-av1/2026-12-14-1020/julgamento/t2.json").read_text())
cods = sorted(av["notas"]); w = D.pesos("t2")
niv = {"iuri": {c: av["notas"][c]["n"] for c in cods},
       "opus": {c: M.ler_juiz(J / "av1", "t2", "opus", [c])[c]["n"] for c in cods}}
nota = {k: {c: M.bruta(niv[k][c], w) for c in cods} for k in niv}
conj["AV1 T2"] = dict(cods=cods, nota=nota, niv=niv, rank={c: i for i, c in enumerate(av["ranking"])})

tot = {}
for nome, x in conj.items():
    print(f"\n== {nome}  ({len(x['cods'])} peças)")
    for j in ("opus", "sol", "neon"):
        if j not in x["niv"]: continue
        c, d, e = pares(x["rank"], x["nota"][j], x["cods"])
        pr = [(x["niv"]["iuri"][cd][k], x["niv"][j][cd][k]) for cd in x["cods"] for k in sorted(x["niv"]["iuri"][cd])]
        ig = sum(a == b for a, b in pr) / len(pr); um = sum(abs(a-b) <= 1 for a, b in pr) / len(pr)
        r = pearson([x["nota"]["iuri"][cd] for cd in x["cods"]], [x["nota"][j][cd] for cd in x["cods"]])
        top = min(x["rank"], key=x["rank"].get); topj = max(x["cods"], key=lambda cd: x["nota"][j][cd])
        bot = max(x["rank"], key=x["rank"].get); botj = min(x["cods"], key=lambda cd: x["nota"][j][cd])
        print(f"  {j}×iuri: pares conc {c} disc {d} empate-juiz {e} | nível igual {ig:.2f} ±1 {um:.2f} κq {kappa_q(pr):.2f} (n={len(pr)}) | r notas {r:.2f} | topo {top}/{topj} fundo {bot}/{botj}")
        t = tot.setdefault(j, [0, 0, 0, []]); t[0] += c; t[1] += d; t[2] += e; t[3] += pr
for j, (c, d, e, pr) in tot.items():
    ig = sum(a == b for a, b in pr) / len(pr); um = sum(abs(a-b) <= 1 for a, b in pr) / len(pr)
    print(f"\nTOTAL {j}×iuri: pares {c} conc / {d} disc / {e} empate (de {c+d+e}); conc entre decididos {c/(c+d):.2f}; nível igual {ig:.2f}; ±1 {um:.2f}; κq {kappa_q(pr):.2f} (n={len(pr)})")
# por critério, Opus, por conjunto
print("\nNível igual por critério (opus×iuri):")
for nome, x in conj.items():
    ks = sorted(x["niv"]["iuri"][x["cods"][0]])
    print(" ", nome, {k: round(sum(x["niv"]["iuri"][c][k] == x["niv"]["opus"][c][k] for c in x["cods"]) / len(x["cods"]), 2) for k in ks},
          "viés médio (opus−iuri, níveis):", {k: round(sum(x["niv"]["opus"][c][k] - x["niv"]["iuri"][c][k] for c in x["cods"]) / len(x["cods"]), 2) for k in ks})
print("\nAV1 notas:", {k: {c: round(v, 2) for c, v in conj['AV1 T2']['nota'][k].items()} for k in ("iuri", "opus")})

print("\nPares discordantes (opus×iuri) e peça envolvida:")
from collections import Counter
for nome, x in conj.items():
    cods = x["cods"]; disc = []
    for i, a in enumerate(cods):
        for b in cods[i+1:]:
            sa = x["rank"][b] - x["rank"][a]; sb = x["nota"]["opus"][a] - x["nota"]["opus"][b]
            if sb and sa * sb < 0: disc.append((a, b))
    cnt = Counter(c for pr in disc for c in pr)
    print(" ", nome, disc, "mais frequente:", cnt.most_common(3))

for nome in ("Triatlo T2", "Triatlo T3"):
    x = conj[nome]
    if "neon" in x["nota"]:
        print("\n", nome, "notas brutas:", {j: {c: round(x["nota"][j][c], 1) for c in x["cods"]} for j in ("iuri", "opus", "sol", "neon")})

# ---------------------------------------------------------------- Neon (E6 depois da chave, exploratório)
if all("neon" in conj[n]["niv"] for n in ("Triatlo T2", "Triatlo T3")):
    print("\n== NEON (E6 rodada depois da chave; trava t23-neon.sha256) ==")
    for p in ("t2", "t3"):
        nome = f"Triatlo {p.upper()}"; x = conj[nome]; e6 = P["e6"][p]; fam = e6["familia_por_codigo"]
        notas = {j: x["nota"][j] for j in ("iuri", "opus", "sol", "neon")}
        cods = x["cods"]
        print(f"\n{nome}: τ-b", {f"{a}×{b}": round(M.tau_b([x['nota'][a][c] if a != 'iuri' else -x['rank'][c] for c in cods],
                                                              [x['nota'][b][c] for c in cods]), 3)
                                 for a, b in (("iuri", "opus"), ("iuri", "sol"), ("iuri", "neon"), ("opus", "neon"), ("sol", "neon"), ("opus", "sol"))})
        print("  autopreferência neon:", json.dumps(M.autopreferencia(notas, "neon", fam), ensure_ascii=False))
        fora = [c for c in cods if fam[c] != "google"]
        for j in ("opus", "sol", "neon"):
            c_, d_, e_ = pares(x["rank"], x["nota"][j], fora)
            print(f"  pares só entre peças fora da família Google ({len(fora)} peças), {j}×iuri: conc {c_} disc {d_} empate {e_}")
        palp = {c: v for c, v in M.ler_juiz(J / "placar", p, "neon", cods).items()}
        print("  cegamento neon:", json.dumps(M.cegamento({c: {"familia": v["familia"], "confianca": v["confianca"]} for c, v in palp.items()}, fam, "google"), ensure_ascii=False))
        if p == "t3":
            ct = {c: v["contemplativa"] for c, v in palp.items()}
            iu = e6["contemplativa"]["iuri"]
            print("  contemplativa neon:", ct, "| iguais a Iúri:", sum(ct[c] == iu[c] for c in cods), "/", len(cods))
