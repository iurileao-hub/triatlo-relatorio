"""Teste do placar da E5 com vereditos FICTÍCIOS e respostas calculadas à mão. Só diretório temporário.

Braços A (anthropic), C (openai), E (google). Vereditos (opus / sol / neon); fóssil depois de '+':
- repo-grande (3 fósseis): C1 [A,C] Va/Vb/Vc · C2 [A] Vc/F/Vb · C3 [C] F/Va/I · C4 [E] Vm/F/I ·
  C5 [A] Va+RG1 / F+RG1 / F
- repo-pequeno: D1 [C] Vb/Va/Vm · D2 [E] Vm/Vm/F · D3 [A,C] Va/Va/Va
- repo-medio (2 fósseis): E1 [A] F/F/Vb · E2 [E] Vb+RM1 / Vb+RM2 / Vb
Três juízes: C1 alto (mediana), C2 baixo (dois V: a mais baixa), C3 e C4 incertos (sem maioria), C5 fóssil contra a
  maioria (contradição); E2 sem fóssil (ids diferentes). Notas: repo-grande A 73,33 C 52 E 0; repo-pequeno A 60 C 80 E 40;
  repo-medio A 0 C 0 E 60 → Q1 A 44,44 · C 44 · E 33,33.
Sem a casa (três): repo-grande A 50 C 60 E 0; repo-pequeno 65,71/77,14/42,86; repo-medio 0/0/60 → A 38,57 · C 45,71 · E 34,29.
Só Opus: A 44,44 · C 32,86 · E 42,86. Só Sol: A 28,89 · C 48 · E 32. Média: A 36,67 · C 40,43 · E 37,43.
Sem a casa (dois): repo-grande A 66,67 C 50 E 0 → Q1 A 44,13 · C 42,38 · E 34,29.
Favorecimento do Opus (três): V Δ = 1/3 − 0,2 = 0,133; nível Δ = 2 − 0 = 2. Opus×Sol: V 6/10, AC1 (0,6−0,42)/0,58 = 0,31.
Fusão do Sol: repo-grande junta a1,c1,a2 (Opus só a1,c1); repo-pequeno separa D3. 4 pares, 1 concorda. Encontro (três):
  repo-pequeno A 46,67 C 60 E 33,33 → Q1 A 40 · C 37,33 · E 31,11.
"""
import datetime as dt
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placar_e5 as P  # noqa: E402
import placar_t1 as P1  # noqa: E402

falhas = []
ANTES, DEPOIS = dt.datetime(2026, 12, 9), dt.datetime(2026, 12, 10, 20, 1)
P.PRAZO_NEON = dt.datetime(2026, 12, 10, 20, 0)  # mecanismo da E5 §6; o D13 (sem prazo) tem bloco próprio
G = {"a": "alto", "b": "baixo", "c": "crítico", "m": "médio"}
CENARIO = {
    "repo-grande": ({"a1": "PA", "c1": "PC", "a2": "PA", "c3": "PC", "e4": "PE", "a5": "PA"},
                      {"C1": ["a1", "c1"], "C2": ["a2"], "C3": ["c3"], "C4": ["e4"], "C5": ["a5"]},
                      {"C1": "Va/Vb/Vc", "C2": "Vc/F/Vb", "C3": "F/Va/I", "C4": "Vm/F/I",
                       "C5": "Va+F-RG-1/F+F-RG-1/F"}, [["a1", "c1", "a2"], ["c3"], ["e4"], ["a5"]]),
    "repo-pequeno": ({"h1": "QC", "h2": "QE", "h3": "QA", "h4": "QC"}, {"D1": ["h1"], "D2": ["h2"], "D3": ["h3", "h4"]},
                 {"D1": "Vb/Va/Vm", "D2": "Vm/Vm/F", "D3": "Va/Va/Va"}, [["h3", "h4"], ["h1"], ["h2"]]),
    "repo-medio": ({"f1": "RA", "g1": "RE"}, {"E1": ["f1"], "E2": ["g1"]},
                     {"E1": "F/F/Vb", "E2": "Vb+F-RM-1/Vb+F-RM-2/Vb"}, [["f1"], ["g1"]])}
CHAVE = {f"{p}{b}": {"braco": b, "id": f"t1-{b}-{r}"} for p, r in (("P", "repo-grande"), ("Q", "repo-pequeno"),
                                                                  ("R", "repo-medio")) for b in "ACE"}


def ok(cond, msg):
    print(("ok   " if cond else "FALHA") + " " + msg)
    if not cond:
        falhas.append(msg)


def w(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False))


