"""Cruzamentos exploratórios pós-chave (autorizados pelo autor em 15/12, depois da chave).

Uso: python3 analise/exploratorio.py > relatorio/exploratorio.md

TUDO AQUI É EXPLORATÓRIO: recortes escolhidos DEPOIS de ver os dados (diário 15/12 06h25 lista as sondagens que os
motivaram). Sem chamada de modelo; só leitura local. Seções:
1. Complementaridade na T1: nota de um par de revisores (união dos achados) × custo do par. Mesma fórmula do placar
   (`placar_t1.nota_repo`), sobre o veredito combinado dos três juízes (`placar_e5.com_votos`); o par é tratado
   como um pacote só (achado de qualquer um dos dois conta; VPP sobre a união).
2. Esforço × nota: tokens de raciocínio, de saída e minutos × nota, por prova (τ-b entre os 6 braços).
3. Atrito operacional: tentativas que falharam, por causa (cota/limite de gasto × outras), por braço.
4. O que cada avaliador premia (T2/T3): nível médio por critério de Iúri × cada juiz; traços da aula (T3) × nota.
5. Traços de estilo e referências nas réplicas da T3 (inclusive as não julgadas): o traço é do modelo ou da peça?
6. Autorrevisão v1 → v2 (T2 e T3): quanto cada modelo muda o próprio trabalho e quanto custa o turno de revisão.
"""
from __future__ import annotations

import difflib
import io
import itertools
import json
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "analise"))
sys.path.insert(0, str(REPO / "runner"))
import custo_eficiencia as CE  # noqa: E402
import custo_total as CT  # noqa: E402
import desblindar as D  # noqa: E402
import medidas_e6 as M  # noqa: E402
import placar_e5 as E5  # noqa: E402
import placar_t1 as P1  # noqa: E402

RUNS = Path("/srv/triatlo/runs")
J = Path("/srv/triatlo/julgamentos")
CEGO = Path("/srv/triatlo/cego")
P = json.loads((J / "desblindagem/placar.json").read_text())
ESC = json.loads((REPO / "escopo-d5.json").read_text())["escopo"]
BK = J / "iuri-backup/2026-12-14-1801/julgamento"
NOME = CE.NOME
BR = CE.BR
br = CE.br
FAM = {"A": "Anthropic", "B": "Anthropic", "C": "OpenAI", "D": "OpenAI", "E": "Google", "F": "Google"}


def tau(x, y):
    return M.tau_b(list(x), list(y))


