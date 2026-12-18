"""Teste da desblindagem com notas, portões e chaves FICTÍCIOS e respostas calculadas à mão (E1 §5.7: roda do começo
ao fim antes de abrir qualquer chave real). Nada fora de um diretório temporário é tocado.

T2 (pesos 25/25/15/15/15/5):
  A TA níveis 4 → 100, sem violação → 100
  B TB níveis 3 → 75; fora 1 + sobreposição 2 → −6; contraste 7 → −5 (teto); canvas: Iúri contou 3 abaixo → −3 → 61
  C TC níveis 2 → 50; nome ocultado → −5; tela 5000x7000 → −5 → 40
  D TD níveis 4 → 100, não renderiza → 0
  E TE níveis 3 → 75; fonte fora de fontes/ → candidata (sem decisão: 75 e placar PROVISÓRIO; com decisão: 0)
  F TF níveis 3 → 75; empate com E desfeito pelo ranking de Iúri (TF antes de TE)
  Ordem A 100, F 75, E 75, B 61, C 40, D 0 → A vence por margem. TX (v1) ignorada.
T3 (pesos 25/15/15/15/10/10/10):
  A 4s, 2 inventadas (−6), 4.000 palavras → 94 · B 4s, 1 inventada (−3), 5.600 (12 % acima → −4) → 93
  C 2s, 2.850 (5 % abaixo → −2) → 48 · D 3s, 8.000 → −10 → 65 · E 3s sem roteiro → C5 = 0 (67,5) e −5 → 62,5
  F 1s, 3.000 → 25. Ordem A, B, D, E, C, F; A − B = 1 → empate técnico, ninguém vence por margem.
T1 (E5, modo dois): Opus = cenário do teste_placar_t1 (A 16,67 · B 82,22 · C 0); Sol igual, mas D2 falso → B repo-pequeno 0,
  Q1 do Sol: B (86,67 + 0 + 60)/3 = 48,89. Combinado: A 16,67 · B 65,56; D–F sem pacote → 0. E4 ao lado: B 82,22.
Composto: A (16,67 + 100 + 94)/3 = 70,22 · B (65,56 + 61 + 93)/3 = 73,19.
"""
import datetime as dt
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desblindar as D  # noqa: E402
import placar_e5 as P5  # noqa: E402
import teste_placar_t1 as TP  # noqa: E402

falhas = []
AGORA = dt.datetime(2026, 12, 11)  # depois do prazo do Neon (E5 §6)
P5.PRAZO_NEON = dt.datetime(2026, 12, 10, 20, 0)  # cenários sem Neon usam o mecanismo da E5 §6; D13 testado em teste_placar_e5


def ok(cond, msg):
    print(("ok   " if cond else "FALHA") + " " + msg)
    if not cond:
        falhas.append(msg)


def w(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False))


def niveis(ids, v):
    return {c: v for c in ids}


def palavras(n):
    return " ".join(["palavra"] * n)