def voto(base, juiz, repo, cid, s, quando="2026-12-08T12:00:00"):
    ver, _, fos = s.partition("+")
    v = {"V": "verdadeiro", "F": "falso", "I": "incerto"}[ver[0]]
    d = base / repo / "verif" / juiz / cid
    w(d / "resultado-b1.json", {"registrado_em": quando, "resposta": {
        "veredito": v, "gravidade": G[ver[1]] if ver[0] == "V" else "nenhuma"}})
    if repo != "repo-pequeno":
        w(d / "resultado-b2.json", {"registrado_em": quando, "resposta": {"fossil": fos}})


def montar(base, juizes=("opus", "sol", "neon"), fusao=True):
    for repo, (achs, cls, vs, pgs) in CENARIO.items():
        w(base / repo / "achados.json", {u: {"pacote": p, "id_no_pacote": u} for u, p in achs.items()})
        w(base / repo / "clusters.json", {c: {"achados": us, "juizes": ["opus"]} for c, us in cls.items()})
        w(base / repo / "pregrupos.json", {f"G{n:03d}": us for n, us in enumerate(pgs, 1)})
        for c, s in vs.items():
            for j, x in zip(("opus", "sol", "neon"), s.split("/")):
                if j in juizes:
                    voto(base, j, repo, c, x)
    if fusao:
        for repo, part in (("repo-grande", [["a1", "c1", "a2"]]), ("repo-pequeno", [["h3"], ["h4"]])):
            w(base / repo / "fusao" / "sol" / "G001" / "resultado-fusao.json",
              {"resposta": {"clusters": [{"achados": c} for c in part]}})
    return base


def trava_opus(base, travas):
    b1, b2 = P.arquivos_vereditos(base, "opus")
    travas.mkdir(parents=True, exist_ok=True)
    (travas / "t1-vereditos.sha256").write_text("# x\n" + "".join(f"{P._sha(f)}  {f.relative_to(base)}\n" for f in b1 + b2))


def travar(base, travas, juizes=("sol", "neon"), fusao=True):
    trava_opus(base, travas)
    for j in juizes:
        P.gerar_trava(base, j, "vereditos", travas / f"t1-vereditos-{j}.sha256", (10, 7))
    if fusao:
        P.gerar_trava(base, "sol", "fusao", travas / "t1-fusao-sol.sha256", 2)