# ------------------------------------------------------------------------------------------------ 1. T1 pares
def t1_pares(custo: dict) -> None:
    base = E5.BASE
    chave = json.loads(Path("/srv/triatlo/cego/chave-t1.json").read_text())
    js = ["opus", "sol", "neon"]
    molde = P1.carregar(base, "opus", pacotes=Path("/srv/triatlo/cego/t1/painel"))
    vot = {j: E5.votos(base, j) for j in js}
    dados = E5.com_votos(molde, vot, lambda *_: js)
    pac = {(r, b): next(p for p, v in chave.items() if v["braco"] == b and v["id"] == f"t1-{b}-{r}" and v.get("papel") == "placar")
           for r in dados for b in BR}

    def nota(grupo: tuple) -> dict:
        notas, vp_uni, por_repo = [], 0, {}
        for r, R in dados.items():
            meus = {pac[(r, b)] for b in grupo}
            R2 = {**R, "achados": {**R["achados"], "G": sum(R["achados"].get(p, 0) for p in meus)},
                  "clusters": {c: {**x, "pacotes": sorted(set(x["pacotes"]) | ({"G"} if meus & set(x["pacotes"]) else set()))}
                               for c, x in R["clusters"].items()}}
            m = P1.nota_repo(R2, "G")
            # nota sem o arredondamento a 2 casas de `nota_repo` (evita arredondar duas vezes ao publicar com 1 casa)
            f = m["sens_fosseis"]
            x = (80 * m["sens_pool"] if f is None else 40 * f + 40 * m["sens_pool"]) + 20 * m["VPP"]
            assert abs(x - m["nota"]) < 0.006, (grupo, r, x, m["nota"])
            notas.append(x)
            por_repo[r] = x
            vp_uni += m["VP"]
        return {"q1": sum(notas) / len(notas), "vp": vp_uni, "repo": por_repo}

    sol = {b: nota((b,)) for b in BR}
    assert all(abs(sol[b]["q1"] - P["t1"]["Q1"][b]) < 0.02 for b in BR), (sol, P["t1"]["Q1"])  # reproduz o placar
    print("## 1. Complementaridade na T1: pares de revisores\n")
    print("Par = os dois relatórios somados (bug achado por qualquer um conta; falso positivo de qualquer um também). "
          "Nota pela fórmula do placar sobre o veredito combinado dos três juízes; individual reproduz o placar. "
          "US$ = soma do custo que conta dos dois na T1. VP = clusters verdadeiros cobertos (soma dos 3 repos).\n")
    print("| revisor(es) | US$ | nota | VP |\n|---|---|---|---|")
    linhas = [((b,), sol[b]) for b in BR] + [(g, nota(g)) for g in itertools.combinations(BR, 2)]
    for g, m in sorted(linhas, key=lambda kv: -kv[1]["q1"]):
        u = sum(custo[(b, "t1")]["usd"] for b in g)
        print(f"| {' + '.join(NOME[b] for b in g)} | {br(u)} | {br(m['q1'], 1)} | {m['vp']} |")
    print("\n**Todas as 63 combinações: fronteira de Pareto** (nenhuma outra combinação é mais barata e com nota maior "
          "ou igual) e a melhor por tamanho de equipe.\n")
    todos = [(g, nota(g)) for k in range(1, 7) for g in itertools.combinations(BR, k)]
    cu = {g: sum(custo[(b, "t1")]["usd"] for b in g) for g, _ in todos}
    fr = [(g, m) for g, m in todos if not any(cu[h] <= cu[g] and n["q1"] >= m["q1"] and (cu[h] < cu[g] or n["q1"] > m["q1"])
                                              for h, n in todos if h != g)]
    print("| combinação | US$ | nota | VP |\n|---|---|---|---|")
    for g, m in sorted(fr, key=lambda x: cu[x[0]]):
        print(f"| {' + '.join(NOME[b] for b in g)} | {br(cu[g])} | {br(m['q1'], 1)} | {m['vp']} |")
    print("\n| tamanho | melhor combinação | US$ | nota |\n|---|---|---|---|")
    for k in range(1, 7):
        g, m = max(((g, m) for g, m in todos if len(g) == k), key=lambda x: x[1]["q1"])
        print(f"| {k} | {' + '.join(NOME[b] for b in g)} | {br(cu[g])} | {br(m['q1'], 1)} |")
    print("\n**Todas as 63 combinações, por nota** (notas por repositório: repo-pequeno, repo-medio, repo-grande)\n")
    print("| equipe | US$ | nota | VP | repo-pequeno | repo-medio | repo-grande |\n|---|---|---|---|---|---|---|")
    for g, m in sorted(todos, key=lambda x: (-x[1]["q1"], cu[x[0]])):
        print(f"| {' + '.join(NOME[b] for b in g)} | {br(cu[g])} | {br(m['q1'], 1)} | {m['vp']} | "
              + " | ".join(br(m["repo"][r], 1) for r in ("repo-pequeno", "repo-medio", "repo-grande")) + " |")
    print("\n**Por repositório (16/12; variação da melhor dupla por repositório):** as 3 melhores duplas e a "
          "posição da dupla de maior média geral. Uma execução por modelo em cada repo.\n")
    duplas = [(g, m) for g, m in todos if len(g) == 2]
    geral = max(duplas, key=lambda x: x[1]["q1"])[0]
    print("| repositório | 1ª dupla | 2ª dupla | 3ª dupla | posição de " + " + ".join(NOME[b] for b in geral) + " |\n|---|---|---|---|---|")
    for r in dados:
        o = sorted(duplas, key=lambda x: -x[1]["repo"][r])
        tres = " | ".join(f"{' + '.join(NOME[b] for b in g)} ({br(m['repo'][r], 1)})" for g, m in o[:3])
        print(f"| {r} | {tres} | {[g for g, _ in o].index(geral) + 1}ª de {len(o)} |")
    tudo = nota(tuple(BR))
    print(f"\nTodos os seis juntos: nota {br(tudo['q1'], 1)}, VP {tudo['vp']}, US$ "
          f"{br(sum(custo[(b, 't1')]['usd'] for b in BR))}.\n")


# ------------------------------------------------------------------------------------------------ 2. esforço
def esforco(custo: dict, T: list, N: dict) -> None:
    por_id = {t["id"]: t for t in T}
    print("## 2. Esforço × nota\n")
    print("Por braço, peça(s) do placar: tokens de raciocínio (mil), de saída total (mil) e minutos (criação + "
          "revisão). τ-b de cada medida de esforço com a nota (T1 juízes; T2/T3 Iúri e média dos juízes-modelo).\n")
    for p in ("t1", "t2", "t3"):
        ef = {b: {"rac": sum(por_id[i]["tok_raciocinio"] for i in ESC[f"{b}-{p}"]) / 1e3,
                  "sai": sum(por_id[i]["tok_saida"] for i in ESC[f"{b}-{p}"]) / 1e3,
                  "min": custo[(b, p)]["min"], "usd": custo[(b, p)]["usd"]} for b in BR}
        fontes = ["juízes (combinado)"] if p == "t1" else ["Iúri", "média juízes-modelo"]
        print(f"**{p.upper()}**\n\n| braço | raciocínio | saída | min | " + " | ".join(fontes) + " |\n|---|---|---|---|"
              + "---|" * len(fontes))
        for b in BR:
            print(f"| {NOME[b]} | {br(ef[b]['rac'], 0)} | {br(ef[b]['sai'], 0)} | {br(ef[b]['min'], 0)} | "
                  + " | ".join(br(N[p][f][b], 1) for f in fontes) + " |")
        print("\n| τ-b com a nota | " + " | ".join(fontes) + " |\n|---|" + "---|" * len(fontes))
        for k, rot in (("rac", "raciocínio"), ("sai", "saída"), ("min", "minutos"), ("usd", "US$")):
            print(f"| {rot} | " + " | ".join(br(tau([ef[b][k] for b in BR], [N[p][f][b] for b in BR])) for f in fontes) + " |")
        print()