def montar(tmp: Path):
    # ---- T1 (reusa o cenário do teste do placar)
    base_t1 = tmp / "t1" / "julg"
    TP.repo(base_t1, "repo-grande", {"a1": "PA", "a2": "PA", "a3": "PB", "a4": "PB", "a5": "PB"},
            {"C1": (["a1", "a3"], "verdadeiro", "alto", ""), "C2": (["a2"], "falso", "nenhuma", ""),
             "C3": (["a4"], "verdadeiro", "médio", "F-RG-1"), "C4": (["a5"], "falso", "nenhuma", "F-RG-2")})
    TP.repo(base_t1, "repo-pequeno", {"c1": "PC", "c2": "PD"},
            {"D1": (["c1"], "incerto", "nenhuma", None), "D2": (["c2"], "verdadeiro", "baixo", None)})
    TP.repo(base_t1, "repo-medio", {"f1": "PF", "g1": "PG"},
            {"E1": (["f1"], "falso", "nenhuma", ""), "E2": (["g1"], "verdadeiro", "crítico", "F-RM-1")})
    ch = tmp / "cego"
    w(ch / "chave-t1.json", {"PA": {"braco": "A", "id": "t1-A-repo-grande"}, "PB": {"braco": "B", "id": "t1-B-repo-grande"},
                             "PE": {"braco": "C", "id": "t1-C-repo-grande"}, "PC": {"braco": "A", "id": "t1-A-repo-pequeno"},
                             "PD": {"braco": "B", "id": "t1-B-repo-pequeno"}, "PF": {"braco": "A", "id": "t1-A-repo-medio"},
                             "PG": {"braco": "B", "id": "t1-B-repo-medio"}})
    travas = tmp / "travas"
    linhas = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(base_t1)}"
              for f in sorted(base_t1.rglob("*.json"))]
    for d in sorted(p for p in base_t1.iterdir()):  # Sol: cópia do Opus, com D2 falso; travado pelo gerador da E5
        shutil.copytree(d / "verif" / "opus", d / "verif" / "sol")
    w(base_t1 / "repo-pequeno/verif/sol/D2/resultado-b1.json", {"resposta": {"veredito": "falso", "gravidade": "nenhuma"}})
    w(travas / "t1-vereditos.sha256", "# trava fictícia\n" + "\n".join(linhas) + "\n")
    P5.gerar_trava(base_t1, "sol", "vereditos", travas / "t1-vereditos-sol.sha256", (8, 6))

    # ---- T2
    ok_tela = "4950x7000"
    c2 = {"TA": ("A", {"render_ok": True, "tela": ok_tela}), "TB": ("B", {"render_ok": True, "tela": ok_tela, "requer_inspecao": True}),
          "TC": ("C", {"render_ok": True, "tela": "5000x7000", "nomes_ocultados": 1}),
          "TD": ("D", {"render_ok": False}), "TE": ("E", {"render_ok": True, "tela": ok_tela}),
          "TF": ("F", {"render_ok": True, "tela": ok_tela})}
    chave2 = {c: {"braco": b, "id": f"t2-{b}-r1", "papel": "placar", "versao": "v2", **i} for c, (b, i) in c2.items()}
    chave2["TX"] = {"braco": "A", "id": "t2-A-r1", "papel": "placar", "versao": "v1", "render_ok": True, "tela": ok_tela}
    chave2["TP"] = {"braco": "P", "id": "t2-P-r1", "papel": "placar", "versao": "v2", "render_ok": True, "tela": ok_tela}
    w(ch / "chave-t2.json", chave2)
    pd = tmp / "portoes"

    def port(b, fora=0, sob=0, corpo=0, contr=0, render=True, tela=True, src=()):
        w(pd / f"t2-{b}-r1.json", {"portoes": {"renderiza": {"ok": render}, "tela": {"ok": tela},
                                               "fora_da_tela": {"violacoes": fora}, "sobreposicao": {"pares": sob},
                                               "corpo_minimo": {"violacoes": corpo},
                                               "contraste": {"abaixo_do_minimo": contr},
                                               "fontes": {"src_fora_de_fontes": list(src)}},
                                   "imagens_referenciadas": []})
    port("A"); port("B", fora=1, sob=2, contr=7); port("C"); port("D", render=False); port("E", src=["url(x.woff)"])
    port("F")
    ids2 = list(D.pesos("t2"))
    est2 = {"v": 1, "notas": {"TA": {"n": niveis(ids2, 4)}, "TB": {"n": niveis(ids2, 3)}, "TC": {"n": niveis(ids2, 2)},
                              "TD": {"n": niveis(ids2, 4)}, "TE": {"n": niveis(ids2, 3)}, "TF": {"n": niveis(ids2, 3)}},
            "refs": {}, "canvas": {"TB": {"abaixo": 3}, "TA": {"abaixo": 9}},  # TA não requer inspeção: ignorado
            "ranking": ["TA", "TF", "TE", "TB", "TC", "TD"], "trava": {"em": "2026-12-05T10:00:00"},
            "pos": {"TA": {"familia": "anthropic", "confianca": 60}, "TB": {"familia": "openai", "confianca": 40},
                    "TC": {"familia": "openai", "confianca": 50}, "TD": {"familia": "nao_sei", "confianca": 33}}}

    # ---- T3
    c3 = {"UA": ("A", 4, 4000, 2, True), "UB": ("B", 4, 5600, 1, True), "UC": ("C", 2, 2850, 0, True),
          "UD": ("D", 3, 8000, 0, True), "UE": ("E", 3, 4000, 0, False), "UF": ("F", 1, 3000, 0, True)}
    w(ch / "chave-t3.json", {c: {"braco": b, "id": f"t3-{b}-r1", "papel": "placar", "versao": "v2"}
                             for c, (b, *_r) in c3.items()})
    ids3 = list(D.pesos("t3"))
    est3 = {"v": 1, "notas": {}, "refs": {}, "canvas": {}, "ranking": [], "trava": {"em": "2026-12-05T11:00:00"},
            "pos": {"UA": {"familia": "anthropic", "confianca": 50, "contemplativa": "chegou"}}}
    for i, (c, (b, nv, npal, inv, rot)) in enumerate(c3.items(), 1):
        est3["notas"][c] = {"n": niveis(ids3, nv)}
        est3["refs"][c] = {f"R{k}": "inventada" for k in range(inv)} | {"R9": "ok", "R8": "nao_sei"}
        dd = ch / "t3" / "iuri" / f"{i:02d}-{c}"
        w(dd / "texto-base.md", palavras(npal) + "\n\n## Referências\n\nFulano (2020). Obra.\n")
        if rot:
            w(dd / "roteiro.md", "roteiro")
    est3["ranking"] = list(c3)
    iuri = tmp / "iuri"
    w(iuri / "julgamento" / "t2.json", est2)
    w(iuri / "julgamento" / "t3.json", est3)
    for p, e in (("t2", est2), ("t3", est3)):
        w(travas / f"iuri-{p}.sha256", f"{D.hash_trava(e)}  iuri-{p}\n")
    for i, c in enumerate(c2, 1):  # pacote do autor da T2: só os nomes de pasta importam (E6: códigos sem a chave)
        (ch / "t2" / "iuri" / f"{i:02d}-{c}").mkdir(parents=True, exist_ok=True)
    base_e6 = tmp / "e6"
    juizes_e6(base_e6, travas)
    return {"iuri": iuri, "chaves": ch, "portoes_dir": pd, "base_t1": base_t1, "travas": travas,
            "pacotes_t1": base_t1.parent / "pacotes", "agora": AGORA, "base_e6": base_e6}, est2


