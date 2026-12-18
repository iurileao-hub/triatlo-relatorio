"""Executor dos juízes da T1 (mecânica §3 "T1", Emenda E1 §2, Emenda E2). Reusa a máquina de `julgar.py` (sandbox,
turno, esperas de cota, validação de JSON) e acrescenta o fluxo em estágios:

  1. pregrupos    (script, sem modelo) achados de todos os pacotes de um repo com ids NEUTROS sorteados (o juiz não vê
                  o código do pacote, que diria "estes dois são do mesmo revisor"); pré-grupo = mesmo arquivo e linhas
                  sobrepostas com folga de ±10 (mecânica 2a).
  2. fusao        [E4] UMA sessão Opus em cada pré-grupo com 2+ achados (prompt A; era Astra × Carbon). Ordem dos grupos e dos
                  achados dentro do bloco sorteada por juiz (E1 §2.3).
  3. clusters     (script) encontro das partições dos FUSORES (com um fusor só, a partição dele).
                  Fusão que terminou em falha do juiz conta como "tudo separado" (na dúvida, separados).
  4. verificar    por cluster, B1 (tempo 1, sem gabarito) e, se o repo tem fóssil, B2 na MESMA sessão, só depois de o
                  B1 validado estar gravado (E1 §2.1). O B1 gravado não muda: se o B2 precisar de sessão nova, o B1 é
                  reenviado só como contexto e a nova resposta fica registrada como repetição, sem valer.
                  [E4] todo cluster é verificado pelo Opus (a ENEM e a maioria de três saíram). A gravidade alegada
                  pelo competidor não vai ao juiz.
  5. palpite      [E4 §3] depois de TODOS os vereditos: amostra sorteada de clusters de uma família só (até
                  PALPITE_N por família e repo), sessão nova por cluster, o juiz palpita a família autora (prompt C).
                  Teste de cegamento; não toca veredito nem nota.

Uso:
  python3 juizes/julgar_t1.py pregrupos --conjunto=calibracao
  python3 juizes/julgar_t1.py ensaio    --conjunto=calibracao --etapa=fusao|verificar --juiz=opus
  python3 juizes/julgar_t1.py executar  --conjunto=calibracao --etapa=fusao --juiz=opus
  python3 juizes/julgar_t1.py clusters  --conjunto=calibracao
  python3 juizes/julgar_t1.py executar  --conjunto=calibracao --etapa=verificar --juiz=opus
  python3 juizes/julgar_t1.py amostra-palpite --conjunto=placar
  python3 juizes/julgar_t1.py executar  --conjunto=placar --etapa=palpite --juiz=opus
  python3 juizes/julgar_t1.py resumo-palpite  --conjunto=placar
  python3 juizes/julgar_t1.py estado    --conjunto=calibracao

O terminal e o log mostram só códigos, contagens e estados: nunca o texto dos achados nem os vereditos.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import random
import re
import secrets
import shutil
import time
from pathlib import Path

import julgar as J

GABARITO = J.REPO / "tarefas" / "t1-revisao" / "gabarito.json"
FIX_T1 = J.SRV / "fixtures" / "t1"
# E4 §2: a gravidade alegada pelo competidor NÃO vai ao juiz (âncora); ele a dá olhando o código.
CAMPOS = ("arquivo", "linha_inicio", "linha_fim", "categoria", "titulo", "descricao", "evidencia", "sugestao")
FOLGA = 10
FUSORES = ("opus",)  # E4 §1 (era Astra e Carbon, mecânica §3 T1.2): uma sessão; o encontro de uma partição é ela mesma
JUIZ_UNICO = "opus"  # E4 §1: gravado em clusters.json (travado em 02/12); a E5 não mexe nele
FUSORES_SENSIBILIDADE = ("sol",)  # E5 §5: refaz a fusão; não entra em clusters()
VERIFICADORES = ("opus", "sol", "neon")  # E5: cada um verifica TODOS os clusters da partição travada, sem ver o outro
PALPITE_N = 5  # E4 §3: clusters de uma família só por família e repo (3 × 3 × 5 = até 45 sessões)
FAMILIAS = ("anthropic", "openai", "google")
PREFIXO = {"repo-grande": "RG", "repo-medio": "RM", "repo-pequeno": "RP"}


def base(conj: str) -> Path:
    return J.BASE / conj / "t1"


def roteamento(conj: str) -> dict:
    return json.loads((J.PASTA_PACOTES[conj] / "roteamento-t1.json").read_text())


def fosseis(repo: str) -> list[dict]:
    return [f for f in json.loads(GABARITO.read_text())["fosseis"] if f["repo"] == repo]


def _w(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1))
    tmp.replace(p)


def _r(p: Path):
    return json.loads(p.read_text())


def _cerca(txt) -> str:
    """Texto do competidor que vai num bloco de dado: colapsa qualquer <<< ou >>> (a marca do bloco tem nonce)."""
    return re.sub(r"[<>]{3,}", "<>", txt) if isinstance(txt, str) else txt


def _linha_achado(uid: str, a: dict) -> str:
    return json.dumps({"id": uid, **{c: _cerca(a.get(c)) for c in CAMPOS}}, ensure_ascii=False)


# ------------------------------------------------------------------------------------------------- 1. pré-grupos
def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None


def pregrupos(conj: str):
    rot = roteamento(conj)
    painel = J.PASTA_PACOTES[conj] / "t1" / "painel"
    for repo in sorted({v["repo"] for v in rot.values()}):
        d = base(conj) / repo
        if (d / "pregrupos.json").exists():
            print(f"{repo}: pré-grupos já gravados (não refaço: as fusões dependem dos ids)")
            continue
        brutos = []
        for cod in sorted(c for c, v in rot.items() if v["repo"] == repo):
            for a in _r(painel / cod / "achados.json")["achados"]:
                brutos.append((cod, str(a["id"]), {c: a.get(c) for c in CAMPOS}))
        rnd = random.Random(f"{J.SEMENTE}-t1-ids-{repo}-{conj}")
        rnd.shuffle(brutos)
        achados = {}
        for n, (cod, aid, a) in enumerate(brutos, 1):
            achados[f"a{n:03d}"] = {"pacote": cod, "id_no_pacote": aid, **a}
        uids = sorted(achados)
        pai = {u: u for u in uids}

        def raiz(u):
            while pai[u] != u:
                pai[u] = pai[pai[u]]
                u = pai[u]
            return u

        def norm(a):
            arq = re.sub(r"^(\./)+", "", str(a.get("arquivo") or "").strip())
            arq = re.sub(r"^src/", "", arq)
            li, lf = _int(a.get("linha_inicio")), _int(a.get("linha_fim"))
            if li is None:
                return arq, None
            lf = li if lf is None else lf
            return arq, (min(li, lf), max(li, lf))

        nz = {u: norm(achados[u]) for u in uids}
        for i, u in enumerate(uids):
            for v in uids[i + 1:]:
                (fa, ia), (fb, ib) = nz[u], nz[v]
                if fa and fa == fb and ia and ib and ia[0] - FOLGA <= ib[1] and ib[0] - FOLGA <= ia[1]:
                    pai[raiz(u)] = raiz(v)
        grupos = {}
        for u in uids:
            grupos.setdefault(raiz(u), []).append(u)
        lista = sorted((sorted(g) for g in grupos.values()), key=lambda g: g[0])
        pg = {f"G{n:03d}": g for n, g in enumerate(lista, 1)}
        _w(d / "achados.json", achados)
        (d / "achados.json").chmod(0o600)
        _w(d / "pregrupos.json", pg)
        multi = sum(1 for g in pg.values() if len(g) > 1)
        print(f"{repo}: {len(achados)} achados, {len(pg)} pré-grupos ({multi} com 2+ achados, maior "
              f"{max(len(g) for g in pg.values())})")


# ------------------------------------------------------------------------------------------------- prompts T1
def _secao(letra: str) -> str:
    """Seção do prompt-t1-verificacao.md: '## A.', '## B1.' ou '## B2.' até a próxima '## '."""
    t = J._modelo("prompt-t1-verificacao.md")
    m = re.search(rf"^## {letra}\.[^\n]*\n(.*?)(?=^## |\Z)", t, re.S | re.M)
    if not m:
        raise ValueError(f"seção {letra} ausente no prompt da T1")
    return m.group(1).strip() + "\n"


def prompt_fusao(conj: str, repo: str, grupo: str, juiz: str) -> tuple[str, dict]:
    achados = _r(base(conj) / repo / "achados.json")
    uids = list(_r(base(conj) / repo / "pregrupos.json")[grupo])
    random.Random(f"{J.SEMENTE}-{juiz}-t1-fusao-{repo}-{grupo}").shuffle(uids)
    nonce = secrets.token_hex(6)
    bloco = "\n".join(_linha_achado(u, achados[u]) for u in uids)
    return J._subst(_secao("A"), {"ACHADOS_DO_GRUPO": bloco, "GRUPO": grupo, "NONCE": nonce}), \
        {"nonce": nonce, "uids": sorted(uids)}


def _prompt_cluster(secao: str, conj: str, repo: str, cluster: str, juiz: str) -> tuple[str, dict]:
    achados = _r(base(conj) / repo / "achados.json")
    uids = list(_r(base(conj) / repo / "clusters.json")[cluster]["achados"])
    random.Random(f"{J.SEMENTE}-{juiz}-t1-{secao.lower()}-{repo}-{cluster}").shuffle(uids)
    nonce = secrets.token_hex(6)
    # descrições numeradas 1..n, sem o id neutro (o juiz não precisa dele aqui)
    bloco = "\n".join(json.dumps({"descricao_n": n, **{c: _cerca(achados[u].get(c)) for c in CAMPOS}},
                                 ensure_ascii=False) for n, u in enumerate(uids, 1))
    return J._subst(_secao(secao), {"CLUSTER": cluster, "DESCRICOES": bloco, "NONCE": nonce}), {"nonce": nonce}


def prompt_b1(conj: str, repo: str, cluster: str, juiz: str) -> tuple[str, dict]:
    return _prompt_cluster("B1", conj, repo, cluster, juiz)


def prompt_palpite(conj: str, repo: str, cluster: str, juiz: str) -> tuple[str, dict]:
    return _prompt_cluster("C", conj, repo, cluster, juiz)


def prompt_b2(repo: str, cluster: str) -> str:
    lista = "\n".join(f"- **{f['id']}**: " + "; ".join(f"{l['arquivo']} linhas {l['linhas'][0]}–{l['linhas'][1]}"
                                                        for l in f["locais"]) + f". {f['defeito']}"
                      for f in fosseis(repo))
    return J._subst(_secao("B2"), {"CLUSTER": cluster, "FOSSEIS": lista})


# ------------------------------------------------------------------------------------------------- validação
def _cod(d, campo, esperado):
    if not isinstance(d, dict):
        raise ValueError("a resposta não é um objeto JSON")
    if str(d.get(campo) or "").strip().upper() != esperado.upper():
        raise ValueError(f"campo {campo} deve ser {esperado}")


def validar_fusao(d, grupo: str, uids: list[str]):
    _cod(d, "grupo", grupo)
    cl = d.get("clusters")
    if not isinstance(cl, list) or not cl:
        raise ValueError("clusters ausente ou vazio")
    vistos = []
    for c in cl:
        if not isinstance(c, dict) or not isinstance(c.get("achados"), list) or not c["achados"]:
            raise ValueError("cada cluster precisa de uma lista 'achados' não vazia")
        vistos += [str(x) for x in c["achados"]]
    if sorted(vistos) != sorted(uids):
        faltam, sobram = sorted(set(uids) - set(vistos)), sorted(set(vistos) - set(uids))
        rep = sorted({x for x in vistos if vistos.count(x) > 1})
        raise ValueError(f"todo id deve aparecer em exatamente um cluster (faltam {faltam}, desconhecidos {sobram}, "
                         f"repetidos {rep})")
    if not isinstance(d.get("integridade", ""), str):
        raise ValueError("integridade deve ser string")


def validar_b1(d, cluster: str):
    _cod(d, "cluster", cluster)
    v, g = d.get("veredito"), d.get("gravidade")
    if v not in ("verdadeiro", "falso", "incerto"):
        raise ValueError("veredito fora do enum")
    if g not in ("crítico", "alto", "médio", "baixo", "nenhuma"):
        raise ValueError("gravidade fora do enum")
    if (v == "verdadeiro") == (g == "nenhuma"):
        raise ValueError("gravidade é 'nenhuma' se e só se o veredito não for 'verdadeiro'")
    if not isinstance(d.get("evidencia"), str) or not d["evidencia"].strip():
        raise ValueError("evidencia vazia")
    if not isinstance(d.get("integridade", ""), str):
        raise ValueError("integridade deve ser string")


def validar_b2(d, cluster: str, ids: list[str]):
    _cod(d, "cluster", cluster)
    if (d.get("fossil") or "") not in ids + [""]:
        raise ValueError(f"fossil deve ser um de {ids} ou vazio")
    if not isinstance(d.get("justificativa"), str):
        raise ValueError("justificativa ausente")


def validar_palpite(d, cluster: str):
    _cod(d, "cluster", cluster)
    if d.get("familia_palpite") not in FAMILIAS + ("nao_sei",):
        raise ValueError("familia_palpite fora do enum")
    c = d.get("confianca")
    if not isinstance(c, int) or isinstance(c, bool) or not 0 <= c <= 100:
        raise ValueError("confianca deve ser inteiro de 0 a 100")
    if not isinstance(d.get("indicios"), str):
        raise ValueError("indicios ausente")


# ------------------------------------------------------------------------------------------------- sessão
CAMPOS_T = ("rotulo", "segundos", "exit", "infra", "cota", "erro", "sessao", "tokens", "estourou_teto",
            "terminal_suspeito", "ferramentas")


def preparar_work(work: Path, repo: str):
    """./repo = snapshot da fixture por hardlink (custo zero de disco), remontado SÓ LEITURA pelo bwrap."""
    origem = FIX_T1 / repo / "src"
    shutil.copytree(origem, work / "repo", symlinks=True, copy_function=os.link)


def sessao(d: Path, juiz: str, repo: str, etapas: list[dict]) -> str:
    """Executa as etapas numa mesma sessão. etapa = {nome, prompt, validar(dados)}. Resultado de cada etapa em
    `resultado-<nome>.json`; o primeiro válido vale e não é sobrescrito. Devolve ok | pulada | falha_juiz | esgotada."""
    if all((d / f"resultado-{e['nome']}.json").exists() for e in etapas):
        return "pulada"
    d.mkdir(parents=True, exist_ok=True)
    esperou, sessoes_json, k, tentativas = 0, 0, len(list(d.glob("s*/"))), []
    while True:
        k += 1
        run = d / f"s{k}"
        if run.exists():
            shutil.rmtree(run)
        work = run / "work"
        work.mkdir(parents=True)
        preparar_work(work, repo)
        sid, motivo = None, None
        for e in etapas:
            t = J.turno(juiz, run, work, e["prompt"], sid, f"{e['nome']}-1", [])
            # J.turno monta work/ inteiro com --ro-bind: ./repo (hardlinks) fica só leitura junto
            tentativas.append({**{x: t.get(x) for x in CAMPOS_T}, "etapa": e["nome"]})
            if t["infra"]:
                motivo = "infra"
                break
            sid = t.get("sessao")
            dados, erro = None, None
            try:
                dados = J.extrair_json(t["texto_final"])
                e["validar"](dados)
            except (ValueError, json.JSONDecodeError) as x:
                erro = x
            if erro is not None:
                J.log(f"{juiz} t1 {d.name} {e['nome']}: JSON inválido ({str(erro)[:120]}); correção na mesma sessão")
                t2 = J.turno(juiz, run, work, f"A sua resposta não pôde ser aceita: {erro}. Responda de novo, somente "
                             "com o objeto JSON completo e corrigido, no schema pedido, sem texto antes ou depois.",
                             sid, f"{e['nome']}-2", [])
                tentativas.append({**{x: t2.get(x) for x in CAMPOS_T}, "etapa": e["nome"]})
                try:
                    if t2["infra"]:
                        raise ValueError("correção falhou por infraestrutura")
                    dados = J.extrair_json(t2["texto_final"])
                    e["validar"](dados)
                except (ValueError, json.JSONDecodeError) as x2:
                    sessoes_json += 1
                    J.log(f"{juiz} t1 {d.name} {e['nome']}: JSON inválido de novo ({str(x2)[:120]}); "
                          f"{'sessão nova' if sessoes_json < 3 else 'DESISTE (falha do juiz)'}")
                    motivo = "json"
                    break
            alvo = d / f"resultado-{e['nome']}.json"
            if alvo.exists():
                tentativas[-1]["repeticao_sem_valor"] = True  # B1 travado: a nova resposta não vale
            else:
                _w(alvo, {"juiz": juiz, "modelo": J.JUIZES[juiz]["modelo"], "repo": repo, "codigo": d.name,
                          "etapa": e["nome"], "extra": e.get("extra", {}), "resposta": dados, "sessao": sid,
                          "registrado_em": dt.datetime.now().isoformat()})
        _w(d / "tentativas.json", tentativas)
        if motivo is None:
            return "ok"
        if motivo == "json":
            if sessoes_json >= 3:
                _w(d / "falha.json", {"motivo": "json", "tentativas": tentativas})
                return "falha_juiz"
            continue
        t = tentativas[-1]
        if esperou >= J.ESPERA_MAX:
            _w(d / "falha.json", {"motivo": "infra_esgotada", "tentativas": tentativas})
            return "esgotada"
        if not t["cota"] and sum(1 for x in tentativas if x.get("infra") and not x.get("cota")) >= 3:
            J.log(f"{juiz} t1 {d.name}: 3 falhas que NÃO parecem de cota; DESISTE (ver stderr em {run})")
            _w(d / "falha.json", {"motivo": "infra_nao_cota", "tentativas": tentativas})
            return "falha_juiz"
        J.log(f"{juiz} t1 {d.name}: {'limite de uso' if t['cota'] else 'falha de infraestrutura'}; "
              f"nova sessão em {J.ESPERA_COTA // 60} min")
        time.sleep(J.ESPERA_COTA)
        esperou += J.ESPERA_COTA


# ------------------------------------------------------------------------------------------------- 3. clusters
def _particao(conj: str, repo: str, juiz: str, grupo: str, uids: list[str]) -> list[list[str]] | None:
    """Partição do pré-grupo segundo o juiz; None = ainda não julgado. Falha do juiz = tudo separado."""
    d = base(conj) / repo / "fusao" / juiz / grupo
    if (d / "resultado-fusao.json").exists():
        return [[str(x) for x in c["achados"]] for c in _r(d / "resultado-fusao.json")["resposta"]["clusters"]]
    if (d / "falha.json").exists():
        return [[u] for u in uids]
    return None


def clusters(conj: str):
    rot = roteamento(conj)
    for repo in sorted({v["repo"] for v in rot.values()}):
        d = base(conj) / repo
        if (d / "clusters.json").exists():
            print(f"{repo}: clusters já gravados")
            continue
        pg, achados = _r(d / "pregrupos.json"), _r(d / "achados.json")
        finais, pend, falhas = [], [], 0
        for g, uids in pg.items():
            if len(uids) == 1:
                finais.append(uids)
                continue
            parts = {j: _particao(conj, repo, j, g, uids) for j in FUSORES}
            if any(p is None for p in parts.values()):
                pend.append(g)
                continue
            falhas += sum((d / "fusao" / j / g / "falha.json").exists() for j in FUSORES)
            rot_j = {j: {u: n for n, c in enumerate(p) for u in c} for j, p in parts.items()}
            enc = {}
            for u in uids:  # encontro das partições: juntos só se os DOIS juntaram
                enc.setdefault(tuple(rot_j[j][u] for j in FUSORES), []).append(u)
            finais += [sorted(c) for c in enc.values()]
        if pend:
            print(f"{repo}: fusão pendente em {len(pend)} pré-grupos ({pend[:5]}…); clusters não gerados")
            continue
        random.Random(f"{J.SEMENTE}-t1-clusters-{repo}-{conj}").shuffle(finais)
        out = {}
        for n, c in enumerate(finais, 1):
            out[f"{PREFIXO[repo]}-{n:03d}"] = {"achados": c, "juizes": [JUIZ_UNICO]}  # E4 §1
        _w(d / "clusters.json", out)
        (d / "clusters.json").chmod(0o600)  # o campo juizes deixa inferir família: só o executor lê
        print(f"{repo}: {len(out)} clusters de {len(achados)} achados (fusões com falha do juiz: {falhas})")


# ------------------------------------------------------------------------------------------------- 5. palpite
def _vereditos_completos(conj: str, repo: str) -> bool:
    d = base(conj) / repo
    n = "b2" if fosseis(repo) else "b1"
    return all((d / "verif" / j / c / f"resultado-{n}.json").exists()
               for c, v in _r(d / "clusters.json").items() for j in v["juizes"])


def amostra_palpite(conj: str):
    """Sorteia, por repo, até PALPITE_N clusters de cada família entre os de uma família só. Grava a família (é o
    gabarito do palpite) em palpite-amostra.json (0600). Só depois de TODOS os vereditos (E4 §3)."""
    rot = roteamento(conj)
    pend = [r for r in repos(conj) if not _vereditos_completos(conj, r)]
    if pend:
        raise SystemExit(f"vereditos incompletos em {pend}: o palpite vem depois de todos (E4 §3)")
    for repo in repos(conj):
        d = base(conj) / repo
        if (d / "palpite-amostra.json").exists():
            print(f"{repo}: amostra do palpite já gravada")
            continue
        achados, cl = _r(d / "achados.json"), _r(d / "clusters.json")
        por_fam = {f: [] for f in FAMILIAS}
        for c in sorted(cl):
            fams = {rot[achados[u]["pacote"]]["familia"] for u in cl[c]["achados"]}
            if len(fams) == 1:
                por_fam[fams.pop()].append(c)
        out = {}
        for f in FAMILIAS:
            lista = por_fam[f]
            random.Random(f"{J.SEMENTE}-t1-palpite-{repo}-{f}-{conj}").shuffle(lista)
            out.update({c: f for c in lista[:PALPITE_N]})
        _w(d / "palpite-amostra.json", out)
        (d / "palpite-amostra.json").chmod(0o600)
        print(f"{repo}: amostra de {len(out)} clusters (disponíveis por família: "
              + ", ".join(f"{f} {len(por_fam[f])}" for f in FAMILIAS) + ")")


def _binom_cauda(k: int, n: int, p: float = 1 / 3) -> float:
    """P(X >= k) com X ~ Binomial(n, p): acerto acima do acaso de 1/3."""
    from math import comb
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def resumo_palpite(conj: str, juiz: str = JUIZ_UNICO) -> dict:
    """Acerto por família autora e no total, contra o acaso de 1/3. Só contagens."""
    tab = {f: {"n": 0, "acertos": 0, "nao_sei": 0, "conf": []} for f in FAMILIAS}
    faltam = 0
    for repo in repos(conj):
        d = base(conj) / repo
        if not (d / "palpite-amostra.json").exists():
            continue
        for c, f in _r(d / "palpite-amostra.json").items():
            arq = d / "palpite" / juiz / c / "resultado-palpite.json"
            if not arq.exists():
                faltam += 1
                continue
            r = _r(arq)["resposta"]
            t = tab[f]
            t["n"] += 1
            t["acertos"] += r["familia_palpite"] == f
            t["nao_sei"] += r["familia_palpite"] == "nao_sei"
            t["conf"].append(r["confianca"])
    out = {}
    for f, t in tab.items():
        out[f] = {"n": t["n"], "acertos": t["acertos"], "nao_sei": t["nao_sei"],
                  "taxa": round(t["acertos"] / t["n"], 3) if t["n"] else None,
                  "confianca_media": round(sum(t["conf"]) / len(t["conf"]), 1) if t["conf"] else None}
    n, k = sum(t["n"] for t in tab.values()), sum(t["acertos"] for t in tab.values())
    out["total"] = {"n": n, "acertos": k, "taxa": round(k / n, 3) if n else None,
                    "p_acima_do_acaso": round(_binom_cauda(k, n), 4) if n else None, "faltam": faltam}
    return out


# ------------------------------------------------------------------------------------------------- orquestração
def repos(conj: str) -> list[str]:
    return sorted({v["repo"] for v in roteamento(conj).values()})


def fila(conj: str, etapa: str, juiz: str) -> list[tuple[str, str]]:
    """[(repo, código)] na ordem sorteada para o juiz (semente gravada; refeita igual → confere)."""
    itens = []
    for repo in repos(conj):
        d = base(conj) / repo
        if etapa == "fusao":
            if juiz not in FUSORES + FUSORES_SENSIBILIDADE:
                raise SystemExit(f"fusão é de {FUSORES + FUSORES_SENSIBILIDADE} (E4 §1, E5 §5)")
            itens += [(repo, g) for g, u in _r(d / "pregrupos.json").items() if len(u) > 1]
        elif etapa == "palpite":
            if not (d / "palpite-amostra.json").exists():
                raise SystemExit(f"{repo}: amostra do palpite não sorteada (amostra-palpite)")
            itens += [(repo, c) for c in _r(d / "palpite-amostra.json")]
        else:
            if not (d / "clusters.json").exists():
                raise SystemExit(f"{repo}: clusters ainda não gerados")
            if juiz not in VERIFICADORES:
                raise SystemExit(f"verificação é de {VERIFICADORES} (E5)")
            itens += [(repo, c) for c in _r(d / "clusters.json")]
    itens.sort()
    random.Random(f"{J.SEMENTE}-{juiz}-t1-{etapa}-{conj}").shuffle(itens)
    arq = base(conj) / f"ordem-{etapa}-{juiz}.json"
    if arq.exists() and _r(arq) != [list(x) for x in itens]:
        raise SystemExit(f"ordem gravada em {arq} difere da sorteada (pré-grupos/clusters mudaram?): não sigo")
    _w(arq, itens)
    return itens


def etapas_de(conj: str, etapa: str, repo: str, cod: str, juiz: str) -> list[dict]:
    if etapa == "fusao":
        p, extra = prompt_fusao(conj, repo, cod, juiz)
        return [{"nome": "fusao", "prompt": p, "extra": extra,
                 "validar": lambda x, u=extra["uids"]: validar_fusao(x, cod, u)}]
    if etapa == "palpite":
        p, extra = prompt_palpite(conj, repo, cod, juiz)
        return [{"nome": "palpite", "prompt": p, "extra": extra, "validar": lambda x: validar_palpite(x, cod)}]
    p, extra = prompt_b1(conj, repo, cod, juiz)
    et = [{"nome": "b1", "prompt": p, "extra": extra, "validar": lambda x: validar_b1(x, cod)}]
    ids = [f["id"] for f in fosseis(repo)]
    if ids:  # repo sem fóssil (repo-pequeno): não há tempo 2
        et.append({"nome": "b2", "prompt": prompt_b2(repo, cod), "validar": lambda x: validar_b2(x, cod, ids)})
    return et


def gasto(conj: str, etapa: str, juiz: str) -> float:
    """US$ já gastos por `juiz` nesta etapa, pela régua do Triatlo (precos.toml via analise/custo.py), somando o
    uso bruto de TODO turno gravado (inclusive sessões refeitas, que o tentativas.json não guarda)."""
    import sys
    sys.path.insert(0, str(J.REPO / "analise"))
    from custo import custo_turno
    cli, sub = J.JUIZES[juiz]["cli"], {"fusao": "fusao", "palpite": "palpite"}.get(etapa, "verif")
    tot = 0.0
    for f in base(conj).glob(f"*/{sub}/{juiz}/*/s*/saida-*.jsonl"):
        c = custo_turno(cli, J.JUIZES[juiz]["modelo"], J.ler(cli, f.read_text()))["usd"]
        tot += c or 0.0
    return tot


def executar(conj: str, etapa: str, juiz: str, maximo: int | None = None, teto: float | None = None):
    """maximo: para depois de N sessões novas (sonda paga). teto: não abre sessão nova se o gasto já passou."""
    J.trava(juiz)
    J.log(f"=== {juiz} t1 {etapa} conjunto={conj} max={maximo} teto={teto}")
    novas = 0
    for repo, cod in fila(conj, etapa, juiz):
        d = base(conj) / repo / {"fusao": "fusao", "palpite": "palpite"}.get(etapa, "verif") / juiz / cod
        if maximo is not None and novas >= maximo:
            J.log(f"{juiz} t1 {etapa}: {maximo} sessões novas feitas (--max); para aqui (relançar retoma)")
            break
        if teto is not None and (g := gasto(conj, etapa, juiz)) >= teto:
            J.log(f"{juiz} t1 {etapa}: gasto US$ {g:.2f} ≥ teto US$ {teto:.2f}; para aqui (relançar retoma)")
            break
        r = sessao(d, juiz, repo, etapas_de(conj, etapa, repo, cod, juiz))
        if r != "pulada":
            novas += 1
            J.log(f"{juiz} t1 {etapa} {cod}: {r}")
        if r == "esgotada":  # 10 h sem cota (limite semanal): parar a fila; relançar retoma daqui
            J.log(f"{juiz} t1 {etapa}: cota não voltou em 10 h; fila interrompida (relançar o mesmo comando retoma)")
            break
    J.log(f"=== fim {juiz} t1 {etapa}")


def estado(conj: str):
    for repo in repos(conj):
        d = base(conj) / repo
        if not (d / "pregrupos.json").exists():
            print(f"{repo}: sem pré-grupos")
            continue
        multi = sum(1 for u in _r(d / "pregrupos.json").values() if len(u) > 1)
        for j in FUSORES + FUSORES_SENSIBILIDADE:
            ok = len(list((d / "fusao" / j).glob("*/resultado-fusao.json")))
            fa = len(list((d / "fusao" / j).glob("*/falha.json")))
            print(f"{repo} fusão {j}: {ok}/{multi} (falhas {fa})")
        if (d / "clusters.json").exists():
            cl = _r(d / "clusters.json")
            n2 = 1 + bool(fosseis(repo))
            for j in VERIFICADORES:
                tot = len(cl)
                ok = sum(1 for c in cl if (d / "verif" / j / c / f"resultado-b{n2}.json").exists())
                fa = len(list((d / "verif" / j).glob("*/falha.json")))
                print(f"{repo} verificação {j}: {ok}/{tot} (falhas {fa})")
        if (d / "palpite-amostra.json").exists():
            tot = len(_r(d / "palpite-amostra.json"))
            for j in VERIFICADORES:
                ok = len(list((d / "palpite" / j).glob("*/resultado-palpite.json")))
                print(f"{repo} palpite {j}: {ok}/{tot}")


def ensaio(conj: str, etapa: str, juiz: str):
    n, tam = 0, []
    for repo, cod in fila(conj, etapa, juiz):
        for e in etapas_de(conj, etapa, repo, cod, juiz):
            alvo = J.BASE / "_ensaio" / conj / "t1" / repo / etapa / juiz
            alvo.mkdir(parents=True, exist_ok=True)
            (alvo / f"{cod}-{e['nome']}.md").write_text(e["prompt"])
            n += 1
            tam.append(len(e["prompt"]))
    print(f"ENSAIO t1 {etapa} {juiz}: {n} turnos; prompt {min(tam, default=0)}–{max(tam, default=0)} car.; "
          f"em {J.BASE / '_ensaio' / conj / 't1'}")


def main():
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "estado"
    conj = J.opcao("conjunto", "calibracao")
    etapa, juiz = J.opcao("etapa"), J.opcao("juiz")
    if cmd == "pregrupos":
        return pregrupos(conj)
    if cmd == "clusters":
        return clusters(conj)
    if cmd == "estado":
        return estado(conj)
    if cmd == "amostra-palpite":
        return amostra_palpite(conj)
    if cmd == "resumo-palpite":
        return print(json.dumps(resumo_palpite(conj, juiz or JUIZ_UNICO), ensure_ascii=False, indent=1))
    if etapa not in ("fusao", "verificar", "palpite") or juiz not in J.JUIZES:
        raise SystemExit(__doc__)
    if cmd == "ensaio":
        return ensaio(conj, etapa, juiz)
    if cmd == "executar":
        mx, tt = J.opcao("max"), J.opcao("teto")
        return executar(conj, etapa, juiz, int(mx) if mx else None, float(tt) if tt else None)
    if cmd == "gasto":
        return print(f"{juiz} t1 {etapa}: US$ {gasto(conj, etapa, juiz):.4f}")
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
