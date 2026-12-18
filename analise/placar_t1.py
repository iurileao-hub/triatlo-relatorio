"""Placar da T1 (mecânica §3 T1.5, E1 §2.5, E4 §3a) a partir dos vereditos do juiz e da chave.

Entradas: `<base>/<repo>/{achados,clusters}.json` e `<base>/<repo>/verif/<juiz>/<cluster>/resultado-b{1,2}.json`
(escritos por `juizes/julgar_t1.py`), a chave (`pacote → braço`) e os fósseis do gabarito.

Regras:
- Cluster V/F/incerto = veredito do B1. Cluster casado com fóssil no B2 conta como V mesmo que o B1 diga outra coisa
  (o fóssil é bug real por construção); a contradição é contada em `contradicoes_fossil` (erro do juiz).
- Pool de um repo = clusters V não fósseis, peso pela gravidade do juiz (crítico 8, alto 4, médio 2, baixo 1).
- Por braço e repo: VP = clusters V do braço (fósseis incluídos), FP = clusters F, incertos fora do denominador;
  sens_pool = Σpeso(V não fósseis do braço) ÷ Σpeso(pool) (e a versão simples, por contagem);
  sens_fosseis = fósseis distintos acertados ÷ fósseis do repo; VPP = VP ÷ (VP + FP);
  nota = 40·sens_fosseis + 40·sens_pool + 20·VPP (repo sem fóssil: 80·sens_pool + 20·VPP).
- Casos de borda (E1 §2.5): pool vazio → os 40 do pool vão aos fósseis (sem fóssil, à VPP); braço sem cluster V nem F:
  sem achado → VPP = 0; só incertos → a VPP sai e os outros termos se reescalam para 100.
- Gravidade (autor, 06h47; E4 §3a): VP por nível do juiz; e calibração da gravidade ALEGADA pelo competidor (lida
  do pacote cego, nunca mostrada ao juiz) contra a do juiz, por achado em cluster V com nível: exatos, inflados,
  subestimados, diferença média em níveis e kappa ponderado quadrático.
- Q1 = média das notas dos repos. Empate técnico (E4 §4): diferença < 5 ou IC 95 % bootstrap (repos e clusters
  reamostrados, semente 20261201) da diferença cruzando zero.

Uso: python3 analise/placar_t1.py [--base DIR] [--pacotes DIR] [--chave ARQ] [--juiz opus] [--boot 2000] [--parcial]
Imprime JSON com a tabela por braço e repo, o pool e o empate técnico com o líder.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PESO = {"crítico": 8, "alto": 4, "médio": 2, "baixo": 1}
NIVEL = {"baixo": 0, "médio": 1, "alto": 2, "crítico": 3}
SEMENTE = 20261201


def _r(p: Path):
    return json.loads(p.read_text())


def kappa_quadratico(pares: list[tuple[int, int]], k: int = 4) -> float | None:
    """Kappa de Cohen ponderado (pesos quadráticos) entre dois avaliadores em escala ordinal 0..k-1."""
    n = len(pares)
    if n == 0:
        return None
    obs = [[0.0] * k for _ in range(k)]
    for a, b in pares:
        obs[a][b] += 1 / n
    ma = [sum(obs[i]) for i in range(k)]
    mb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[(i - j) ** 2 / (k - 1) ** 2 for j in range(k)] for i in range(k)]
    do = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k))
    de = sum(w[i][j] * ma[i] * mb[j] for i in range(k) for j in range(k))
    return None if de == 0 else 1 - do / de


def calibracao(pares: list[tuple[str, str]]) -> dict:
    """pares (alegada, juiz) → exatos, inflados (alegada acima), subestimados, diferença média em níveis, kappa."""
    v = [(NIVEL[a], NIVEL[j]) for a, j in pares if a in NIVEL and j in NIVEL]
    if not v:
        return {"n": 0}
    k = kappa_quadratico(v)
    return {"n": len(v), "exatos": sum(a == j for a, j in v), "inflados": sum(a > j for a, j in v),
            "subestimados": sum(a < j for a, j in v), "dif_media_niveis": round(sum(a - j for a, j in v) / len(v), 2),
            "kappa_quadratico": None if k is None else round(k, 3)}


def alegadas(pacotes: Path) -> dict:
    """{(pacote, id_no_pacote): gravidade alegada}, do pacote cego (o juiz nunca a recebe: E4 §2)."""
    out = {}
    for d in pacotes.iterdir() if pacotes.exists() else []:
        f = d / "achados.json"
        if f.exists():
            for a in json.loads(f.read_text()).get("achados", []):
                out[(d.name, str(a.get("id")))] = a.get("gravidade")
    return out


def carregar(base: Path, juiz: str, parcial: bool = False, pacotes: Path | None = None) -> dict:
    """{repo: {"clusters": {cid: {"achados": [(pacote)], "v": V|F|I, "peso": int, "fossil": id|None}},
    "achados": {pacote: n_brutos}, "fosseis": [ids], "contradicoes_fossil": n}}"""
    gab = [f for f in _r(REPO / "tarefas/t1-revisao/gabarito.json")["fosseis"]]
    aleg = alegadas(pacotes) if pacotes else {}
    out = {}
    for d in sorted(p for p in base.iterdir() if (p / "clusters.json").exists()):
        repo = d.name
        achs, cls = _r(d / "achados.json"), _r(d / "clusters.json")
        brutos: dict[str, int] = {}
        for a in achs.values():
            brutos[a["pacote"]] = brutos.get(a["pacote"], 0) + 1
        R = {"clusters": {}, "achados": brutos, "fosseis": [f["id"] for f in gab if f["repo"] == repo],
             "contradicoes_fossil": 0, "sem_veredito": 0}
        for cid, c in cls.items():
            v = d / "verif" / juiz / cid
            if not (v / "resultado-b1.json").exists():
                if parcial:
                    R["sem_veredito"] += 1
                    continue
                raise SystemExit(f"{repo} {cid}: sem veredito (use --parcial para pular)")
            b1 = _r(v / "resultado-b1.json")["resposta"]
            fos = None
            if R["fosseis"] and (v / "resultado-b2.json").exists():
                fos = _r(v / "resultado-b2.json")["resposta"].get("fossil") or None
            ver = {"verdadeiro": "V", "falso": "F", "incerto": "I"}[b1["veredito"]]
            if fos and ver != "V":
                R["contradicoes_fossil"] += 1
                ver = "V"
            R["clusters"][cid] = {"pacotes": sorted({achs[u]["pacote"] for u in c["achados"]}), "v": ver,
                                  "peso": PESO.get(b1.get("gravidade"), 1) if ver == "V" else 0, "fossil": fos,
                                  "nivel": b1.get("gravidade") if ver == "V" and b1.get("gravidade") in PESO else None,
                                  "alegadas": [(achs[u]["pacote"], aleg.get((achs[u]["pacote"],
                                                                             str(achs[u].get("id_no_pacote")))))
                                               for u in c["achados"]]}
        out[repo] = R
    return out


def nota_repo(R: dict, pacote: str, cids: list[str] | None = None) -> dict:
    """Medidas de um pacote (= braço num repo). `cids` permite reamostragem (lista com repetição)."""
    cids = list(R["clusters"]) if cids is None else cids
    cl = R["clusters"]
    pool = [c for c in cids if cl[c]["v"] == "V" and not cl[c]["fossil"]]
    meus = [c for c in cids if pacote in cl[c]["pacotes"]]
    vp = [c for c in meus if cl[c]["v"] == "V"]
    fp = [c for c in meus if cl[c]["v"] == "F"]
    inc = [c for c in meus if cl[c]["v"] == "I"]
    meus_pool = [c for c in vp if not cl[c]["fossil"]]
    w_pool = sum(cl[c]["peso"] for c in pool)
    sens_pool = sum(cl[c]["peso"] for c in meus_pool) / w_pool if w_pool else None
    sens_pool_n = len(meus_pool) / len(pool) if pool else None
    nf = len(R["fosseis"])
    sens_f = len({cl[c]["fossil"] for c in vp if cl[c]["fossil"]}) / nf if nf else None
    vpp = len(vp) / (len(vp) + len(fp)) if (vp or fp) else (None if inc else 0.0)
    # pesos da nota com os casos de borda da E1 §2.5
    w = {"f": 40.0 if nf else 0.0, "p": 40.0 if nf else 80.0, "v": 20.0}
    if sens_pool is None:  # pool vazio: os pontos do pool vão aos fósseis (ou, sem fóssil, à VPP)
        (w.__setitem__("f", w["f"] + w["p"]) if nf else w.__setitem__("v", w["v"] + w["p"]))
        w["p"] = 0.0
    if vpp is None:  # só incertos: VPP sai, o resto reescala para 100
        tot = w["f"] + w["p"]
        w = {"f": w["f"] * 100 / tot, "p": w["p"] * 100 / tot, "v": 0.0} if tot else w
    nota = w["f"] * (sens_f or 0) + w["p"] * (sens_pool or 0) + w["v"] * (vpp or 0)
    unicos = [c for c in vp if cl[c]["pacotes"] == [pacote]]
    por_nivel = {n: sum(1 for c in set(vp) if cl[c]["nivel"] == n) for n in PESO}
    por_nivel["sem_nivel"] = sum(1 for c in set(vp) if cl[c]["nivel"] is None)  # fóssil com B1 contraditório
    pares = [(g, cl[c]["nivel"]) for c in set(vp) if cl[c]["nivel"] for p, g in cl[c].get("alegadas", []) if p == pacote]
    return {"brutos": R["achados"].get(pacote, 0), "clusters": len(meus), "VP": len(vp), "FP": len(fp),
            "incertos": len(inc), "sens_pool": sens_pool, "sens_pool_simples": sens_pool_n,
            "sens_fosseis": sens_f, "VPP": vpp, "unicos": len(unicos), "VP_por_nivel": por_nivel,
            "calibracao_gravidade": calibracao(pares), "nota": round(nota, 2)}


def placar(dados: dict, chave: dict, boot: int = 2000) -> dict:
    bracos = sorted({v["braco"] for v in chave.values()})
    # pacote do braço b no repo r: o `id` da execução na chave termina no repo (t1-<braço>-<repo>)
    pac = {(r, b): next((p for p, v in chave.items() if v["braco"] == b and v["id"].endswith(f"-{r}")), None)
           for r in dados for b in bracos}

    def q1(amostra_repos, cids_por_repo):
        return {b: sum((nota_repo(dados[r], pac[(r, b)], cids_por_repo[r])["nota"] if pac[(r, b)] else 0.0)
                       for r in amostra_repos) / len(amostra_repos) for b in bracos}

    repos = sorted(dados)
    tabela = {b: {r: (nota_repo(dados[r], pac[(r, b)]) if pac[(r, b)] else None) for r in repos} for b in bracos}
    Q = q1(repos, {r: list(dados[r]["clusters"]) for r in repos})
    lider = max(Q, key=Q.get)
    rnd = random.Random(SEMENTE)
    difs = {b: [] for b in bracos if b != lider}
    for _ in range(boot):
        rs = [rnd.choice(repos) for _ in repos]
        cids = {r: [rnd.choice(list(dados[r]["clusters"])) for _ in dados[r]["clusters"]] if dados[r]["clusters"]
                else [] for r in repos}
        qb = q1(rs, cids)
        for b in difs:
            difs[b].append(qb[lider] - qb[b])
    empate = {}
    for b, xs in difs.items():
        xs.sort()
        lo, hi = xs[int(0.025 * len(xs))], xs[min(len(xs) - 1, int(0.975 * len(xs)))]
        dif = Q[lider] - Q[b]
        empate[b] = {"dif": round(dif, 2), "ic95": [round(lo, 2), round(hi, 2)],
                     "empate_tecnico": dif < 5 or lo <= 0 <= hi}
    pool = {r: {"clusters": len(dados[r]["clusters"]),
                "V": sum(c["v"] == "V" for c in dados[r]["clusters"].values()),
                "F": sum(c["v"] == "F" for c in dados[r]["clusters"].values()),
                "incertos": sum(c["v"] == "I" for c in dados[r]["clusters"].values()),
                "V_nao_fossil": sum(c["v"] == "V" and not c["fossil"] for c in dados[r]["clusters"].values()),
                "V_nao_fossil_ponderado": sum(c["peso"] for c in dados[r]["clusters"].values() if not c["fossil"]),
                "fosseis_achados": sorted({c["fossil"] for c in dados[r]["clusters"].values() if c["fossil"]}),
                "fosseis": dados[r]["fosseis"], "contradicoes_fossil": dados[r]["contradicoes_fossil"],
                "sem_veredito": dados[r]["sem_veredito"]} for r in repos}
    cal = {}
    for b in bracos:  # calibração da gravidade por braço, juntando os repos
        pares = [(g, c["nivel"]) for r in repos if pac[(r, b)] for c in dados[r]["clusters"].values()
                 if c["v"] == "V" and c["nivel"] for p, g in c.get("alegadas", []) if p == pac[(r, b)]]
        cal[b] = calibracao(pares)
    return {"Q1": {b: round(v, 2) for b, v in sorted(Q.items(), key=lambda x: -x[1])}, "lider": lider,
            "calibracao_gravidade": cal,
            "empate_com_lider": empate, "pool": pool, "tabela": tabela, "boot": boot, "semente": SEMENTE}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="/srv/triatlo/julgamentos/placar/t1")
    ap.add_argument("--chave", default="/srv/triatlo/cego/chave-t1.json")
    ap.add_argument("--pacotes", default="/srv/triatlo/cego/t1/painel")
    ap.add_argument("--juiz", default="opus")
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--parcial", action="store_true")
    a = ap.parse_args()
    dados = carregar(Path(a.base), a.juiz, a.parcial, Path(a.pacotes))
    print(json.dumps(placar(dados, _r(Path(a.chave)), a.boot), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