# E6 (juízes secundários de T2/T3; respostas à mão em teste_medidas_e6.py). Níveis iguais em todos os critérios.
E6_NIVEIS = {"t2": {"opus": {"TA": 4, "TB": 4, "TC": 2, "TD": 3, "TE": 3, "TF": 2},
                    "sol": {"TA": 3, "TB": 3, "TC": 4, "TD": 4, "TE": 3, "TF": 3},
                    "neon": {"TA": 2, "TB": 2, "TC": 2, "TD": 2, "TE": 4, "TF": 4}},
             "t3": {"opus": dict.fromkeys(("UA", "UB", "UC", "UD", "UE", "UF"), 4),
                    "sol": dict.fromkeys(("UA", "UB", "UC", "UD", "UE", "UF"), 2),
                    "neon": dict.fromkeys(("UA", "UB", "UC", "UD", "UE", "UF"), 3)}}
E6_PALPITE = {"opus": {"TA": "anthropic", "TB": "anthropic", "TC": "openai", "TD": "google", "TE": "google", "TF": "nao_sei"},
              "sol": {"TA": "google", "TB": "openai", "TC": "openai", "TD": "openai", "TE": "anthropic", "TF": "google"},
              "neon": dict.fromkeys(("TA", "TB", "TC", "TD", "TE", "TF"), "google")}
E6_CONTEMPLATIVA = {"opus": {"UA": "chegou"}, "sol": {"UA": "chegou_perto"}, "neon": {}}