# ------------------------------------------------------------------------------------------------ 3. atrito
COTA = re.compile(r"limit|quota|exhaust|429|usage|rate|RESOURCE_EXHAUSTED|capacity|cota", re.I)


def atrito() -> None:
    print("## 3. Atrito operacional (todas as execuções do Triatlo, placar e fora)\n")
    print("Tentativa falha = turno registrado como tentativa (no meta) ou execução arquivada como falha. 'Cota' = a "
          "mensagem registrada fala de limite, cota ou taxa (Claude: limite de gasto mensal; Codex: usage limit). O agy "
          "grava só 'ERROR' no meta e reaproveita o nome do stderr, então a causa dele fica 'não registrada'; nos stderr "
          "que sobreviveram (t1-E-repo-grande) 24 de 25 são RESOURCE_EXHAUSTED 429, isto é, cota. **Leitura: o atrito "
          "mede a assinatura e o calendário, não o modelo**; a cota do Claude é compartilhada com outros usos da mesma assinatura.\n")
    cont = {b: {"exec": 0, "cota": 0, "outra": 0, "falha_final": 0, "cont": 0} for b in [*BR, "P"]}
    for f in RUNS.glob("*.meta*.json"):
        m = json.loads(f.read_text())
        b = m.get("braco")
        if b not in cont or m.get("pausa"):
            continue
        falha_arq = ".meta-falha" in f.name
        if not falha_arq:
            cont[b]["exec"] += 1
            cont[b]["falha_final"] += m.get("status", "").startswith("falha")
            cont[b]["cont"] += m.get("continuacoes") or 0
        tents = list(m.get("tentativas", [])) + ([t for t in m.get("turnos", []) if t.get("erro")] if falha_arq else [])
        run = RUNS / m["id"]
        for t in tents:
            e = t.get("erro") or ""
            se = run / f"stderr-{t.get('rotulo')}.txt"  # agy só diz "ERROR" no meta; a causa está no stderr
            if not COTA.search(e) and se.exists():
                e += se.read_text(errors="replace")[-2000:]
            cont[b]["cota" if COTA.search(e) else "outra"] += 1
    print("| braço | CLI | execuções | tentativas falhas com mensagem de cota | sem causa registrada | execuções que terminaram em falha | continuações (D6) |")
    print("|---|---|---|---|---|---|---|")
    cli = {"A": "claude", "B": "claude", "C": "codex", "D": "codex", "E": "agy", "F": "agy", "P": "agy"}
    for b, c in cont.items():
        print(f"| {b} {NOME.get(b, 'Opus@agy')} | {cli[b]} | {c['exec']} | {c['cota']} | {c['outra']} | {c['falha_final']} | {c['cont']} |")
    print()


# ------------------------------------------------------------------------------------------------ 4. gosto
# Linha da lista que não é referência: subtítulo em negrito ou nota em itálico, sozinhos na linha (achado do Astra 6.3,
# 18/12: o Opus tem dois subtítulos e o Fable uma nota, que inflavam a contagem e baixavam a fração imprecisa).
NAO_REF = re.compile(r"^\s*(?:\*\*[^*]+\*\*|\*[^*].*\*)\s*$")


