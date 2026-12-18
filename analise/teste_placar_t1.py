"""Teste do placar da T1 com vereditos FICTÍCIOS e respostas calculadas à mão (E1 §5.7: antes de abrir a chave).

Cenário (3 repos, braços A, B, C; C não entregou nada no repo-grande e não tem pacote nos outros):
- repo-grande (3 fósseis): C1 [A,B] V alto · C2 [A] F · C3 [B] V + fóssil F-RG-1 · C4 [B] F no B1 mas fóssil
  F-RG-2 no B2 (contradição → V). Pool = C1 (peso 4). A: 40·0 + 40·1 + 20·0,5 = 50. B: 40·2/3 + 40 + 20 = 86,67.
- repo-pequeno (sem fóssil): D1 [A] incerto · D2 [B] V baixo. A só tem incerto → VPP sai, pool reescala a 100: 0.
  B: 80·1 + 20·1 = 100.
- repo-medio (2 fósseis): E1 [A] F · E2 [B] V + fóssil F-RM-1. Pool vazio → os 40 do pool vão aos fósseis.
  A: 80·0 + 20·0 = 0. B: 80·0,5 + 20·1 = 60.
- Q1: A = 50/3 = 16,67; B = 246,67/3 = 82,22; C = 0.
- Gravidade alegada × juiz (B): a3 crítico × alto (inflado), a4 baixo × médio (subestimado), a5 sem nível (fóssil
  contraditório, fora), c2 baixo × baixo, g1 crítico × crítico → n 4, exatos 2, inflados 1, subestimados 1, dif 0.
  VP de B no repo-grande por nível: alto 1, médio 1, sem nível 1.

Uso: python3 analise/teste_placar_t1.py   (PASSOU / FALHOU; só diretório temporário)
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placar_t1 as P  # noqa: E402

falhas = []


def ok(cond, msg):
    print(("ok   " if cond else "FALHA") + " " + msg)
    if not cond:
        falhas.append(msg)


ALEGADA = {"a1": "alto", "a2": "médio", "a3": "crítico", "a4": "baixo", "a5": "alto", "c1": "alto", "c2": "baixo",
           "f1": "alto", "g1": "crítico"}


def repo(base, nome, achados, clusters):
    d = base / nome
    d.mkdir(parents=True)
    (d / "achados.json").write_text(json.dumps({u: {"pacote": p, "id_no_pacote": u} for u, p in achados.items()}))
    for u, p in achados.items():  # pacote cego com a gravidade alegada
        f = base.parent / "pacotes" / p / "achados.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        ant = json.loads(f.read_text())["achados"] if f.exists() else []
        f.write_text(json.dumps({"achados": ant + [{"id": u, "gravidade": ALEGADA[u]}]}))
    (d / "clusters.json").write_text(json.dumps({c: {"achados": us, "juizes": ["opus"]}
                                                 for c, (us, *_) in clusters.items()}))
    for c, (us, ver, grav, fos) in clusters.items():
        v = d / "verif" / "opus" / c
        v.mkdir(parents=True)
        (v / "resultado-b1.json").write_text(json.dumps({"resposta": {"veredito": ver, "gravidade": grav}}))
        if fos is not None:
            (v / "resultado-b2.json").write_text(json.dumps({"resposta": {"fossil": fos}}))


def main():
    base = Path(tempfile.mkdtemp(prefix="teste-placar-t1-")) / "julg"
    repo(base, "repo-grande", {"a1": "PA", "a2": "PA", "a3": "PB", "a4": "PB", "a5": "PB"},
         {"C1": (["a1", "a3"], "verdadeiro", "alto", ""), "C2": (["a2"], "falso", "nenhuma", ""),
          "C3": (["a4"], "verdadeiro", "médio", "F-RG-1"), "C4": (["a5"], "falso", "nenhuma", "F-RG-2")})
    repo(base, "repo-pequeno", {"c1": "PC", "c2": "PD"},
         {"D1": (["c1"], "incerto", "nenhuma", None), "D2": (["c2"], "verdadeiro", "baixo", None)})
    repo(base, "repo-medio", {"f1": "PF", "g1": "PG"},
         {"E1": (["f1"], "falso", "nenhuma", ""), "E2": (["g1"], "verdadeiro", "crítico", "F-RM-1")})
    chave = {"PA": {"braco": "A", "id": "t1-A-repo-grande"}, "PB": {"braco": "B", "id": "t1-B-repo-grande"},
             "PE": {"braco": "C", "id": "t1-C-repo-grande"},
             "PC": {"braco": "A", "id": "t1-A-repo-pequeno"}, "PD": {"braco": "B", "id": "t1-B-repo-pequeno"},
             "PF": {"braco": "A", "id": "t1-A-repo-medio"}, "PG": {"braco": "B", "id": "t1-B-repo-medio"}}
    dados = P.carregar(base, "opus", pacotes=base.parent / "pacotes")
    r = P.placar(dados, chave, boot=200)
    t = r["tabela"]
    ok(t["A"]["repo-grande"]["nota"] == 50.0, f"A repo-grande = 50 ({t['A']['repo-grande']['nota']})")
    ok(t["B"]["repo-grande"]["nota"] == 86.67, f"B repo-grande = 86,67 ({t['B']['repo-grande']['nota']})")
    ok(r["pool"]["repo-grande"]["contradicoes_fossil"] == 1, "contradição B1 falso × fóssil contada e vira V")
    ok(t["B"]["repo-grande"]["VP"] == 3 and t["B"]["repo-grande"]["FP"] == 0, "B repo-grande: VP 3, FP 0")
    ok(t["A"]["repo-grande"]["VP"] == 1 and t["A"]["repo-grande"]["FP"] == 1 and t["A"]["repo-grande"]["VPP"] == .5,
       "A repo-grande: VP 1, FP 1, VPP 0,5")
    ok(t["A"]["repo-grande"]["unicos"] == 0 and t["B"]["repo-grande"]["unicos"] == 2, "únicos: A 0, B 2 (C3, C4)")
    ok(t["C"]["repo-grande"]["nota"] == 0 and t["C"]["repo-grande"]["brutos"] == 0, "braço sem achado: nota 0")
    ok(t["A"]["repo-pequeno"]["nota"] == 0 and t["A"]["repo-pequeno"]["VPP"] is None, "só incertos: VPP sai, nota 0")
    ok(t["B"]["repo-pequeno"]["nota"] == 100, "B repo-pequeno = 100 (sem fóssil: 80·pool + 20·VPP)")
    ok(t["A"]["repo-medio"]["nota"] == 0 and t["B"]["repo-medio"]["nota"] == 60,
       f"pool vazio: pontos do pool vão aos fósseis (B = {t['B']['repo-medio']['nota']})")
    ok(r["Q1"] == {"B": 82.22, "A": 16.67, "C": 0.0}, f"Q1 {r['Q1']}")
    ok(r["lider"] == "B" and not r["empate_com_lider"]["A"]["empate_tecnico"], "líder B, sem empate com A")
    ok(r["pool"]["repo-grande"]["V_nao_fossil"] == 1 and r["pool"]["repo-medio"]["V_nao_fossil"] == 0,
       "pool: V não fósseis por repo")
    ok(abs(t["B"]["repo-grande"]["sens_fosseis"] - 2 / 3) < 1e-9, "sensibilidade nos fósseis B = 2/3")
    cb = t["B"]["repo-grande"]["calibracao_gravidade"]
    ok((cb["n"], cb["exatos"], cb["inflados"], cb["subestimados"]) == (2, 0, 1, 1), f"calibração B repo-grande {cb}")
    ok(t["B"]["repo-grande"]["VP_por_nivel"] == {"crítico": 0, "alto": 1, "médio": 1, "baixo": 0, "sem_nivel": 1},
       f"VP por nível B repo-grande {t['B']['repo-grande']['VP_por_nivel']}")
    cg = r["calibracao_gravidade"]["B"]
    ok((cg["n"], cg["exatos"], cg["inflados"], cg["subestimados"], cg["dif_media_niveis"]) == (4, 2, 1, 1, 0.0),
       f"calibração B nos três repos {cg}")
    ok(r["calibracao_gravidade"]["A"]["n"] == 1 and r["calibracao_gravidade"]["A"]["exatos"] == 1,
       "calibração A: só a1 (alto × alto); a2, c1 e f1 estão em clusters F/incerto")
    ok(P.kappa_quadratico([(0, 0), (1, 1), (2, 2), (3, 3)]) == 1.0, "kappa: concordância perfeita = 1")
    ok(round(P.kappa_quadratico([(0, 3), (3, 0), (1, 2), (2, 1)]), 3) < 0, "kappa: discordância espelhada < 0")
    try:
        (base / "repo-pequeno" / "verif" / "opus" / "D1" / "resultado-b1.json").unlink()
        P.carregar(base, "opus")
        ok(False, "veredito faltando deveria parar o placar")
    except SystemExit:
        ok(True, "veredito faltando para o placar (sem --parcial)")
    ok(P.carregar(base, "opus", parcial=True)["repo-pequeno"]["sem_veredito"] == 1, "--parcial conta o que falta")
    print("RESULTADO:", "PASSOU" if not falhas else f"FALHOU ({len(falhas)})")
    return 0 if not falhas else 1


if __name__ == "__main__":
    sys.exit(main())