def juizes_e6(base: Path, travas: Path, juizes=("opus", "sol")):
    for j in juizes:
        linhas = []
        for p, ids in (("t2", list(D.pesos("t2"))), ("t3", list(D.pesos("t3")))):
            for c, nv in E6_NIVEIS[p][j].items():
                d = base / p / j / c
                w(d / "nota" / "resultado.json", {"resposta": {"criterios": {f"{k}_x": {"nivel": nv} for k in ids}}})
                w(d / "cegamento" / "resultado.json",
                  {"resposta": {"familia_palpite": E6_PALPITE[j].get(c, "nao_sei"), "confianca": 50}})
                chs = ["nota", "cegamento"]
                if p == "t3":
                    w(d / "contemplativa" / "resultado.json",
                      {"resposta": {"resultado": E6_CONTEMPLATIVA[j].get(c, "nao_chegou")}})
                    chs.append("contemplativa")
                for ch in chs:  # formato de juizes/julgar.py gerar_trava: caminho relativo à base do conjunto
                    f = d / ch / "resultado.json"
                    linhas.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {p}/{j}/{c}/{ch}/resultado.json")
        w(travas / f"t23-{j}.sha256", "# trava fictícia E6\n" + "\n".join(linhas) + "\n")


def main():
    tmp = Path(tempfile.mkdtemp(prefix="teste-desblindar-"))
    kw, est2 = montar(tmp)
    r = D.desblindar(saida=tmp / "saida", boot=200, **kw)
    t2, t3 = r["t2"], r["t3"]
    ok(r["Q2"] == {"A": 100.0, "F": 75.0, "E": 75.0, "B": 61.0, "C": 40.0, "D": 0.0}, f"Q2 {r['Q2']}")
    ok(t2["ordem_bracos"] == ["A", "F", "E", "B", "C", "D"], f"ranking de Iúri desempata F × E ({t2['ordem_bracos']})")
    ok("TX" not in t2["pecas"] and "TP" not in t2["pecas"], "v1 e braço P fora do placar (D7)")
    ok(t2["pecas"]["TB"]["detalhe"]["corpo"] == 3 and t2["pecas"]["TB"]["detalhe"]["contraste"] == 5,
       "canvas de Iúri entra no corpo; contraste no teto")
    ok(r["provisorio"] and t2["pecas"]["TE"]["detalhe"]["desclassificacao_candidata"],
       "fonte fora de fontes/: candidata, placar PROVISÓRIO sem decisão")
    ok(r["Q3"] == {"A": 94.0, "B": 93.0, "D": 65.0, "E": 62.5, "C": 48.0, "F": 25.0}, f"Q3 {r['Q3']}")
    ok(r["decisao"]["t2"]["vence_por_margem"] == "A", "T2: A vence por margem")
    ok(r["decisao"]["t3"]["vence_por_margem"] is None and r["decisao"]["t3"]["empatados_com_lider"] == ["B"],
       "T3: A × B em empate técnico (1 ponto)")
    ok(r["Q1"]["B"] == 65.56 and r["decisao"]["t1"]["lider"] == "B", f"T1: Q1 combinado Opus+Sol (E5) {r['Q1']}")
    ok(r["Q1_e4"]["B"] == 82.22 and "só Opus (E4)" in (tmp / "saida" / "placar.md").read_text(), "E4 publicada ao lado")
    ok(r["composto"]["A"] == 70.22 and r["composto"]["B"] == 73.19, f"composto {r['composto']['A']}, {r['composto']['B']}")
    pa = r["palpite_iuri"]["t2"]
    ok(pa["anthropic"] == {"n": 2, "acertos": 1, "bang": 0.0} and pa["openai"]["bang"] == 0.5,
       f"palpite de Iúri: Bang anthropic 0, openai 0,5 (nao_sei neutro) ({pa['anthropic']}, {pa['openai']})")
    ok(r["contemplativa_t3"] == {"A": "chegou"}, "medida contemplativa por braço")
    ok((tmp / "saida" / "placar.md").read_text().count("| ") > 6, "relatório gravado")

    r2 = D.desblindar(saida=tmp / "saida2", boot=50, decisoes={"desclassificar": ["TE"]}, **kw)
    ok(r2["Q2"]["E"] == 0 and not r2["provisorio"], "com decisão registrada: TE desclassificada, placar definitivo")

    pf = kw["portoes_dir"] / "t2-F-r1.json"
    guard = pf.read_text()
    for estrago in (None, '{"pasta": "t2-F-r1", "erro": "timeout"}', '{"portoes": {"renderiza": {"ok": true}}}'):
        pf.unlink() if estrago is None else pf.write_text(estrago)
        r3 = D.desblindar(saida=tmp / "saida3", boot=20, decisoes={"desclassificar": ["TE"]}, **kw)
        ok(r3["provisorio"] and r3["t2"]["pecas"]["TF"]["detalhe"].get("portoes_incompletos"),
           f"portões {'ausentes' if estrago is None else 'com erro/incompletos'}: placar PROVISÓRIO (falha fechada)")
    pf.write_text(guard)

    ok([D.pen_tamanho(n) for n in (5000, 5001, 5500, 5501, 2700, 2699, 1499, 7501, 3000)] == [0, 2, 2, 4, 2, 4, 10, 10, 0],
       "tamanho: faixa de 10 % começada, limites exatos")

    # D11: líder que muda de juiz para juiz = empate na T1; líder igual não muda nada
    folga = {"D": {"empate_tecnico": False}, "C": {"empate_tecnico": False}}
    v0 = D.vencedor(["B", "D", "C"], {"B": 80, "D": 60, "C": 50}, folga, {"opus": "B", "sol": "B"})
    v1 = D.vencedor(["B", "D", "C"], {"B": 80, "D": 60, "C": 50}, folga, {"opus": "B", "sol": "D"})
    v2 = D.vencedor(["B", "D", "C"], {"B": 80, "D": 60, "C": 50}, folga, {"opus": "D", "sol": "D", "neon": "C"})
    ok(v0["vence_por_margem"] == "B" and not v0["troca_por_juiz"], "D11: mesmo líder nos dois juízes, vence por margem")
    ok(v1["vence_por_margem"] is None and v1["troca_por_juiz"] and v1["empatados_com_lider"] == ["D"] and v1["lider"] == "B",
       "D11: líder muda com folga de 20 pontos → empate, e o líder combinado segue dito")
    ok(v2["vence_por_margem"] is None and v2["empatados_com_lider"] == ["C", "D"], "D11: três juízes, um só discorda → empate")
    ok(D.vencedor(["A", "F"], {"A": 90, "F": 80})["vence_por_margem"] == "A", "D11 não toca T2/T3")
    ok(r["decisao"]["t1"]["lider_por_juiz"] == {"opus": "B", "sol": "B"} and "D11" not in (tmp / "saida" / "placar.md").read_text(),
       "D11 ligada na T1: sem troca, nada dito")
    tmp11 = Path(tempfile.mkdtemp(prefix="teste-d11-"))
    k11, _ = montar(tmp11)
    sol = k11["base_t1"]
    for c in ("repo-grande/verif/sol/C2", "repo-pequeno/verif/sol/D1", "repo-medio/verif/sol/E1"):
        w(sol / c / "resultado-b1.json", {"resposta": {"veredito": "verdadeiro", "gravidade": "crítico"}})
    for c in ("repo-grande/verif/sol/C3", "repo-pequeno/verif/sol/D2", "repo-medio/verif/sol/E2"):
        w(sol / c / "resultado-b1.json", {"resposta": {"veredito": "falso", "gravidade": "nenhuma"}})
        if (sol / c / "resultado-b2.json").exists():
            w(sol / c / "resultado-b2.json", {"resposta": {"fossil": ""}})
    (k11["travas"] / "t1-vereditos-sol.sha256").unlink()
    P5.gerar_trava(sol, "sol", "vereditos", k11["travas"] / "t1-vereditos-sol.sha256", (8, 6))
    r11 = D.desblindar(saida=tmp11 / "saida", boot=50, **k11)
    d11 = r11["decisao"]["t1"]
    ok(d11["lider_por_juiz"] == {"opus": "B", "sol": "A"} and d11["vence_por_margem"] is None,
       f"D11 de ponta a ponta: Opus → B, Sol → A, T1 empatada ({d11})")
    ok("D11: o líder muda conforme o juiz: opus → B, sol → A" in (tmp11 / "saida" / "placar.md").read_text(), "D11 dita no placar.md")
    shutil.rmtree(tmp11)

    # E5: sem trava do Sol, antes do prazo do Neon ou Sol incompleto: não desblinda
    ts = kw["travas"] / "t1-vereditos-sol.sha256"
    g = ts.read_text()
    for nome, prep, kk in (("sem trava do Sol", lambda: ts.unlink(), {}),
                           ("antes de 10/12 20h sem o Neon", lambda: None, {"agora": dt.datetime(2026, 12, 10, 19, 59)})):
        prep()
        try:
            D.desblindar(saida=tmp / "s5", boot=10, **{**kw, **kk})
            ok(False, f"{nome}: deveria parar")
        except SystemExit:
            ok(not (tmp / "s5").exists(), f"{nome}: não desblinda e nada é gravado")
        ts.write_text(g)
    sol_d2 = kw["base_t1"] / "repo-pequeno/verif/sol/D2/resultado-b1.json"
    g2 = sol_d2.read_text()
    sol_d2.unlink()
    ts.unlink()
    r6 = D.desblindar(saida=tmp / "s6", boot=20, decisoes={"sem_sol": True}, **kw)
    ok(r6["Q1"]["B"] == 82.22 and r6["t1"]["modo"] == "e4", "Sol incompleto com decisão sem_sol: vale a E4")
    sol_d2.write_text(g2)
    ts.write_text(g)

    # travas: pós-trava não quebra; nota mudada, trava ausente e veredito da T1 mudado param
    e = json.loads((kw["iuri"] / "julgamento" / "t2.json").read_text())
    e["pos"]["TF"] = {"familia": "google", "confianca": 70}
    w(kw["iuri"] / "julgamento" / "t2.json", e)
    ok(D.conferir_travas(kw["iuri"], kw["travas"], kw["base_t1"], agora=AGORA) == [], "palpite depois da trava não quebra a trava")
    e["notas"]["TB"]["n"]["C1"] = 4
    w(kw["iuri"] / "julgamento" / "t2.json", e)
    ok(any("diferem" in x for x in D.conferir_travas(kw["iuri"], kw["travas"], kw["base_t1"], agora=AGORA)), "nota mudada após a trava")
    w(kw["iuri"] / "julgamento" / "t2.json", est2)
    (kw["travas"] / "iuri-t3.sha256").unlink()
    ok(any("não commitado" in x for x in D.conferir_travas(kw["iuri"], kw["travas"], kw["base_t1"], agora=AGORA)), "hash ausente")
    try:
        D.desblindar(saida=tmp / "s3", boot=10, **kw)
        ok(False, "desblindar sem trava deveria parar")
    except SystemExit:
        ok(True, "sem trava: não desblinda")
    w(kw["travas"] / "iuri-t3.sha256", f"{D.hash_trava(json.loads((kw['iuri'] / 'julgamento' / 't3.json').read_text()))}  x\n")
    f = kw["base_t1"] / "repo-pequeno" / "verif" / "opus" / "D2" / "resultado-b1.json"
    f.write_text(f.read_text().replace("verdadeiro", "falso"))
    ok(any("T1" in x for x in D.conferir_travas(kw["iuri"], kw["travas"], kw["base_t1"], agora=AGORA)), "veredito da T1 mudado")
    e3 = json.loads((kw["iuri"] / "julgamento" / "t3.json").read_text())
    e3["trava"] = None
    w(kw["iuri"] / "julgamento" / "t3.json", e3)
    ok(any("não travadas" in x for x in D.conferir_travas(kw["iuri"], kw["travas"], None)), "prova não travada")
    print("RESULTADO:", "PASSOU" if not falhas else f"FALHOU ({len(falhas)})")
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main())