def tracos_t3(run_id: str) -> dict:
    d = RUNS / run_id
    t = (d / "v2" / "texto-base.md").read_text()
    corpo = re.split(r"\n#+\s*Refer[êe]ncias", t, flags=re.I)[0]
    palavras = len(re.findall(r"\w+", corpo))
    sents = [s for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", corpo)) if len(s.split()) > 2]
    refs_sec = t[len(corpo):]
    n_refs = len([ln for ln in refs_sec.splitlines()[1:] if ln.strip() and not ln.lstrip().startswith("#")
                  and not NAO_REF.match(ln)])
    return {"palavras": palavras, "trav": 1000 * corpo.count("—") / palavras, "meia": 1000 * corpo.count(" – ") / palavras,
            "frase": palavras / max(1, len(sents)), "refs_lista": n_refs,
            "antitese": 1000 * len(re.findall(r"\bnão\b[^.;:]{0,60}?,\s*mas\b|\bnão é\b[^.]{0,40}\bé\b", corpo, re.I)) / palavras}


def gosto(N: dict) -> None:
    print("## 4. O que cada avaliador premia\n")
    print("Nível médio (0–4) por critério nas 6 peças. Δ = juiz − Iúri. Rubricas: `tarefas/*/rubrica.md`.\n")
    for p in ("t2", "t3"):
        cods = sorted(P[p]["pecas"])
        iu = json.loads((BK / f"{p}.json").read_text())
        niv = {"Iúri": {c: iu["notas"][c]["n"] for c in cods}}
        for j in ("opus", "sol", "neon"):
            niv[j] = {c: v["n"] for c, v in M.ler_juiz(J / "placar", p, j, cods).items()}
        crit = sorted(D.pesos(p))
        print(f"**{p.upper()}**\n\n| critério (peso) | Iúri | Opus Δ | Sol Δ | Neon Δ | τ Iúri×Opus | τ Iúri×Neon |\n|---|---|---|---|---|---|---|")
        w = D.pesos(p)
        for k in crit:
            m = {f: sum(niv[f][c][k] for c in cods) / len(cods) for f in niv}
            t_o = tau([niv["Iúri"][c][k] for c in cods], [niv["opus"][c][k] for c in cods])
            t_n = tau([niv["Iúri"][c][k] for c in cods], [niv["neon"][c][k] for c in cods])
            print(f"| {k} ({w[k]}) | {br(m['Iúri'])} | {m['opus'] - m['Iúri']:+.2f} | {m['sol'] - m['Iúri']:+.2f} | "
                  f"{m['neon'] - m['Iúri']:+.2f} | {br(t_o)} | {br(t_n)} |".replace(".", ","))
        print()
    print("**T3: traços da aula × nota de cada avaliador** (τ-b entre as 6 aulas; imprecisas = classificação do verificador, aceita pelo autor; C7)\n")
    iu = json.loads((BK / "t3.json").read_text())
    pec = P["t3"]["pecas"]
    tr = {}
    for c, x in pec.items():
        b = x["braco"]
        tr[b] = tracos_t3(ESC[f"{b}-t3"][0])
        inv = json.loads((CEGO / "t3/referencias" / c / "inventario.json").read_text())["referencias"]
        biblio = {r["id"] for r in inv if not NAO_REF.match(r.get("texto", ""))}
        refs = {k: v for k, v in iu["refs_final"].get(c, {}).items() if k in biblio}
        tr[b]["refs_conf"] = len(refs)
        tr[b]["imprec"] = sum(v in ("imprecisa", "nao_sustenta", "inventada") for v in refs.values()) / max(1, len(refs))
    nomes = {"palavras": "palavras", "trav": "travessões/mil", "frase": "palavras por frase", "antitese": "antíteses/mil",
             "refs_conf": "referências conferidas", "imprec": "fração imprecisa"}
    print("| aula | " + " | ".join(nomes.values()) + " | Iúri | Opus | Sol | Neon |\n|---|" + "---|" * (len(nomes) + 4))
    for b in BR:
        print(f"| {NOME[b]} | " + " | ".join(br(tr[b][k], 0 if k in ('palavras', 'refs_conf') else 2) for k in nomes)
              + " | " + " | ".join(br(N["t3"][f][b], 1) for f in ("Iúri", "opus", "sol", "neon")) + " |")
    print("\n| τ-b traço × nota | Iúri | Opus | Sol | Neon |\n|---|---|---|---|---|")
    for k, rot in nomes.items():
        print(f"| {rot} | " + " | ".join(br(tau([tr[b][k] for b in BR], [N['t3'][f][b] for b in BR]))
                                        for f in ("Iúri", "opus", "sol", "neon")) + " |")
    print()


# ------------------------------------------------------------------------------------------------ 5. réplicas
def replicas() -> None:
    print("## 5. Traços nas réplicas da T3 (placar e fora; réplicas extras nunca julgadas)\n")
    print("Se o traço for do modelo, deve se repetir nas réplicas. Inclui o AV1 (Astra 6.2 e 6.3). "
          "'Meia-risca' = ' – ' (travessão digitado como meia-risca).\n")
    print("| execução | no placar | palavras | travessões/mil | meia-risca/mil | palavras por frase | antíteses/mil | referências listadas |")
    print("|---|---|---|---|---|---|---|---|")
    ids = sorted(f.name[:-10] for f in RUNS.glob("t3-*.meta.json"))
    av = Path("/srv/triatlo/adendo-versoes/runs")
    for i in ids + sorted(f.name[:-10] for f in av.glob("av1-t3-*.meta.json")):
        d = (av if i.startswith("av1") else RUNS) / i
        if not (d / "v2" / "texto-base.md").exists():
            continue
        global RUNS_ORIG
        x = tracos_t3_dir(d)
        no = "sim" if any(i in v for v in ESC.values()) else ""
        print(f"| {i} | {no} | {x['palavras']} | {br(x['trav'], 1)} | {br(x['meia'], 1)} | {br(x['frase'], 1)} | "
              f"{br(x['antitese'], 1)} | {x['refs_lista']} |")
    print()


def tracos_t3_dir(d: Path) -> dict:
    global RUNS
    salvo, RUNS = RUNS, d.parent
    try:
        return tracos_t3(d.name)
    finally:
        RUNS = salvo


# ------------------------------------------------------------------------------------------------ 6. revisão
def palavras_de(d: Path, p: str) -> list[str]:
    if p == "t3":
        return (d / "texto-base.md").read_text().split()
    h = (d / "poster.html").read_text(errors="replace") if (d / "poster.html").exists() else ""
    if not h:
        svgs = list(d.glob("*.svg"))
        h = svgs[0].read_text(errors="replace") if svgs else ""
    return re.findall(r"\S+", h)


def revisao(T: list) -> None:
    print("## 6. Autorrevisão v1 → v2 (peças do placar)\n")
    print("Semelhança = razão do `difflib.SequenceMatcher` sobre as palavras (T3: texto-base) ou os tokens do "
          "código da peça (T2: `poster.html`/svg). 1,00 = nada mudou. US$ revisão = custo do turno de revisão.\n")
    por_id = {t["id"]: t for t in T}
    print("| braço | T2 semelhança | T2 tamanho v1→v2 | T2 US$ revisão | T3 semelhança | T3 palavras v1→v2 | T3 US$ revisão |")
    print("|---|---|---|---|---|---|---|")
    for b in BR:
        cel = []
        for p in ("t2", "t3"):
            i = ESC[f"{b}-{p}"][0]
            a, z = palavras_de(RUNS / i / "v1", p), palavras_de(RUNS / i / "v2", p)
            sm = difflib.SequenceMatcher(None, a, z, autojunk=False).ratio() if a and z else None
            ut = por_id[i]["usd_por_turno"]
            rev = sum(ut[1:]) if len(ut) > 1 else None
            rev = None if "acumulado_incoerente" in por_id[i]["obs"] else rev  # uso acumulado incoerente: valor desconhecido
            cel += [br(sm, 3), f"{len(a)}→{len(z)}", br(rev)]
        print(f"| {NOME[b]} | " + " | ".join(cel) + " |")
    print()


# ------------------------------------------------------------------------------------------------ 8. seletor
def seletor(custo: dict, N: dict) -> None:
    """T2/T3: gerar com k modelos e um juiz escolher 1 peça. Desfecho = nota final de Iúri da peça escolhida (a do
    juiz sobre a própria escolha seria circular). Compara com o oráculo (Iúri escolhe) e com o melhor modelo fixo."""
    print("## 8. Gerar com vários e um juiz escolher (T2/T3)\n")
    print("Para cada combinação de k modelos, cada seletor escolhe a peça de maior nota *dele*; o desfecho é a nota "
          "de Iúri dessa peça. Oráculo = Iúri escolhe (teto). Média sobre todas as combinações de tamanho k; "
          "'acerto' = escolheu a mesma peça que Iúri. US$ = geração média das combinações (sem o juiz: ~0,35 por peça "
          "no Opus, ~0,12 no Sol, ~0,54 no Neon).\n")
    sel = {"Opus": "opus", "Neon": "neon", "Sol": "sol", "média dos juízes": "média juízes-modelo", "Iúri (oráculo)": "Iúri"}
    for p in ("t2", "t3"):
        iu = N[p]["Iúri"]
        print(f"**{p.upper()}**\n\n| k | US$ médio | " + " | ".join(sel) + " | sorteio |\n|---|---|" + "---|" * (len(sel) + 1))
        for k in range(2, 7):
            gs = list(itertools.combinations(BR, k))
            u = sum(sum(custo[(b, p)]["usd"] for b in g) for g in gs) / len(gs)
            cel = []
            for nome, f in sel.items():
                esc = [max(g, key=lambda b: (N[p][f][b], -custo[(b, p)]["usd"])) for g in gs]
                ora = [max(g, key=lambda b: iu[b]) for g in gs]
                m = sum(iu[b] for b in esc) / len(gs)
                ac = sum(a == o for a, o in zip(esc, ora)) / len(gs)
                cel.append(f"{br(m, 1)} ({ac:.0%})")
            rnd = sum(sum(iu[b] for b in g) / k for g in gs) / len(gs)
            print(f"| {k} | {br(u)} | " + " | ".join(cel) + f" | {br(rnd, 1)} |")
        fixo = max(BR, key=lambda b: iu[b])
        print(f"\nMelhor modelo fixo para Iúri na {p.upper()}: {NOME[fixo]} ({br(iu[fixo], 1)}, US$ {br(custo[(fixo, p)]['usd'])}).\n")
        print("Escolha de cada seletor entre os seis: " + "; ".join(
            f"{nome} → {NOME[max(BR, key=lambda b: (N[p][f][b], -custo[(b, p)]['usd']))]}" for nome, f in sel.items()) + "\n")


# ------------------------------------------------------------------------------------------------ 9. crítico
def critico() -> None:
    """O juiz como crítico: aponta o ponto fraco que Iúri vê? Ponto fraco = critério com o maior déficit ponderado
    (peso × (4 − nível)), isto é, a alavanca de melhoria que mais pontos renderia na régua de quem julga."""
    print("## 9. O juiz como crítico: aponta a alavanca de melhoria que Iúri vê?\n")
    print("Alavanca = critério com maior déficit ponderado, peso × (4 − nível): onde melhorar rende mais pontos. "
          "Acerto = a alavanca do juiz está entre as de Iúri (empates contam). Acaso = fração esperada sorteando um "
          "critério com déficit > 0. Também: quantos níveis o juiz e Iúri concordam sobre o critério que Iúri mais pune.\n")
    print("**Linha de base honesta:** o 'crítico trivial' que sempre aponta o critério de maior peso (T2: C1 ou C2; T3: "
          "C1) — o peso da rubrica sozinho já cria a alavanca. Um crítico só agrega se superar o trivial.\n")
    print("| prova | juiz | acerto da alavanca | acaso | crítico trivial | alavanca de Iúri, nível dado pelo juiz − Iúri |\n|---|---|---|---|---|---|")
    for p in ("t2", "t3"):
        cods = sorted(P[p]["pecas"])
        w = D.pesos(p)
        iu = json.loads((BK / f"{p}.json").read_text())
        niv = {"iuri": {c: iu["notas"][c]["n"] for c in cods}}
        for j in ("opus", "sol", "neon"):
            niv[j] = {c: v["n"] for c, v in M.ler_juiz(J / "placar", p, j, cods).items()}

        def alav(n):
            d = {k: w[k] * (4 - n[k]) for k in w}
            m = max(d.values())
            return {k for k, v in d.items() if v == m and m > 0}, sum(1 for v in d.values() if v > 0)
        for j in ("opus", "sol", "neon"):
            ac = acaso = 0.0
            difs = []
            for c in cods:
                ai, _ = alav(niv["iuri"][c])
                aj, npos = alav(niv[j][c])
                ac += bool(ai & aj)
                acaso += len(ai) / max(1, npos)
                difs += [niv[j][c][k] - niv["iuri"][c][k] for k in ai]
            mw = max(w.values())
            triv = sum(bool(alav(niv["iuri"][c])[0] & {k for k in w if w[k] == mw}) for c in cods)
            print(f"| {p.upper()} | {j} | {ac:.0f}/6 | {acaso:.1f}/6 | {triv}/6 | {sum(difs) / len(difs):+.2f} |".replace(".", ","))
    print()


# ------------------------------------------------------------------------------------------------ 10. perfil
def perfil_critico() -> None:
    """Que tipo de crítica cada família faz (T2/T3). Medidas mecânicas do texto + codificação temática CEGA do
    pior_aspecto (`analise/dados/perfil-critico-codigos.json`, commitado antes de abrir o mapa X→juiz)."""
    import collections
    print("## 10. Perfil de crítico por família (T2/T3)\n")
    print("Opus, Sol e Neon: as 12 peças do placar (E6). Fable e Astra: as 6 peças-piloto da calibração (E2). "
          "Família só vale se o padrão se repetir nos dois modelos da casa, em peças diferentes.\n")
    fs = [(f, "placar") for f in (J / "placar").glob("t[23]/*/*/nota/resultado.json")] + \
         [(f, "calib") for f in (J / "calibracao").glob("t[23]/*/*/nota/resultado.json")]
    agg = collections.defaultdict(list)
    for f, _ in fs:
        r = json.loads(f.read_text())["resposta"]
        just = " ".join(v.get("justificativa", "") for v in r["criterios"].values())
        w = len(just.split())
        agg[f.parts[-4]].append((w, 100 * len(re.findall(r'["“«\'‘][^"”»\'’]{6,}["”»\'’]', just)) / w,
                                 len(r.get("pior_aspecto", "").split())))
    cod = json.loads((REPO / "analise/dados/perfil-critico-codigos.json").read_text())
    mapa = json.loads((REPO / "analise/dados/perfil-critico-mapa.json").read_text())
    T, E, n = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    for x, (temas, esc) in cod["codigos"].items():
        j = mapa[x][0]
        n[j] += 1
        E[j][esc] += 1
        for t in temas:
            T[j][t] += 1
    temas = list(cod["temas"])
    print("| crítico | família | n | palavras por crítica | citações/100 palavras | pior aspecto pontual (micro) | " +
          " | ".join(temas) + " |\n|---|---|---|---|---|---|" + "---|" * len(temas))
    fam = {"fable": "Anthropic", "opus": "Anthropic", "astra": "OpenAI", "sol": "OpenAI", "neon": "Google"}
    for j in ("fable", "opus", "astra", "sol", "neon"):
        a = agg[j]
        print(f"| {j} | {fam[j]} | {n[j]} | {sum(x[0] for x in a) / len(a):.0f} | {br(sum(x[1] for x in a) / len(a), 1)} | "
              f"{E[j]['micro']}/{n[j]} | " + " | ".join(str(T[j][t]) for t in temas) + " |")
    print("\nTemas: " + "; ".join(f"{k} = {v}" for k, v in cod["temas"].items()) + ".\n")


# ------------------------------------------------------------------------------------------------ 7. Opus extra
def extra() -> None:
    """Juiz-Opus nas v1 e nas réplicas extras (`adendo/julgar_extra.py`; trava `extra-opus.sha256`). Bruta do Opus,
    sem penalidade (os portões da T2 só correram nas peças do placar): compara bruta com bruta."""
    base = J / "extra"
    trava = REPO / "analise/travas/extra-opus.sha256"
    if not trava.exists():
        print("## 7. Juiz-Opus nas v1 e réplicas extras\n\n(ainda sem trava: fila em execução)\n")
        return
    print("## 7. Juiz-Opus nas v1 e réplicas extras (exploratório; trava `extra-opus.sha256`)\n")
    print("Nota bruta do Opus (sem penalidade), mesma rubrica e prompt da E6. v2 do placar = nota da E6.\n")
    nota_e6 = {p: P["e6"][p]["notas_brutas"]["opus"] for p in ("t2", "t3")}
    for p in ("t2", "t3"):
        ch = json.loads(Path(f"/srv/triatlo/cego/chave-{p}.json").read_text())
        w = D.pesos(p)
        op = {}
        for c, v in ch.items():
            if c.startswith("_"):
                continue
            f = base / p / "opus" / c / "nota" / "resultado.json"
            if c in nota_e6[p]:
                op[c] = nota_e6[p][c]
            elif f.exists():
                r = json.loads(f.read_text())["resposta"]
                op[c] = M.bruta({k.split("_", 1)[0]: x["nivel"] for k, x in r["criterios"].items()}, w)
        linhas = {}
        for c, v in ch.items():
            if c.startswith("_") or c not in op:
                continue
            linhas.setdefault(v["braco"], []).append((v["id"], v["versao"], v.get("papel"), op[c]))
        print(f"**{p.upper()}**\n\n| braço | v1 → v2 (peça do placar) | réplicas v2 (placar primeiro) | amplitude entre réplicas |\n|---|---|---|---|")
        for b in BR:
            xs = sorted(linhas.get(b, []))
            pl = [x for x in xs if x[2] == "placar"]
            v1 = next((x[3] for x in pl if x[1] == "v1"), None)
            v2 = next((x[3] for x in pl if x[1] == "v2"), None)
            reps = [v2] + [x[3] for x in xs if x[2] == "extra" and x[1] == "v2"]
            reps = [r for r in reps if r is not None]
            amp = max(reps) - min(reps) if len(reps) > 1 else None
            dv = f"{(v2 - v1):+.1f}".replace(".", ",") if v1 is not None and v2 is not None else ""
            print(f"| {NOME[b]} | {br(v1, 1)} → {br(v2, 1)} ({dv}) | " if dv else f"| {NOME[b]} | — | ", end="")
            print(", ".join(br(r, 1) for r in reps) + f" | {br(amp, 1)} |")
        print()


def favorecimento_separado(N: dict) -> None:
    """Efeito da própria empresa por juiz, estimado junto: nota = juiz + peça + favorecimento (só na casa do juiz)."""
    import numpy as np
    js, casa = ("opus", "sol", "neon"), dict(zip("ABCDEF", (0, 0, 1, 1, 2, 2)))

    def ajusta(Y: list, bs: str):
        X, y = [], []
        for j in range(3):
            for k, b in enumerate(bs):
                r = np.zeros(6 + len(bs))
                r[j] = r[3 + k] = 1
                r[3 + len(bs) + j] = casa[b] == j
                X.append(r); y.append(Y[j][b])
        return np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0][-3:]

    print("## 11. Favorecimento da própria empresa no pôster e na aula, com os três juízes estimados juntos (16/12)\n")
    print("A medida da E6 (juiz − média dos outros dois, própria empresa × demais) contamina: um juiz que favorece infla "
          "os outros. Aqui, mínimos quadrados com efeito de juiz, de peça e de favorecimento. Faixa = tirando uma peça "
          "por vez. Duas peças por empresa: descritivo.\n")
    print("| prova | juiz | medida da E6 | estimado junto | faixa sem uma peça |\n|---|---|---|---|---|")
    for p in ("t2", "t3"):
        bruta, _ = N["_bruta"][p]
        pec = P[p]["pecas"]
        Y = [{pec[c]["braco"]: v for c, v in bruta[j].items()} for j in js]
        tot = ajusta(Y, "ABCDEF")
        sem = [ajusta(Y, "ABCDEF".replace(b, "")) for b in "ABCDEF"]
        for j, nome in enumerate(js):
            o = [k for k in range(3) if k != j]
            d = {b: Y[j][b] - sum(Y[k][b] for k in o) / 2 for b in "ABCDEF"}
            e6 = sum(d[b] for b in d if casa[b] == j) / 2 - sum(d[b] for b in d if casa[b] != j) / 4
            print(f"| {p.upper()} | {nome} | {br(e6, 1)} | {br(round(tot[j], 1) + 0.0, 1)} | {br(min(s[j] for s in sem), 1)} a "
                  f"{br(max(s[j] for s in sem), 1)} |")
    # código: veredito V/F nos achados de uma empresa só; efeito do achado removido por centragem
    chave = json.loads(Path("/srv/triatlo/cego/chave-t1.json").read_text())
    vot = {j: E5.votos(E5.BASE, j) for j in js}
    molde = P1.carregar(E5.BASE, "opus", pacotes=Path("/srv/triatlo/cego/t1/painel"))
    uni = [(r, c, next(iter(f))) for r, R in molde.items() for c, x in R["clusters"].items()
           if len(f := {casa[chave[k]["braco"]] for k in x["pacotes"]}) == 1]
    V = np.array([[float(vot[j][r][c][0] == "V") for j in js] for r, c, _ in uni])
    fam = np.array([f for *_, f in uni])

    def ajusta_t1(ix):
        Z = np.zeros((len(ix), 3, 6))
        for k in range(3):
            Z[:, k, k] = 1
            Z[:, k, 3 + k] = fam[ix] == k
        Z -= Z.mean(1, keepdims=True)
        y = V[ix] - V[ix].mean(1, keepdims=True)
        return np.linalg.lstsq(Z.reshape(-1, 6), y.reshape(-1), rcond=None)[0][3:]

    n, rng = len(uni), np.random.default_rng(7)
    pt = ajusta_t1(np.arange(n))
    bs = np.array([ajusta_t1(rng.integers(0, n, n)) for _ in range(1000)])
    print(f"\n**T1, veredito** ({n} achados de uma empresa só; IC 95 % por bootstrap de achados)\n")
    print("| juiz | medida da E5 | estimado junto (IC 95 %) |\n|---|---|---|")
    for k, j in enumerate(js):
        lo, hi = np.percentile(bs[:, k], [2.5, 97.5])
        print(f"| {j} | {br(P['t1']['favorecimento'][j]['V']['delta'], 3)} | {br(pt[k], 3)} ({br(lo, 3)} a {br(hi, 3)}) |")
    print()


