"""Custo-API-equivalente do Triatlo inteiro: tarefas (competidores) e julgamento (juízes-modelo).

Uso: python3 analise/custo_total.py [--json]

Mesma régua de `custo.py` (`precos.toml`, US$ por milhão de tokens) e as mesmas regras de leitura do uso:
- Tarefas: `custo.linha` sobre cada `*.meta.json` (placar em /srv/triatlo/runs; adendo de versões em
  /srv/triatlo/adendo-versoes/runs). `usd` = turnos que contam; `usd_total` = com tentativas falhas e sessões refeitas.
  Escopo do placar = `escopo-d5.json`; o resto (réplicas além da D5, P, canceladas) sai como "fora do placar".
- Julgamento: toda sessão de juiz gravada em /srv/triatlo/julgamentos (`.../sN/saida-K.jsonl`; K = turno da mesma
  sessão, uso acumulado descontado por `custo.por_turno`). Juiz = primeiro nome de juiz no caminho; fase = pasta.
  Inclui sessões refeitas e as que não valeram (gasto real).
Valores em US$ de API pública. Na prática, quase tudo foi pago por assinatura (Claude Code, ChatGPT/Codex, agy);
exceção: a fase 1 do Neon pela chave de API Gemini (dinheiro de fato).
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "analise"))
sys.path.insert(0, str(REPO / "runner"))
import custo as C  # noqa: E402

# GPT-6.3 Astra (AV1): mesmo preço do 6.2 segundo a OpenAI (adendo/protocolo-versoes.md §3); alias, precos.toml intocado.
C.PRECOS.setdefault("gpt-6-3-astra", {**C.PRECOS["gpt-6-2-astra"], "id": "gpt-6.3-astra"})

JUL = Path("/srv/triatlo/julgamentos")
JUIZES = {"fable": ("claude", "claude-fable-5-2"), "astra": ("codex", "gpt-6.2-astra"),
          "carbon": ("agy", "gemini-4-carbon-high"), "opus": ("claude", "claude-opus-5-5"),
          "sol": ("codex", "gpt-6.2-sol"), "neon": ("agy", "gemini-4-neon-high")}  # = juizes/julgar.py JUIZES
BRACO = {"A": "Fable 5.2", "B": "Opus 5.5", "C": "Astra 6.2", "D": "Sol 6.2", "E": "Carbon 4", "F": "Neon 4",
         "P": "Opus@agy (P)", "G": "Astra 6.2 (AV1)", "H": "Astra 6.3 (AV1)"}


def _ler(cli, f):
    sys.path.insert(0, str(REPO / "runner"))
    from adapters import ler
    return ler(cli, f.read_text(errors="replace"))


C._ler = _ler


def fase_de(rel: Path) -> str:
    p = rel.parts
    if p[0] == "placar" and p[1] == "t1":
        return {"verif": "T1 verificação dos achados", "fusao": "T1 fusão de duplicatas",
                "palpite": "T1 palpite de família"}.get(p[3], f"T1 {p[3]}")
    if p[0] == "placar":
        return "E6 notas T2/T3 (+ contemplativa, cegamento)"
    return {"_neon-api-fase1": "T1 Neon pela chave de API (10 clusters, refeitos)",
            "calibracao": "Calibração dos juízes (E2, antes da E4)", "_sonda": "Sondas",
            "av1": "AV1: notas T2/T3 das versões", "av1-t3r": "AV1: T3r (checklist e pares)",
            "curto-longo": "(d) curto × longo",
            "extra": "Opus nas v1 e réplicas extras (15/12)"}.get(p[0], p[0])


def usd_sessoes(cli: str, modelo: str, arquivos: list[Path]) -> dict:
    """Mesma regra do gasto total das tarefas (`custo.gasto_total`): os três CLIs informam uso ACUMULADO da sessão
    (conferido 14/12 nos juízes da T1: o B2 traz o B1 somado), então cada sessão vale o máximo campo a campo dos
    seus turnos; sessões distintas somam."""
    orig = C.saidas_do_item
    C.saidas_do_item = lambda _id: arquivos
    try:
        return C.gasto_total({"id": "-", "cli": cli, "modelo": modelo})
    finally:
        C.saidas_do_item = orig


def juiz_de(rel: Path) -> str | None:
    for x in rel.parts:
        for tok in x.split("-"):
            if tok in JUIZES:
                return tok
    return None


def julgamento() -> list[dict]:
    pastas = defaultdict(list)
    for f in JUL.rglob("saida-*.jsonl"):
        pastas[f.parent.parent].append(f)  # .../<chamada>/sN/saida-*.jsonl → agrupa as sessões sN da chamada
    out = []
    for d, fs in pastas.items():
        rel = d.relative_to(JUL)
        juiz = juiz_de(rel)
        if juiz is None:
            continue
        cli, modelo = JUIZES[juiz]
        g = usd_sessoes(cli, modelo, sorted(fs))
        soma_ingenua = sum((C.custo_turno(cli, modelo, C.__dict__["_ler"](cli, f))["usd"] or 0.0) for f in fs)
        out.append({"juiz": juiz, "fase": fase_de(rel), "usd": g["usd_total"], "sessoes": g["sessoes"],
                    "sem_contagem": g["sem_contagem"], "usd_soma_ingenua": soma_ingenua, "chamada": str(rel)})
    return out


def tarefas() -> list[dict]:
    esc = {i for v in json.loads((REPO / "escopo-d5.json").read_text())["escopo"].values() for i in v}
    out = []
    for base, grupo in ((Path("/srv/triatlo/runs"), "triatlo"), (Path("/srv/triatlo/adendo-versoes/runs"), "av1")):
        C.RUNS = base  # custo.saidas_do_item procura as saídas em RUNS
        for f in sorted(base.glob("*.meta.json")):
            m = json.loads(f.read_text())
            if m.get("pausa"):
                continue
            ln = C.linha(m)
            ln["grupo"] = "AV1 (versões do Astra)" if grupo == "av1" else (
                "placar (escopo D5)" if m["id"] in esc else "fora do placar (réplicas, P, canceladas)")
            out.append(ln)
        # Execução que só falhou nunca ganha `<id>.meta.json`, só `<id>.rN.meta-falha.json`: o glob acima não a vê,
        # e o gasto dela sumia do total (US$ 9,14 em 18/12, US$ 9,09 do Opus; achado do revisor Astra 6.3).
        finais = {json.loads(f.read_text())["id"] for f in base.glob("*.meta.json")}
        for f in sorted(base.glob("*.meta-falha.json")):
            m = json.loads(f.read_text())
            if re.sub(r"\.r\d+\.meta-falha\.json$", "", f.name) in finais:
                continue  # as tentativas falhas desta execução já entram no usd_total da meta final
            ln = C.linha(m)
            ln["grupo"] = "fora do placar (réplicas, P, canceladas)"
            out.append(ln)
    return out


def main():
    J, T = julgamento(), tarefas()
    if "--json" in sys.argv:
        print(json.dumps({"julgamento": J, "tarefas": T}, ensure_ascii=False))
        return
    print("# Custo-API-equivalente do Triatlo (US$; `analise/custo_total.py`)\n")
    print("## Tarefas (competidores)\n")
    print("| braço | grupo | execuções | US$ que contam | US$ com tentativas |\n|---|---|---|---|---|")
    agg = defaultdict(lambda: [0, 0.0, 0.0])
    for t in T:
        a = agg[(t["braco"], t["grupo"])]
        a[0] += 1; a[1] += t["usd"]; a[2] += t["usd_total"]
    tot_t = defaultdict(float)
    for (b, g), (n, u, ut) in sorted(agg.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        print(f"| {b} {BRACO.get(b, '')} | {g} | {n} | {u:.2f} | {ut:.2f} |")
        tot_t[g] += ut
    for g, v in tot_t.items():
        print(f"\n- Total {g} (com tentativas): **US$ {v:.2f}**")
    tarefas_total = sum(tot_t.values())
    print(f"- **Total tarefas: US$ {tarefas_total:.2f}**")

    print("\n## Julgamento (juízes-modelo)\n")
    print("| fase | juiz | chamadas | sessões | US$ | (soma ingênua dos turnos) |\n|---|---|---|---|---|---|")
    agg = defaultdict(lambda: [0, 0, 0.0, 0.0])
    for x in J:
        a = agg[(x["fase"], x["juiz"])]
        a[0] += 1; a[1] += x["sessoes"]; a[2] += x["usd"]; a[3] += x["usd_soma_ingenua"]
    for (f, j), (n, ns, u, ui) in sorted(agg.items()):
        print(f"| {f} | {j} | {n} | {ns} | {u:.2f} | {ui:.2f} |")
    por_juiz = defaultdict(float)
    for x in J:
        por_juiz[x["juiz"]] += x["usd"]
    print("\n| juiz | US$ |\n|---|---|")
    for j, u in sorted(por_juiz.items(), key=lambda kv: -kv[1]):
        print(f"| {j} | {u:.2f} |")
    jt = sum(por_juiz.values())
    print(f"\n- **Total julgamento: US$ {jt:.2f}**")
    print(f"\n## Total geral (tarefas + julgamento): **US$ {tarefas_total + jt:.2f}**")


if __name__ == "__main__":
    main()