def recusa(f, msg):
    try:
        f()
        ok(False, msg)
    except SystemExit:
        ok(True, msg)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="teste-placar-e5-"))
    b, t = montar(tmp / "a"), tmp / "ta"
    travar(b, t)
    er, prep = P.preparar(b, t, agora=ANTES)
    ok(er == [] and prep["modo"] == "tres" and prep["fusao"], f"três completos e travados: modo tres ({er})")
    r = P.placar_e5(b, CHAVE, prep, boot=100)
    ok(r["Q1"] == {"A": 44.44, "C": 44.0, "E": 33.33} and r["lider"] == "A", f"Q1 de três juízes {r['Q1']}")
    tb, pl = r["combinado"]["tabela"], r["combinado"]["pool"]
    ok([tb[x]["repo-grande"]["nota"] for x in "ACE"] == [73.33, 52.0, 0.0], "repo-grande 73,33 / 52 / 0")
    ok(pl["repo-grande"]["V_nao_fossil_ponderado"] == 5 and pl["repo-grande"]["incertos"] == 2,
       "mediana (C1 alto) e mais baixa (C2 baixo); sem maioria = incerto")
    ok(pl["repo-grande"]["contradicoes_fossil"] == 1 and pl["repo-grande"]["fosseis_achados"] == ["F-RG-1"]
       and tb["A"]["repo-grande"]["VP_por_nivel"]["sem_nivel"] == 1, "fóssil por dois juízes contra a maioria: V sem nível")
    ok(pl["repo-medio"]["fosseis_achados"] == [], "fóssil: dois juízes em ids DIFERENTES não casam")
    ok(r["e4"]["Q1"] == {"A": 44.44, "E": 42.86, "C": 32.86}, f"E4 ao lado {r['e4']['Q1']}")
    ok(r["por_juiz"]["sol"]["Q1"] == {"C": 48.0, "E": 32.0, "A": 28.89}, f"só Sol {r['por_juiz']['sol']['Q1']}")
    ok(r["lider_muda_entre_juizes"] and r["lideres"]["só opus"] == "A" and r["lideres"]["só sol"] == "C", "líder muda: dito")
    ok(r["sem_casa"]["Q1"] == {"C": 45.71, "A": 38.57, "E": 34.29} and not r["sem_casa"]["confundido"],
       f"sem o juiz da casa {r['sem_casa']['Q1']}")
    fo = r["favorecimento"]["opus"]
    ok((fo["V"]["delta"], fo["nivel"]["delta"], fo["V"]["n_casa"], fo["V"]["n_fora"]) == (.133, 2.0, 3, 5),
       f"favorecimento do Opus {fo}")
    ok(fo["V"]["ic95"][0] <= .133 <= fo["V"]["ic95"][1], "IC do favorecimento contém o ponto")
    c = r["concordancia"]["opus×sol"]
    ok(c["V"] == {"n": 10, "taxa": .6, "ac1": .31} and c["gravidade"]["n"] == 5, f"AC1 e kappa só em V×V {c}")
    f = r["fusao"]
    ok((f["pares"], f["concordam"], f["so_opus_junta"], f["so_sol_junta"], f["fracao"]) == (4, 1, 1, 2, .25),
       "fusão: 1 de 4 pares concorda")
    ok(f["placar_encontro"]["Q1"] == {"A": 40.0, "C": 37.33, "E": 31.11} and not f["lider_muda"],
       f"encontro das partições {f['placar_encontro']['Q1']}")
    md = "\n".join(P.relatorio_e5(r, ("A", "C", "E")))
    ok("só Opus (E4)" in md and "muda de juiz para juiz" in md and "44.44" in md, "relatório traz E4 ao lado e o aviso")
    d1 = P1.carregar(b, "opus")
    pm, p1 = P.placar_media([d1], CHAVE, 100), P1.placar(d1, CHAVE, 100)
    ok(all(pm[k] == p1[k] for k in ("Q1", "lider", "empate_com_lider")), "média de um juiz só = placar_t1 (mesmo bootstrap)")
    ok(P.combinar_votos([("V", "alto", None)] * 2 + [("F", None, None)]) == ("V", "alto", None, False), "maioria 2 a 1")

    # dois juízes
    b2, t2 = montar(tmp / "b", ("opus", "sol")), tmp / "tb"
    travar(b2, t2, ("sol",))
    er, _ = P.preparar(b2, t2, agora=ANTES)
    ok(any("10/12" in e for e in er), "Neon ausente antes do prazo: recusa")
    er, prep = P.preparar(b2, t2, agora=DEPOIS)
    ok(er == [] and prep["modo"] == "dois", "Neon ausente depois do prazo: modo dois")
    r2 = P.placar_e5(b2, CHAVE, prep, boot=100)
    ok(r2["Q1"] == {"C": 40.43, "E": 37.43, "A": 36.67} and r2["lider"] == "C", f"média dos Q1 {r2['Q1']}")
    ok(r2["sem_casa"]["Q1"] == {"A": 44.13, "C": 42.38, "E": 34.29} and r2["sem_casa"]["confundido"],
       f"sem a casa, dois juízes {r2['sem_casa']['Q1']}")
    sh = b2 / "repo-pequeno" / "verif" / "neon" / "D1"
    w(sh / "resultado-b1.json", {"resposta": {}})
    ok(P.preparar(b2, t2, agora=DEPOIS)[1]["modo"] == "dois", "Neon parcial depois do prazo: ignorado")
    shutil.rmtree(b2 / "repo-pequeno" / "verif" / "neon")

    # fóssil único de um só juiz nos modos e fusão pendente / com falha
    (b2 / "repo-pequeno/fusao/sol/G001/resultado-fusao.json").unlink()
    ok(any("fusão do Sol" in e for e in P.preparar(b2, t2, agora=DEPOIS)[0]), "trava de fusão com fusão incompleta: para")
    (t2 / "t1-fusao-sol.sha256").unlink()
    er, prep = P.preparar(b2, t2, agora=DEPOIS)
    ok(er == [] and not prep["fusao"] and "nao_calculada" in P.placar_e5(b2, CHAVE, prep, boot=20)["fusao"],
       "fusão incompleta: sensibilidade não calculada, placar segue")
    w(b2 / "repo-pequeno/fusao/sol/G001/falha.json", {})
    rot, nf = P.particao_sol(b2)
    ok(nf == 1 and rot["repo-pequeno"]["h3"] != rot["repo-pequeno"]["h4"], "fusão com falha do Sol = separado e contada")
    ok(any("fusão do Sol" in e for e in P.preparar(b2, t2, agora=DEPOIS)[0]), "fusão completa sem trava: para")

    # travas: falha fechada
    b3, t3 = montar(tmp / "c", fusao=False), tmp / "tc"
    travar(b3, t3, fusao=False)
    guard = (t3 / "t1-vereditos-sol.sha256").read_text()
    for nome, txt in (("ausente", None), ("truncada", "\n".join(guard.splitlines()[:-1]) + "\n"),
                      ("vazia", "# nada\n")):
        (t3 / "t1-vereditos-sol.sha256").unlink(missing_ok=True)
        if txt:
            (t3 / "t1-vereditos-sol.sha256").write_text(txt)
        ok(any("sol" in e for e in P.preparar(b3, t3, agora=ANTES)[0]), f"trava do Sol {nome}: para")
    (t3 / "t1-vereditos-sol.sha256").write_text(guard)
    (t3 / "t1-vereditos-neon.sha256").rename(t3 / "n")
    ok(any("neon" in e for e in P.preparar(b3, t3, agora=ANTES)[0]), "Neon completo sem trava: para")
    (t3 / "n").rename(t3 / "t1-vereditos-neon.sha256")
    ok(P.preparar(b3, t3, agora=ANTES)[0] == [], "travas repostas: segue")
    voto(b3, "sol", "repo-pequeno", "D1", "F")
    ok(any("não confere" in e for e in P.preparar(b3, t3, agora=ANTES)[0]), "veredito do Sol mudado: para")
    voto(b3, "sol", "repo-pequeno", "D1", "Va")
    ok(any("sem_sol" in e for e in P.preparar(b3, t3, True, ANTES)[0]), "sem_sol com o Sol completo: contraditório, para")
    (b3 / "repo-pequeno/verif/sol/D1/resultado-b1.json").unlink()
    ok(any("incompletos" in e for e in P.preparar(b3, t3, agora=ANTES)[0]), "trava do Sol com vereditos incompletos: para")
    (t3 / "t1-vereditos-sol.sha256").unlink()
    ok(any("sem_sol" in e for e in P.preparar(b3, t3, agora=DEPOIS)[0]), "Sol incompleto sem decisão: para")
    er, prep = P.preparar(b3, t3, True, DEPOIS)
    ok(er == [] and prep["modo"] == "e4" and P.placar_e5(b3, CHAVE, prep, boot=20)["Q1"]["E"] == 42.86,
       "Sol incompleto com decisão sem_sol: vale a E4")

    b4, t4 = montar(tmp / "d", fusao=False), tmp / "td"
    voto(b4, "neon", "repo-pequeno", "D1", "Vm", "2026-12-10T20:30:00")
    travar(b4, t4, fusao=False)
    er, prep = P.preparar(b4, t4, agora=DEPOIS)
    ok(er == [] and prep["modo"] == "dois" and prep["notas"], "Neon terminado depois do prazo: fora do placar, com nota")

    # D13 (08/12): sem prazo
    P.PRAZO_NEON = None
    er, _ = P.preparar(b2, t2, agora=dt.datetime(2027, 6, 1))
    ok(any("D13" in e for e in er), "D13: Neon ausente, mesmo muito depois de 10/12: recusa")
    w(sh / "resultado-b1.json", {"resposta": {}})
    er, _ = P.preparar(b2, t2, agora=dt.datetime(2027, 6, 1))
    ok(any("D13" in e for e in er), "D13: Neon parcial: recusa")
    shutil.rmtree(b2 / "repo-pequeno" / "verif" / "neon")
    er, prep = P.preparar(b4, t4, agora=DEPOIS)
    ok(er == [] and prep["modo"] == "tres" and not prep["notas"], "D13: Neon terminado depois de 10/12 conta (modo três)")
    P.PRAZO_NEON = dt.datetime(2026, 12, 10, 20, 0)

    # gerador de trava
    b5, t5 = montar(tmp / "e", fusao=False), tmp / "te"
    recusa(lambda: P.gerar_trava(b5, "sol", "vereditos", t5 / "x"), "gerador: contagem diferente de 268/187 recusa")
    recusa(lambda: P.gerar_trava(b5, "sol", "fusao", t5 / "x", 2), "gerador: fusão incompleta recusa")
    (b5 / "repo-medio/verif/sol/E2/resultado-b2.json").unlink()
    recusa(lambda: P.gerar_trava(b5, "sol", "vereditos", t5 / "x", (10, 7)), "gerador: B2 faltando recusa")
    voto(b5, "sol", "repo-medio", "E2", "Vb")
    P.gerar_trava(b5, "sol", "vereditos", t5 / "x", (10, 7))
    txt = (t5 / "x").read_text()
    ok("verdadeiro" not in txt and "gravidade" not in txt and "repo-pequeno/clusters.json" in txt, "gerador: só hashes")
    recusa(lambda: P.gerar_trava(b5, "sol", "vereditos", t5 / "x", (10, 7)), "gerador: não sobrescreve trava")
    print("RESULTADO:", "PASSOU" if not falhas else f"FALHOU ({len(falhas)})")
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main())
