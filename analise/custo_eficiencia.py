"""Custo × nota por prova e por fonte de nota (pós-chave; pedido de autor, 15/12 06h18).

Uso: python3 analise/custo_eficiencia.py > relatorio/custo-eficiencia.md

Pergunta: que modelo escolher para cada tipo de tarefa, pesando qualidade e custo. Três blocos:
1. Competidores: custo da peça do placar (US$ que contam; com tentativas ao lado) × nota, por prova.
   Fontes de nota: T1 = juízes-modelo (verificação de achados; não há nota de Iúri); T2/T3 = Iúri, cada juiz-modelo
   (Opus, Sol antes da chave; Neon depois da chave, exploratório), média dos juízes-modelo e média geral
   (Iúri + 3 juízes). Toda nota de T2/T3 é bruta − a mesma penalidade objetiva do placar (sobreposição, contraste…),
   então a coluna "Iúri" reproduz o placar oficial.
   Eficiência = fronteira de Pareto: um braço está nela se nenhum outro é ao mesmo tempo mais barato E com nota
   maior ou igual. "Pontos por dólar" não é usado: premia quem gasta quase nada mesmo com nota baixa.
2. Estabilidade do custo entre réplicas (T3, onde há réplicas fora do placar).
3. Juízes: custo por chamada, tokens por chamada e concordância com Iúri (τ-b nas notas finais de T2/T3).
Descritivo: uma peça por braço em T2/T3 (D5), três repositórios em T1. Custo = preço de API pública (precos.toml).
"""
from __future__ import annotations

import io
import json
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "analise"))
sys.path.insert(0, str(REPO / "runner"))
import custo as C  # noqa: E402
import custo_total as CT  # noqa: E402  (alias do 6.3 e leitura dos juízes)
import desblindar as D  # noqa: E402
import medidas_e6 as M  # noqa: E402

J = Path("/srv/triatlo/julgamentos")
P = json.loads((J / "desblindagem/placar.json").read_text())
ESC = json.loads((REPO / "escopo-d5.json").read_text())["escopo"]
NOME = {"A": "Fable 5.2", "B": "Opus 5.5", "C": "Astra 6.2", "D": "Sol 6.2", "E": "Carbon 4", "F": "Neon 4"}
BR = list(NOME)
JUIZES = ("opus", "sol", "neon")


def br(x: float | None, d: int = 2) -> str:
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


# ------------------------------------------------------------------------------------------------ custo
def custos() -> dict:
    with redirect_stdout(io.StringIO()):
        T = CT.tarefas()
    por_id = {t["id"]: t for t in T}
    out = {}
    for b in BR:
        for p in ("t1", "t2", "t3"):
            ids = ESC[f"{b}-{p}"]
            out[(b, p)] = {"usd": sum(por_id[i]["usd"] for i in ids), "usd_total": sum(por_id[i]["usd_total"] for i in ids),
                           "por_item": {i: por_id[i]["usd"] for i in ids},
                           "min": sum(por_id[i]["min_criacao"] + (por_id[i]["min_revisao"] or 0) for i in ids)}
    return out, T


# ------------------------------------------------------------------------------------------------ notas
def notas() -> dict:
    """notas[prova][fonte][braço]."""
    N = {"t1": {"juízes (combinado)": dict(P["t1"]["Q1"])}}
    for j in JUIZES:
        N["t1"][j] = dict(P["t1"]["por_juiz"][j]["Q1"])
    for p in ("t2", "t3"):
        e6, pecas = P["e6"][p], P[p]["pecas"]
        cods = sorted(pecas)
        bruta = dict(e6["notas_brutas"])
        for j in JUIZES:
            if j in bruta:
                continue
            if not all((J / "placar" / p / j / c / ch / "resultado.json").exists() for c in cods for ch in M.CHAMADAS[p]):
                continue
            niv = M.ler_juiz(J / "placar", p, j, cods)
            bruta[j] = {c: M.bruta(niv[c]["n"], D.pesos(p)) for c in cods}
        assert all(abs(bruta["iuri"][c] - pecas[c]["bruta"]) < 1e-6 for c in cods), "bruta de Iúri ≠ placar"
        fin = {f: {pecas[c]["braco"]: v[c] - pecas[c]["penalidade"] for c in cods} for f, v in bruta.items()}
        llm = [j for j in JUIZES if j in fin]
        N.setdefault("_bruta", {})[p] = (bruta, e6["ordem_iuri"])
        N[p] = {"Iúri": fin["iuri"], **{j: fin[j] for j in llm},
                "média juízes-modelo": {b: sum(fin[j][b] for j in llm) / len(llm) for b in BR},
                "média geral": {b: sum(fin[f][b] for f in ["iuri", *llm]) / (1 + len(llm)) for b in BR}}
    return N