def distancia_empresas(N: dict) -> None:
    """Diferença absoluta média entre peças da mesma empresa × de empresas diferentes, com e sem as penalidades."""
    casa = dict(zip("ABCDEF", (0, 0, 1, 1, 2, 2)))

    def conta(v: dict) -> tuple:
        m = sum(v.values()) / 6
        ent = sum(2 * ((v[a] + v[b]) / 2 - m) ** 2 for a, b in ("AB", "CD", "EF"))
        d = {True: [], False: []}
        for a, b in itertools.combinations("ABCDEF", 2):
            d[casa[a] == casa[b]].append(abs(v[a] - v[b]))
        return sum(d[True]) / 3, sum(d[False]) / 12, ent / sum((x - m) ** 2 for x in v.values())

    print("## 12. Empresa × modelo: diferença média entre notas (16/12)\n")
    print("Corrige a sondagem (2) de 15/12, feita com as penalidades automáticas: elas são parecidas dentro de cada empresa e "
          "criam semelhança que o avaliador não viu. Parcela = variação entre empresas ÷ total (acaso ≈ 0,40).\n")
    print("| prova | avaliador | mesma empresa | empresas diferentes | parcela | parcela com penalidades |\n|---|---|---|---|---|---|")
    a, b, c = conta(P["t1"]["Q1"])
    print(f"| T1 | juízes | {br(a, 1)} | {br(b, 1)} | {br(c, 2)} | — |")
    for p in ("t2", "t3"):
        bruta, _ = N["_bruta"][p]
        pec = P[p]["pecas"]
        pen = {v["braco"]: v["penalidade"] for v in pec.values()}
        V = {j: {pec[c]["braco"]: x for c, x in bruta[j].items()} for j in ("iuri", "opus", "sol", "neon")}
        V["média dos juízes"] = {k: sum(V[j][k] for j in ("opus", "sol", "neon")) / 3 for k in pen}
        for j, v in V.items():
            a, b, c = conta(v)
            print(f"| {p.upper()} | {j} | {br(a, 1)} | {br(b, 1)} | {br(c, 2)} | "
                  f"{br(conta({k: v[k] - pen[k] for k in pen})[2], 2)} |")
    print()


def main():
    with redirect_stdout(io.StringIO()):
        custo, T = CE.custos()
    N = CE.notas()
    print("# Cruzamentos exploratórios pós-chave (`analise/exploratorio.py`)\n")
    print("**Exploratório:** recortes escolhidos depois de ver os dados (diário 15/12). n = 6 peças por prova em T2/T3 "
          "(1 por braço) e 18 relatórios na T1. Servem para gerar hipótese e frase marcada, não para afirmar.\n")
    t1_pares(custo)
    esforco(custo, T, N)
    atrito()
    gosto(N)
    replicas()
    revisao(T)
    seletor(custo, N)
    critico()
    perfil_critico()
    extra()
    favorecimento_separado(N)
    distancia_empresas(N)


if __name__ == "__main__":
    main()
