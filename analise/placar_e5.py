"""Placar da T1 com mais de um juiz (Emenda E5 §4, §4a, §5, §6). Reusa `placar_t1.py` (nota, pool, bordas da E1 §2.5).

Modos (decididos só pela existência de arquivos e travas, nunca pelo conteúdo dos vereditos):
- `tres`  Opus, Sol e Neon completos: maioria de três, gravidade mediana (dois V: a mais baixa), fóssil por dois juízes;
- `dois`  Opus e Sol completos, Neon não: Q1 = média do Q1 por juiz, mesmo bootstrap (repos e clusters) para os dois;
- `e4`    Sol incompleto: só com decisão registrada (`sem_sol`); sem ela, não desblinda (falha fechada).

Casos em que a emenda é omissa (decisões técnicas, 03/12, sem ler nenhum veredito do Sol):
 1. A maioria usa o veredito CRU do B1; o fóssil combinado (dois juízes no mesmo id) só entra depois e vira V. "Sem
    maioria" inclui V/F/incerto; se há fóssil, conta contradição e fica sem nível.
 2. §4a.2 (sem o juiz da casa): fóssil de cluster de uma família exige os DOIS juízes restantes. No modo `dois`, quem
    resta pode ser um só (Anthropic → Sol; OpenAI → Opus): vale o veredito dele; Google e clusters mistos exigem os
    dois concordarem (senão incerto; gravidade a mais baixa). Nesse modo a severidade do juiz se confunde com a
    família, e a saída sai marcada (`confundido`).
 3. §4a.3: as medidas usam o B1 cru, com clusters fósseis incluídos; V = 1, falso e incerto = 0. Bootstrap reamostra os
    clusters de uma família juntos (2.000, semente 20261201), descartando amostras sem um dos grupos.
 4. §4a.4: AC1 e taxa sobre V × não V (pares de juízes); kappa da gravidade só onde os dois disseram V (4 níveis).
 5. §5: fusão do Sol que terminou em falha do juiz = tudo separado (como em `julgar_t1.clusters`), com a contagem
    reportada; fusão incompleta = sensibilidade não calculada. Pedaço herda também a contradição de fóssil (sem recontar).
 6. §6: antes de 10/12/2026 20h a desblindagem recusa Neon incompleto. Neon só conta se o último veredito dele
    (`registrado_em`) é até esse prazo; sem `registrado_em`, não conta.
    D13 (autor, 08/12/2026 17h15): prazo REMOVIDO (`PRAZO_NEON = None`): a chave espera o Neon completo, sem data, e
    o Neon completo conta sempre. O mecanismo do prazo fica no código (testado com uma data) caso volte por desvio.
 7. Trava que não lista todos os vereditos do juiz não vale (uma trava truncada passaria na conferência de hash).
    Juiz completo sem trava, ou trava de juiz incompleto, param. A fusão do Sol, se completa, também exige trava.

Uso (não abre chave nem mostra conteúdo):
  python3 analise/placar_e5.py trava --juiz sol [--parte vereditos|fusao]   grava analise/travas/t1-<parte>-<juiz>.sha256
  (recusa se incompleto: 268 B1 e 187 B2; 97 fusões). O placar roda por `analise/desblindar.py`.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacotes as PK  # noqa: E402
import placar_t1 as P1  # noqa: E402

REPO = P1.REPO
BASE = Path("/srv/triatlo/julgamentos/placar/t1")
TRAVAS = REPO / "analise" / "travas"
FAM = PK.FAMILIA_BRACO
CASA = {"opus": "anthropic", "sol": "openai", "neon": "google"}
FAMILIAS = ("anthropic", "openai", "google")
PRAZO_NEON: dt.datetime | None = None  # D13 (08/12): sem prazo; era dt.datetime(2026, 12, 10, 20, 0) (E5 §6)
ESPERADO = {"vereditos": (268, 187), "fusao": 97}
LETRA = {"verdadeiro": "V", "falso": "F", "incerto": "I"}
_r = P1._r


# ------------------------------------------------------------------------------------------- arquivos e travas
def _repos(base: Path) -> list[Path]:
    return sorted(p for p in base.iterdir() if (p / "clusters.json").exists())


def _fosseis(repo: str) -> list[str]:
    return [f["id"] for f in _r(REPO / "tarefas/t1-revisao/gabarito.json")["fosseis"] if f["repo"] == repo]


def arquivos_vereditos(base: Path, juiz: str) -> tuple[list[Path], list[Path]]:
    """(B1 exigidos, B2 exigidos) do juiz: um B1 por cluster; um B2 por cluster nos repos com fóssil."""
    b1, b2 = [], []
    for d in _repos(base):
        for c in sorted(_r(d / "clusters.json")):
            b1.append(d / "verif" / juiz / c / "resultado-b1.json")
            if _fosseis(d.name):
                b2.append(d / "verif" / juiz / c / "resultado-b2.json")
    return b1, b2


def completo(base: Path, juiz: str) -> bool:
    b1, b2 = arquivos_vereditos(base, juiz)
    return bool(b1) and all(f.exists() for f in b1 + b2)


def arquivos_fusao(base: Path, juiz: str = "sol") -> list[Path | None]:
    """Resultado ou falha de cada pré-grupo com 2+ achados; None onde falta."""
    out = []
    for d in _repos(base):
        pg = _r(d / "pregrupos.json") if (d / "pregrupos.json").exists() else {}
        for g in sorted(g for g, u in pg.items() if len(u) > 1):
            p = d / "fusao" / juiz / g
            out.append(next((p / n for n in ("resultado-fusao.json", "falha.json") if (p / n).exists()), None))
    return out


def _sha(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def conferir_hashes(trava: Path, base: Path, exigidos: list[Path]) -> str | None:
    if not trava.exists():
        return f"trava ausente ({trava.name})"
    listados = set()
    for ln in trava.read_text().splitlines():
        if ln.startswith("#") or not ln.strip():
            continue
        h, arq = ln.split(None, 1)
        f = base / arq.strip()
        if not f.exists() or _sha(f) != h:
            return f"{arq.strip()} não confere com {trava.name}"
        listados.add(f)
    fora = [f for f in exigidos if f not in listados]
    return f"{trava.name} não cobre {len(fora)} arquivo(s)" if fora else None


def _no_prazo(base: Path, juiz: str) -> bool:
    if PRAZO_NEON is None:  # D13
        return True
    b1, b2 = arquivos_vereditos(base, juiz)
    try:
        return max(dt.datetime.fromisoformat(_r(f)["registrado_em"]) for f in b1 + b2) <= PRAZO_NEON
    except (KeyError, TypeError, ValueError):
        return False


def preparar(base: Path, travas: Path, sem_sol: bool = False, agora: dt.datetime | None = None) -> tuple[list[str], dict]:
    """Confere travas e prazo ANTES da chave. Devolve (erros, {"modo", "juizes", "fusao", "notas"})."""
    agora = agora or dt.datetime.now()
    erros, notas = [], []

    def conf(juiz, nome):
        b1, b2 = arquivos_vereditos(base, juiz)
        e = conferir_hashes(travas / nome, base, b1 + b2)
        if e:
            erros.append(f"T1 ({juiz}): {e}")

    conf("opus", "t1-vereditos.sha256")
    if not completo(base, "opus"):
        erros.append("T1 (opus): vereditos incompletos")
    modo, juizes = "e4", ["opus"]
    if completo(base, "sol"):
        conf("sol", "t1-vereditos-sol.sha256")
        if sem_sol:
            erros.append("decisão sem_sol com o Sol completo: contraditória (E5 §4)")
        modo, juizes = "dois", ["opus", "sol"]
    elif (travas / "t1-vereditos-sol.sha256").exists():
        erros.append("T1 (sol): há trava, mas os vereditos estão incompletos")
    elif not sem_sol:
        erros.append("T1 (sol): vereditos incompletos e trava ausente (E4 só com decisão registrada sem_sol)")
    tn = travas / "t1-vereditos-neon.sha256"
    if completo(base, "neon"):
        conf("neon", tn.name)
        if not _no_prazo(base, "neon"):
            notas.append("Neon completo depois do prazo (ou sem data): fora do placar (E5 §6)")
        elif modo == "dois":
            modo, juizes = "tres", ["opus", "sol", "neon"]
        else:
            notas.append("Neon completo, Sol não: volta a valer a E4 (E5 §4)")
    else:
        if tn.exists():
            erros.append("T1 (neon): há trava, mas os vereditos estão incompletos")
        if PRAZO_NEON is None:
            erros.append("Neon incompleto: a chave espera o Neon completo, sem prazo (D13)")
        elif agora < PRAZO_NEON:
            erros.append(f"Neon incompleto: a chave espera até {PRAZO_NEON:%d/%m/%Y %Hh} (E5 §6)")
    fus = arquivos_fusao(base)
    fusao = bool(fus) and all(fus)
    if fusao:
        e = conferir_hashes(travas / "t1-fusao-sol.sha256", base, fus)
        if e:
            erros.append(f"T1 (fusão do Sol): {e}")
    elif (travas / "t1-fusao-sol.sha256").exists():
        erros.append("T1 (fusão do Sol): há trava, mas as fusões estão incompletas")
    return erros, {"modo": modo, "juizes": juizes, "fusao": fusao, "notas": notas}


def gerar_trava(base: Path, juiz: str, parte: str, saida: Path, esperado=None) -> str:
    """Só hashes. Recusa se incompleto ou se a trava já existe."""
    if saida.exists():
        raise SystemExit(f"{saida.name} já existe: não sobrescrevo trava")
    if parte == "vereditos":
        b1, b2 = arquivos_vereditos(base, juiz)
        n = (sum(f.exists() for f in b1), sum(f.exists() for f in b2))
        esp = tuple(esperado or ESPERADO["vereditos"])
        if n != esp or (len(b1), len(b2)) != esp:
            raise SystemExit(f"{juiz} incompleto: B1 {n[0]}/{esp[0]}, B2 {n[1]}/{esp[1]}; não travo")
        arqs, rot = b1 + b2, f"{n[0]} B1, {n[1]} B2"
    else:
        fus = arquivos_fusao(base, juiz)
        esp = esperado or ESPERADO["fusao"]
        if len(fus) != esp or not all(fus):
            raise SystemExit(f"fusão do {juiz} incompleta: {sum(bool(f) for f in fus)}/{esp}; não travo")
        arqs, rot = fus, f"{len(fus)} fusões"
    arqs = [d / "clusters.json" for d in _repos(base)] + arqs
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(f"# Trava da T1 (E5): {parte} do juiz {juiz}, {dt.datetime.now():%d/%m/%Y %H:%M}, ANTES da chave. {rot}.\n"
                     f"# Base: {base}. Conferir: cd lá && sha256sum -c <(grep -v '^#' este-arquivo)\n"
                     + "".join(f"{_sha(f)}  {f.relative_to(base)}\n" for f in arqs))
    return f"{saida.name}: {rot}, {len(arqs)} arquivos"


# ------------------------------------------------------------------------------------------------- combinação
def votos(base: Path, juiz: str) -> dict:
    """{repo: {cluster: (V|F|I, gravidade|None, fóssil|None)}}, B1 cru."""
    out = {}
    for d in _repos(base):
        fos = _fosseis(d.name)
        out[d.name] = {}
        for c in _r(d / "clusters.json"):
            v = d / "verif" / juiz / c
            b1 = _r(v / "resultado-b1.json")["resposta"]
            f = (_r(v / "resultado-b2.json")["resposta"].get("fossil") or None) if fos else None
            ver = LETRA[b1["veredito"]]
            out[d.name][c] = (ver, b1["gravidade"] if ver == "V" else None, f)
    return out


def _baixa_mediana(grs: list[str]) -> str:
    o = sorted(grs, key=lambda g: P1.NIVEL[g])
    return o[(len(o) - 1) // 2]


def combinar_votos(vs: list[tuple]) -> tuple[str, str | None, str | None, bool]:
    """(V|F|I, nível, fóssil, contradição) de 1, 2 ou 3 votos. Três: maioria. Dois: só se concordam. Um: ele."""
    n = len(vs)
    minimo = {1: 1, 2: 2, 3: 2}[n]
    cont = {x: sum(v[0] == x for v in vs) for x in "VFI"}
    ver = next((x for x in "VFI" if cont[x] >= minimo), "I")
    fos = next((f for f in sorted({v[2] for v in vs if v[2]}) if sum(v[2] == f for v in vs) >= minimo), None)
    if fos and ver != "V":
        return "V", None, fos, True
    return ver, (_baixa_mediana([v[1] for v in vs if v[0] == "V"]) if ver == "V" else None), fos, False


def com_votos(molde: dict, vot: dict, quem) -> dict:
    """Cópia de `molde` (formato de P1.carregar) com o veredito combinado dos juízes `quem(repo, cid)`."""
    out = copy.deepcopy(molde)
    for r, R in out.items():
        R["contradicoes_fossil"] = 0
        for c, x in R["clusters"].items():
            ver, niv, fos, contra = combinar_votos([vot[j][r][c] for j in quem(r, c)])
            R["contradicoes_fossil"] += contra
            x.update({"v": ver, "nivel": niv, "fossil": fos,
                      "peso": (P1.PESO[niv] if niv else 1) if ver == "V" else 0})
    return out


def familias_cluster(molde: dict, chave: dict) -> dict:
    return {(r, c): {FAM[chave[p]["braco"]] for p in x["pacotes"]}
            for r, R in molde.items() for c, x in R["clusters"].items()}


# --------------------------------------------------------------------------------------------- placar médio
def placar_media(lista: list[dict], chave: dict, boot: int = 2000) -> dict:
    """Q1 médio entre juízes, com a MESMA reamostragem de repos e clusters. Com um só, igual a P1.placar."""
    bracos = sorted({v["braco"] for v in chave.values()})
    repos = sorted(lista[0])
    for d in lista[1:]:
        if sorted(d) != repos or any(list(d[r]["clusters"]) != list(lista[0][r]["clusters"]) for r in repos):
            raise ValueError("juízes com clusters diferentes: a média exige a mesma partição")
    pac = {(r, b): next((p for p, v in chave.items() if v["braco"] == b and v["id"].endswith(f"-{r}")), None)
           for r in repos for b in bracos}

    def q1(rs, cids):
        return {b: sum((P1.nota_repo(d[r], pac[(r, b)], cids[r])["nota"] if pac[(r, b)] else 0.0)
                       for d in lista for r in rs) / (len(rs) * len(lista)) for b in bracos}

    Q = q1(repos, {r: list(lista[0][r]["clusters"]) for r in repos})
    lider = max(Q, key=Q.get)
    rnd = random.Random(P1.SEMENTE)
    difs = {b: [] for b in bracos if b != lider}
    for _ in range(boot):
        rs = [rnd.choice(repos) for _ in repos]
        cids = {}
        for r in repos:
            ks = list(lista[0][r]["clusters"])
            cids[r] = [rnd.choice(ks) for _ in ks]
        qb = q1(rs, cids)
        for b in difs:
            difs[b].append(qb[lider] - qb[b])
    emp = {}
    for b, xs in difs.items():
        xs.sort()
        lo, hi = xs[int(0.025 * len(xs))], xs[min(len(xs) - 1, int(0.975 * len(xs)))]
        dif = Q[lider] - Q[b]
        emp[b] = {"dif": round(dif, 2), "ic95": [round(lo, 2), round(hi, 2)], "empate_tecnico": dif < 5 or lo <= 0 <= hi}
    return {"Q1": {b: round(v, 2) for b, v in sorted(Q.items(), key=lambda x: -x[1])}, "lider": lider,
            "empate_com_lider": emp, "boot": boot, "semente": P1.SEMENTE}


# --------------------------------------------------------------------------------------- medidas da E5 §4a, §5
def favorecimento(vot: dict, fams: dict, boot: int = 2000) -> dict:
    """Δ_J (§4a.3) por juiz e medida, em clusters de uma só família, com IC 95 % por bootstrap de clusters."""
    juizes = sorted(vot)
    if len(juizes) < 2:
        return {}
    med = {"V": lambda v: 1.0 if v[0] == "V" else 0.0,
           "nivel": lambda v: P1.NIVEL[v[1]] + 1.0 if v[0] == "V" else 0.0}
    uni = [(rc, next(iter(f))) for rc, f in sorted(fams.items()) if len(f) == 1]
    out = {}
    for j in juizes:
        outros = [k for k in juizes if k != j]
        out[j] = {}
        for nome, m in med.items():
            d = [(fam == CASA[j], m(vot[j][r][c]) - sum(m(vot[k][r][c]) for k in outros) / len(outros))
                 for (r, c), fam in uni]

            def delta(xs):
                a, b = [x for casa, x in xs if casa], [x for casa, x in xs if not casa]
                return sum(a) / len(a) - sum(b) / len(b) if a and b else None

            rnd = random.Random(f"{P1.SEMENTE}-fav-{j}-{nome}")
            bs = [delta([rnd.choice(d) for _ in d]) for _ in range(boot)] if d else []
            bs = sorted(x for x in bs if x is not None)
            dl = delta(d)
            out[j][nome] = {"delta": None if dl is None else round(dl, 3), "n_casa": sum(c for c, _ in d),
                            "n_fora": sum(not c for c, _ in d),
                            "ic95": [round(bs[int(0.025 * len(bs))], 3),
                                     round(bs[min(len(bs) - 1, int(0.975 * len(bs)))], 3)] if bs else None}
    return out


def ac1(pares: list[tuple[bool, bool]]) -> dict:
    n = len(pares)
    if not n:
        return {"n": 0}
    pa = sum(a == b for a, b in pares) / n
    pi = sum(a + b for a, b in pares) / (2 * n)
    pe = 2 * pi * (1 - pi)
    return {"n": n, "taxa": round(pa, 3), "ac1": round((pa - pe) / (1 - pe), 3)}


def concordancia(vot: dict) -> dict:
    out = {}
    for a, b in itertools.combinations(sorted(vot), 2):
        ids = [(r, c) for r in vot[a] for c in vot[a][r]]
        x = ac1([(vot[a][r][c][0] == "V", vot[b][r][c][0] == "V") for r, c in ids])
        gr = [(P1.NIVEL[vot[a][r][c][1]], P1.NIVEL[vot[b][r][c][1]]) for r, c in ids
              if vot[a][r][c][0] == "V" and vot[b][r][c][0] == "V"]
        k = P1.kappa_quadratico(gr)
        out[f"{a}×{b}"] = {"V": x, "gravidade": {"n": len(gr), "kappa_quadratico": None if k is None else round(k, 3)}}
    return out


def palpite(base: Path, juiz: str) -> dict:
    mat = {f: {} for f in FAMILIAS}
    faltam = 0
    for d in _repos(base):
        am = d / "palpite-amostra.json"
        for c, f in (_r(am) if am.exists() else {}).items():
            arq = d / "palpite" / juiz / c / "resultado-palpite.json"
            if not arq.exists():
                faltam += 1
                continue
            p = _r(arq)["resposta"]["familia_palpite"]
            mat[f][p] = mat[f].get(p, 0) + 1
    n = sum(sum(m.values()) for m in mat.values())
    return {"matriz": mat, "n": n, "acertos": sum(m.get(f, 0) for f, m in mat.items()), "faltam": faltam}


def particao_sol(base: Path, juiz: str = "sol") -> tuple[dict, int]:
    """{repo: {achado: rótulo da partição do Sol}}, nº de falhas (falha = tudo separado)."""
    rot, falhas = {}, 0
    for d in _repos(base):
        rot[d.name] = {}
        for g, us in _r(d / "pregrupos.json").items():
            p = d / "fusao" / juiz / g / "resultado-fusao.json"
            if len(us) > 1 and p.exists():
                for n, c in enumerate(_r(p)["resposta"]["clusters"]):
                    rot[d.name].update({str(u): (g, n) for u in c["achados"]})
            else:
                falhas += len(us) > 1
                rot[d.name].update({u: (g, u) for u in us})
    return rot, falhas


def concordancia_fusao(base: Path, rot: dict) -> dict:
    tot = conc = so_opus = so_sol = 0
    for d in _repos(base):
        op = {u: c for c, x in _r(d / "clusters.json").items() for u in x["achados"]}
        for us in _r(d / "pregrupos.json").values():
            for a, b in itertools.combinations(sorted(us), 2):
                o, s = op[a] == op[b], rot[d.name][a] == rot[d.name][b]
                tot += 1
                conc += o == s
                so_opus += o and not s
                so_sol += s and not o
    return {"pares": tot, "concordam": conc, "fracao": round(conc / tot, 3) if tot else None,
            "so_opus_junta": so_opus, "so_sol_junta": so_sol}


def encontro(dados: dict, base: Path, rot: dict) -> dict:
    """Mesmo formato de dados, com cada cluster do Opus partido pela partição do Sol (herda veredito e fóssil)."""
    out = {}
    for r, R in dados.items():
        cls, achs = _r(base / r / "clusters.json"), _r(base / r / "achados.json")
        novo = {}
        for c, x in R["clusters"].items():
            grupos: dict = {}
            for u, al in zip(cls[c]["achados"], x["alegadas"]):
                grupos.setdefault(rot[r][u], []).append((u, al))
            for n, itens in enumerate(grupos.values(), 1):
                novo[f"{c}/{n}"] = {**x, "pacotes": sorted({achs[u]["pacote"] for u, _ in itens}),
                                    "alegadas": [al for _, al in itens]}
        out[r] = {**R, "clusters": novo}
    return out


# ------------------------------------------------------------------------------------------------- placar da E5
def placar_e5(base: Path, chave: dict, prep: dict, pacotes: Path | None = None, boot: int = 2000) -> dict:
    js, modo = prep["juizes"], prep["modo"]
    molde = P1.carregar(base, "opus", pacotes=pacotes)
    vot = {j: votos(base, j) for j in js}
    fams = familias_cluster(molde, chave)
    por = {j: P1.carregar(base, j, pacotes=pacotes) for j in js}
    cada = {j: P1.placar(por[j], chave, boot=boot) for j in js}
    r: dict = {"modo": modo, "juizes": js, "notas": prep["notas"], "e4": cada["opus"], "por_juiz": cada}
    if modo == "tres":
        finais = [com_votos(molde, vot, lambda *_: js)]
        r["combinado"] = P1.placar(finais[0], chave, boot=boot)
        principal = r["combinado"]
    else:  # dois: média dos Q1; e4: o próprio Opus
        finais = [por[j] for j in js]
        principal = placar_media(finais, chave, boot) if modo == "dois" else cada["opus"]
    r.update({k: principal[k] for k in ("Q1", "lider", "empate_com_lider")})
    if len(js) > 1:
        def fora(rp, c):
            f = fams[(rp, c)]
            return [j for j in js if CASA[j] not in f] if len(f) == 1 else js

        r["sem_casa"] = P1.placar(com_votos(molde, vot, fora), chave, boot=boot)
        r["sem_casa"]["confundido"] = modo == "dois"
    r["favorecimento"] = favorecimento(vot, fams, boot)
    r["concordancia"] = concordancia(vot)
    r["palpite"] = {j: palpite(base, j) for j in js}
    if prep["fusao"]:
        rot, falhas = particao_sol(base)
        pm = placar_media([encontro(d, base, rot) for d in finais], chave, boot)
        r["fusao"] = {**concordancia_fusao(base, rot), "falhas_do_sol": falhas, "placar_encontro": pm,
                      "lider_muda": pm["lider"] != r["lider"]}
    else:
        r["fusao"] = {"nao_calculada": "fusão do Sol incompleta"}
    r["lideres"] = {"principal": r["lider"], **{f"só {j}": cada[j]["lider"] for j in js}}
    if "sem_casa" in r:
        r["lideres"]["sem o juiz da casa"] = r["sem_casa"]["lider"]
    if "placar_encontro" in r["fusao"]:
        r["lideres"]["encontro das fusões"] = r["fusao"]["placar_encontro"]["lider"]
    r["lider_muda_entre_juizes"] = len({cada[j]["lider"] for j in js}) > 1
    return r


def relatorio_e5(r: dict, bracos: tuple = ("A", "B", "C", "D", "E", "F")) -> list[str]:
    cols = [("Q1 (E5)", r["Q1"]), ("só Opus (E4)", r["e4"]["Q1"])]
    cols += [(f"só {j.capitalize()}", r["por_juiz"][j]["Q1"]) for j in r["juizes"] if j != "opus"]
    if "sem_casa" in r:
        cols.append(("sem o juiz da casa" + (" (confundido)" if r["sem_casa"]["confundido"] else ""), r["sem_casa"]["Q1"]))
    if "placar_encontro" in r["fusao"]:
        cols.append(("encontro das fusões", r["fusao"]["placar_encontro"]["Q1"]))
    L = ["", f"## T1 por juiz (E5, modo `{r['modo']}`: {', '.join(r['juizes'])})", "",
         "| braço | " + " | ".join(n for n, _ in cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for b in sorted(bracos, key=lambda x: -r["Q1"].get(x, 0)):
        L.append(f"| {b} | " + " | ".join(f"{q.get(b, 0):.2f}" for _, q in cols) + " |")
    L += ["", "- Líderes: " + "; ".join(f"{k} = {v}" for k, v in r["lideres"].items())]
    if r["lider_muda_entre_juizes"]:
        L.append("- **O líder muda de juiz para juiz.**")
    if r["fusao"].get("lider_muda"):
        L.append("- **O líder muda sobre o encontro das fusões.**")
    for j, ms in r["favorecimento"].items():
        L.append(f"- Favorecimento da casa, {j}: " + "; ".join(f"{n} Δ = {m['delta']} (IC 95 % {m['ic95']})"
                                                             for n, m in ms.items()))
    for par, c in r["concordancia"].items():
        L.append(f"- Concordância {par}: V {c['V']}; gravidade {c['gravidade']}")
    for j, p in r["palpite"].items():
        L.append(f"- Palpite de família, {j}: {p['acertos']}/{p['n']} (faltam {p['faltam']})")
    if "fracao" in r["fusao"]:
        L.append(f"- Fusão Opus × Sol: {r['fusao']['concordam']}/{r['fusao']['pares']} pares concordam")
    else:
        L.append(f"- Fusão: {r['fusao']['nao_calculada']}")
    return L + [f"- {n}" for n in r["notas"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["trava"])
    ap.add_argument("--juiz", required=True, choices=["sol", "neon"])
    ap.add_argument("--parte", default="vereditos", choices=["vereditos", "fusao"])
    ap.add_argument("--base", type=Path, default=BASE)
    a = ap.parse_args()
    print(gerar_trava(a.base, a.juiz, a.parte, TRAVAS / f"t1-{a.parte}-{a.juiz}.sha256"))


if __name__ == "__main__":
    main()