def pareto(custo: dict, nota: dict) -> set:
    """Braços não dominados: nenhum outro com custo ≤ e nota ≥ (com pelo menos uma estrita)."""
    fr = set()
    for b in custo:
        dom = any(o != b and custo[o] <= custo[b] and nota[o] >= nota[b] and (custo[o] < custo[b] or nota[o] > nota[b])
                  for o in custo)
        if not dom:
            fr.add(b)
    return fr


# ------------------------------------------------------------------------------------------------ juízes
def tokens_sessoes(cli: str, arquivos: list[Path]) -> dict:
    """Tokens por classe, máximo campo a campo por sessão (uso acumulado), somado entre sessões."""
    from adapters import ler
    ses = {}
    for f in arquivos:
        t = ler(cli, f.read_text(errors="replace"))
        if not t.get("sessao"):
            continue
        s = ses.setdefault(t["sessao"], {"ent": 0, "cache": 0, "saida": 0})
        mu = t.get("modelos_usados") or {}
        if cli == "claude" and mu:
            ent = sum(u.get("inputTokens", 0) + u.get("cacheCreationInputTokens", 0) for u in mu.values())
            cac = sum(u.get("cacheReadInputTokens", 0) for u in mu.values())
            sai = sum(u.get("outputTokens", 0) for u in mu.values())
        else:
            tk = t.get("tokens") or {}
            ent = (tk.get("entrada") or 0) + (tk.get("escrita_cache") or 0)
            cac = tk.get("entrada_cache") or 0
            sai = max(tk.get("saida") or 0, tk.get("raciocinio") or 0) if cli == "codex" else (tk.get("saida") or 0)
        s["ent"], s["cache"], s["saida"] = max(s["ent"], ent), max(s["cache"], cac), max(s["saida"], sai)
    return {k: sum(s[k] for s in ses.values()) for k in ("ent", "cache", "saida")}


def juizes() -> dict:
    pastas = defaultdict(list)
    for f in J.rglob("saida-*.jsonl"):
        pastas[f.parent.parent].append(f)
    agg = defaultdict(lambda: {"n": 0, "usd": 0.0, "ent": 0, "cache": 0, "saida": 0})
    for d, fs in pastas.items():
        rel = d.relative_to(J)
        j = CT.juiz_de(rel)
        if j is None:
            continue
        fase = CT.fase_de(rel)
        if not (fase.startswith("T1 verif") or fase.startswith("E6")):
            continue
        cli, modelo = CT.JUIZES[j]
        a = agg[(fase.split(" ")[0] if fase.startswith("E6") else "T1 verificação", j)]
        a["n"] += 1
        a["usd"] += CT.usd_sessoes(cli, modelo, sorted(fs))["usd_total"]
        for k, v in tokens_sessoes(cli, sorted(fs)).items():
            a[k] += v
    return agg


# ------------------------------------------------------------------------------------------------ AV1
def av1() -> list[dict]:
    """AV1 T2 (Astra 6.2 × 6.3): nota final de Iúri e do Opus × custo de cada peça."""
    ch = json.loads(Path("/srv/triatlo/cego-av1/chave-av1.json").read_text())
    iu = json.loads((J / "iuri-backup-av1/2026-12-14-1020/julgamento/t2.json").read_text())
    w = D.pesos("t2")
    C.RUNS = Path("/srv/triatlo/adendo-versoes/runs")
    out = []
    for c in sorted(iu["notas"]):
        if c not in ch:
            continue
        m = json.loads((C.RUNS / f"{ch[c]['id']}.meta.json").read_text())
        op = M.ler_juiz(J / "av1", "t2", "opus", [c])[c]["n"]
        out.append({"cod": c, "id": ch[c]["id"], "braco": ch[c]["braco"], "usd": C.linha(m)["usd"],
                    "iuri": M.bruta(iu["notas"][c]["n"], w), "opus": M.bruta(op, w)})
    return out


# ------------------------------------------------------------------------------------------------ saída
def main():
    CU, T = custos()
    N = notas()
    rot = {"t1": "T1 revisão de código (3 repositórios)", "t2": "T2 infográfico", "t3": "T3 aula"}
    print("# Custo × nota: eficiência dos modelos por tipo de tarefa (`analise/custo_eficiencia.py`)\n")
    print("US$ = preço de API pública da peça que conta no placar (com tentativas falhas entre parênteses quando "
          "diferem). Notas de T2/T3 = bruta − penalidade objetiva do placar; coluna Iúri = placar oficial. "
          "**Negrito** = fronteira de Pareto daquela fonte de nota (nenhum outro braço é mais barato e melhor ao "
          "mesmo tempo). Neon-juiz rodou depois da chave (exploratório). n = 1 peça por braço em T2/T3.\n")
    for p in ("t1", "t2", "t3"):
        fontes = list(N[p])
        print(f"## {rot[p]}\n")
        print("| braço | US$ | min | " + " | ".join(fontes) + " |\n|---|---|---|" + "---|" * len(fontes))
        frs = {f: pareto({b: CU[(b, p)]["usd"] for b in BR}, N[p][f]) for f in fontes}
        for b in sorted(BR, key=lambda b: CU[(b, p)]["usd"]):
            c = CU[(b, p)]
            us = br(c["usd"]) + (f" ({br(c['usd_total'])})" if abs(c["usd_total"] - c["usd"]) > 0.005 else "")
            cel = [(f"**{br(N[p][f][b], 1)}**" if b in frs[f] else br(N[p][f][b], 1)) for f in fontes]
            print(f"| {b} {NOME[b]} | {us} | {br(c['min'], 0)} | " + " | ".join(cel) + " |")
        print()
    print("## Custo por repositório na T1 (US$ que contam)\n")
    repos = ["repo-pequeno", "repo-medio", "repo-grande"]
    print("| braço | " + " | ".join(repos) + " |\n|---|---|---|---|")
    for b in BR:
        print(f"| {b} {NOME[b]} | " + " | ".join(br(CU[(b, 't1')]['por_item'][f't1-{b}-{r}']) for r in repos) + " |")
    print("\n## Estabilidade do custo entre réplicas (T3; execuções concluídas com gasto, placar e fora)\n")
    print("| braço | US$ por réplica |\n|---|---|")
    for b in BR:
        xs = [t["usd"] for t in T if t["id"].startswith(f"t3-{b}-r") and t["usd"] > 0]
        print(f"| {b} {NOME[b]} | " + ", ".join(br(x) for x in xs) + " |")
    print("\n## Juízes: custo, tokens e concordância com Iúri\n")
    print("Tokens por chamada em milhares: entrada nova (inclui escrita de cache), entrada lida do cache, saída "
          "(com raciocínio). τ-b = régua da E6: nota bruta do juiz × ordem de Iúri (sem a penalidade objetiva, que é "
          "comum aos dois e inflaria a concordância).\n")
    print("| fase | juiz | chamadas | US$/chamada | entrada nova | cache | saída | τ T2 | τ T3 |\n|---|---|---|---|---|---|---|---|---|")
    A = juizes()
    for (f, j), a in sorted(A.items()):
        n = a["n"]
        taus = []
        for p in ("t2", "t3"):
            bru, ordem = N["_bruta"][p]
            if f == "E6" and j in bru:  # régua da E6: ordem de Iúri × bruta do juiz (sem a penalidade comum)
                taus.append(br(M.tau_b([-ordem.index(c) for c in ordem], [bru[j][c] for c in ordem])))
            else:
                taus.append("—")
        print(f"| {f} | {j} | {n} | {br(a['usd'] / n, 3)} | {br(a['ent'] / n / 1e3, 1)} | {br(a['cache'] / n / 1e3, 1)} "
              f"| {br(a['saida'] / n / 1e3, 1)} | {taus[0]} | {taus[1]} |")
    print("\n## AV1 T2: Astra 6.2 (G) × 6.3 (H), custo e nota por peça\n")
    print("| peça | versão | US$ | Iúri | Opus |\n|---|---|---|---|---|")
    for x in sorted(av1(), key=lambda x: x["id"]):
        print(f"| {x['id']} | {'6.2' if x['braco'] == 'G' else '6.3'} | {br(x['usd'])} | {br(x['iuri'], 1)} | {br(x['opus'], 1)} |")


if __name__ == "__main__":
    main()
