"""Retomada depois de cota esgotada (desvios D1 e D2 do protocolo).

Uso:
  python3 runner/retomar.py plano [--cli=codex]      # mostra o que seria retomado e como
  python3 runner/retomar.py executar [--cli=codex]   # retoma
Com o runner principal vivo, só roda com `--cli=X` e só se TODOS os itens de X já tiverem meta (a raia
X do runner principal acabou): nunca há duas raias da mesma CLI ao mesmo tempo.

Regras (D2, decisão de autor 30/11):
- `falha_infra_esgotada` (criação) → a rodada anterior é ARQUIVADA inteira (diretório e meta, prefixo
  `.rN-`) e a criação é refeita do zero pelo próprio `run.executar_item` (mesmas repetições 10/30 min).
- `revisao_falha_infra_esgotada` → repete SÓ a revisão, retomando a MESMA sessão, com o mesmo prompt de
  revisão e sem novo render (idêntico ao que a repetição interna do runner faria). A v2 incompleta é
  arquivada como `v2-incompleta-rN`.
- Item do plano sem meta (runner morto no meio) → diretório parcial arquivado; execução normal.
Nada do material selado muda: este arquivo IMPORTA o runner do manifesto e não está no manifesto.
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import run as R  # noqa: E402
from sandbox import integridade_claude  # noqa: E402


def rodada(item_id: str) -> int:
    """Próximo número de rodada arquivada para este item."""
    n = 1
    while any(R.RUNS.glob(f"{item_id}.r{n}-*")) or (R.RUNS / f"{item_id}.r{n}.meta-falha.json").exists():
        n += 1
    return n


def arquivar_rodada(item_id: str) -> int:
    """Move o diretório, as tentativas arquivadas e o meta da rodada anterior para nomes `.rN-`."""
    n = rodada(item_id)
    for velho in sorted(R.RUNS.glob(f"{item_id}.falha-criacao-*")):
        velho.rename(R.RUNS / f"{item_id}.r{n}-{velho.name.split('.', 1)[1]}")
    d = R.RUNS / item_id
    if d.exists():
        d.rename(R.RUNS / f"{item_id}.r{n}-ultima")
    m = R.RUNS / f"{item_id}.meta.json"
    if m.exists():
        m.rename(R.RUNS / f"{item_id}.r{n}.meta-falha.json")  # fora do glob *.meta.json da análise
    return n


def opcao(nome: str) -> str | None:
    v = [a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{nome}=")]
    return v[0] if v else None


# Em SÉRIE nas raias de cota curta (autor, 01/12 06h42): com a cota acabando no meio, em paralelo morrem
# duas execuções pela metade; em série, no máximo uma por janela.
PARALELO = {"codex": 1, "agy": 1}
EXCLUIDOS_D7 = {"P"}  # D7 (autor, 01/12 10h40): braço-ponte Opus@agy sai do experimento (cota semanal até 08/12)
ESCOPO = R.REPO / "escopo-d5.json"  # D5 (01/12): uma réplica em T2/T3; P com um item por prova


def itens(cli: str | None) -> list[dict]:
    noescopo = None
    if ESCOPO.exists():
        noescopo = {i for v in json.loads(ESCOPO.read_text())["escopo"].values() for i in v}
    return [it for it in R.plano(False) if (cli is None or it["cli"] == cli)
            and (noescopo is None or it["id"] in noescopo)
            and it["braco"] not in EXCLUIDOS_D7]


def turno_vazio(t: dict) -> bool:
    """Turno que o runner aceitou mas em que o modelo não rodou (D3): saída zero (Claude: soma do
    modelUsage). Ex.: agy em cota esgotada devolveu SUCCESS com 0 tokens (30/11 21h00)."""
    mu = t.get("modelos_usados") or {}
    saida = (t["tokens"].get("saida") or 0) or sum(u.get("outputTokens", 0) for u in mu.values())
    return saida == 0


def erro_final(item_id: str, t: dict) -> bool:
    """D4: o evento FINAL do turno é um erro estruturado da CLI (não texto do modelo): Claude
    `result.is_error`; agy `result.status != SUCCESS`; Codex `turn.failed`. Ex.: Claude em limite de gasto
    devolve is_error=true com "You've hit your monthly spend limit" e entrega PARCIAL (01/12 02h)."""
    f = R.RUNS / item_id / f"saida-{t.get('rotulo', 'criacao')}.jsonl"
    if not f.exists():
        return False
    ult = None
    for linha in f.read_text(errors="replace").splitlines():
        try:
            e = json.loads(linha)
        except ValueError:
            continue
        if e.get("type") in ("result", "turn.completed", "turn.failed") or e.get("event") == "result":
            ult = e
    if ult is None:
        return False
    if ult.get("type") == "result":
        return bool(ult.get("is_error"))
    if ult.get("event") == "result":
        return ult["result"].get("status") != "SUCCESS"
    return ult.get("type") == "turn.failed"


def turno_de_arquivos(it: dict) -> dict | None:
    """Reconstrói o turno de criação de uma tentativa interrompida SEM meta (rodada morta no meio): sessão
    e tokens pelo parser do runner; duração = mtime(saida) − mtime(prompt)."""
    from adapters import ler
    run = R.RUNS / it["id"]
    pf, sf = run / "prompt-criacao.md", run / "saida-criacao.jsonl"
    if not (pf.exists() and sf.exists() and (run / "work").exists()):
        return None
    r = ler(it["cli"], sf.read_text(errors="replace"))
    r.update({"rotulo": "criacao", "segundos": round(sf.stat().st_mtime - pf.stat().st_mtime, 1),
              "estourou_teto": False, "infra": True, "reconstruido": True})
    return r


def n_criacao(meta: dict) -> int:
    return meta.get("n_criacao", 1)


def tem_progresso(t: dict) -> bool:
    """Sessão aberta E trabalho feito: tokens de saída OU ferramentas usadas (o Codex interrompido por cota
    encerra com `turn.failed` SEM contagem de tokens, embora tenha trabalhado; 01/12 06h45)."""
    return bool(t.get("sessao")) and (not turno_vazio(t) or sum((t.get("ferramentas") or {}).values()) > 0)


def classificar(cli: str | None = None) -> list[tuple[str, dict]]:
    acoes = []
    for it in itens(cli):
        m = R.RUNS / f"{it['id']}.meta.json"
        if not m.exists():
            if (R.RUNS / it["id"] / "v1").exists():
                # v1 só existe se a criação terminou bem; sem meta = o processo morreu na REVISÃO
                # (01/12 09h20: t3-P-r1 seria lido como `continuar` e reabriria a criação pronta)
                acoes.append(("revisar_sem_meta", it))
                continue
            t = turno_de_arquivos(it)
            acoes.append(("continuar", it) if t and tem_progresso(t) else ("sem_meta", it))
            continue
        meta = json.loads(m.read_text())
        st = meta["status"]
        turnos = meta.get("turnos") or []
        nc = n_criacao(meta)
        ult_cri = turnos[nc - 1] if len(turnos) >= nc else None
        rev = turnos[nc:] if len(turnos) > nc else []
        # Teto estourado é fim VÁLIDO (regra do teto), não D3: o turno morto por timeout não tem evento final
        # e fica com 0 tokens contados. O executor já tratava assim; o classificador não (01/12 09h05,
        # revisão da T2 do Carbon: 20 min, 37 ferramentas, `revisar` no plano).
        cri_ruim = ult_cri is not None and not ult_cri.get("estourou_teto") and (
            st == "falha_infra_esgotada" or turno_vazio(ult_cri) or erro_final(it["id"], ult_cri))
        if meta.get("pausa"):
            acoes.append(("pausado", it))  # marcador de pausa (autor, 30/11 20h59): roda como item novo
        elif cri_ruim and (R.RUNS / it["id"] / "work").exists() and any(tem_progresso(t) for t in turnos[:nc]):
            acoes.append(("continuar", it))  # D6: criação interrompida COM progresso → mesma sessão
        elif st == "falha_infra_esgotada" or cri_ruim:
            acoes.append(("recriar", it))  # D2/D3/D4 sem progresso aproveitável → do zero
        elif st == "revisao_falha_infra_esgotada":
            acoes.append(("revisar", it))
        elif st == "concluida" and rev and not rev[-1].get("estourou_teto") and (
                turno_vazio(rev[-1]) or erro_final(it["id"], rev[-1])):
            acoes.append(("revisar", it))  # D3/D4: revisão vazia ou com erro = infraestrutura
    # --bracos=P (autor, 01/12 09h00): Opus@agy tem cota própria, roda em processo paralelo ao do Carbon;
    # cada processo só enxerga os próprios braços (nunca dois processos sobre o mesmo item).
    if opcao("bracos"):
        acoes = [x for x in acoes if x[1]["braco"] in opcao("bracos").split(",")]
    return acoes


def so_revisao(it: dict):
    run = R.RUNS / it["id"]
    work = run / "work"
    mpath = R.RUNS / f"{it['id']}.meta.json"
    meta = json.loads(mpath.read_text())
    sessao = meta["turnos"][0]["sessao"]
    if not sessao:
        R.log(f"{it['id']}: retomada da revisão impossível (sem sessão); fica como está")
        return
    n = rodada(it["id"])
    (R.RUNS / f"{it['id']}.r{n}.meta-falha.json").write_text(mpath.read_text())  # marca a rodada
    if (run / "v2").exists():
        (run / "v2").rename(run / f"v2-incompleta-r{n}")
    ro = [work / "src"] if it["tarefa"] == "t1" else [work / "fontes"] if it["tarefa"] == "t2" else []
    extra = R.REVISAO_T2 if it["tarefa"] == "t2" else ""
    antes = integridade_claude()
    R.log(f"{it['id']}: retomada (D2) — só a revisão, mesma sessão, rodada {n + 1}")
    import time
    rev, esperou, j = [], 0, 0
    while True:  # D6: revisão interrompida com progresso continua (prompt neutro); sem progresso, reenvia
        j += 1
        usado = sum(t["segundos"] for t in rev)
        t2 = R.turno(it, run, work, ro, R.REVISAO.format(extra=extra) if not rev else CONTINUA, sessao,
                     f"revisao-r{n+1}-{j}", R.TETO["revisao"] - usado)
        meta["tentativas"].append({"turno": "revisao", "rodada": n + 1, "tentativa": j, "infra": ruim(it, t2),
                                   "erro": t2["erro"], "progresso": progresso_retomado(it, t2)})
        if progresso_retomado(it, t2):
            rev.append(t2)
        if not ruim(it, t2) or t2.get("estourou_teto") or esperou >= ESPERA_MAX:
            break
        R.log(f"{it['id']}: revisão interrompida por cota; nova tentativa em {ESPERA_COTA//60} min")
        time.sleep(ESPERA_COTA)
        esperou += ESPERA_COTA
    nc = n_criacao(meta)
    meta["turnos"] = meta["turnos"][:nc] + rev
    ok = bool(rev) and (not ruim(it, rev[-1]) or rev[-1].get("estourou_teto"))
    meta["status"] = "concluida" if ok else "revisao_falha_infra_esgotada"
    R.snapshot(work, run / "v2")
    depois = integridade_claude()
    if depois != antes:
        R.log(f"!!! {it['id']}: ~/.claude mudou em ponto sensível: {sorted(set(depois) ^ set(antes))}")
    meta["retomada_d2"] = {"rodada": n + 1, "em": dt.datetime.now().isoformat()}
    meta["registrado_em"] = dt.datetime.now().isoformat()
    mpath.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    R.log(f"{it['id']}: {meta['status']} (revisão retomada) em {sum(t['segundos'] for t in rev)/60:.1f} min; "
          f"turnos de revisão={len(rev)}")


CONTINUA = ("A execução foi interrompida por um limite de uso da ferramenta, não por algo que você fez. "
            "Continue a tarefa de onde parou: confira o estado atual dos arquivos em `out/` e conclua a entrega "
            "conforme o enunciado. Não há ninguém disponível para responder perguntas.")
ESPERA_COTA = 10 * 60      # entre tentativas enquanto a cota está fechada
ESPERA_MAX = 10 * 3600     # desiste depois disso sem conseguir rodar


def ruim(it: dict, t: dict) -> bool:
    return bool(t["infra"]) or turno_vazio(t) or erro_final(it["id"], t)


def progresso_retomado(it: dict, t: dict) -> bool:
    """Progresso de um turno em sessão RETOMADA (continuação D6 ou revisão): usou ferramenta (é assim que o modelo
    mexe em out/) ou terminou bem. Não dá para usar tokens: agy e Codex informam o ACUMULADO da sessão, e cada
    tentativa contra a cota fechada parecia progresso e comia ~15 s do teto (01/12 10h45, Carbon no repo-grande:
    9 tentativas com 0 ferramentas contadas como turnos). Mesmo viés já corrigido no custo.py em 30/11."""
    return sum((t.get("ferramentas") or {}).values()) > 0 or not ruim(it, t)


def ro_de(it: dict, work: Path) -> list[Path]:
    return [work / "src"] if it["tarefa"] == "t1" else [work / "fontes"] if it["tarefa"] == "t2" else []


def criar_continuando(it: dict, vers: dict, meta: dict | None = None):
    """D6 (autor, 01/12 06h50): interrupção por cota com progresso = PAUSA. A mesma sessão é retomada com
    CONTINUA quando a cota volta; teto da criação = soma dos turnos efetivos. Sem progresso → do zero."""
    import time
    run = R.RUNS / it["id"]
    work = run / "work"
    ro = ro_de(it, work)
    antes = integridade_claude()
    tentativas = list(meta["tentativas"]) if meta else []
    turnos = [t for t in (meta["turnos"][:n_criacao(meta)] if meta else []) if tem_progresso(t)]
    sessao = turnos[-1]["sessao"] if turnos else None
    esperou, k, c = 0, 0, sum(1 for t in turnos if str(t.get("rotulo", "")).startswith("criacao-cont"))
    while True:
        gasto = sum(t["segundos"] for t in turnos)
        if turnos and gasto >= R.TETO[it["tarefa"]]:
            break  # teto da criação atingido: fica como está (regra do teto)
        if not turnos:
            if run.exists():  # tentativa sem progresso: arquiva e recomeça
                k = 1
                while (R.RUNS / f"{it['id']}.falha-criacao-c{k}").exists():
                    k += 1
                run.rename(R.RUNS / f"{it['id']}.falha-criacao-c{k}")
            run, work, ro, prompt = R.preparar(it)
            R.log(f"{it['id']}: início (criação{' após espera' if esperou else ''})")
            t = R.turno(it, run, work, ro, prompt, None, "criacao", R.TETO[it["tarefa"]])
            prog = tem_progresso(t)  # sessão nova: tokens são do turno
        else:
            c += 1
            while (run / f"saida-criacao-cont-{c}.jsonl").exists():  # relançamento não sobrescreve tentativas
                c += 1
            R.log(f"{it['id']}: continuação {c} da criação (mesma sessão; {gasto/60:.1f} min já usados)")
            t = R.turno(it, run, work, ro, CONTINUA, sessao, f"criacao-cont-{c}", R.TETO[it["tarefa"]] - gasto)
            prog = progresso_retomado(it, t)
        tentativas.append({"turno": "criacao", "rotulo": t.get("rotulo"), "infra": ruim(it, t), "erro": t["erro"],
                           "progresso": prog})
        if prog:
            turnos.append(t)
            sessao = t["sessao"]
        if not ruim(it, t) or t.get("estourou_teto"):
            break
        if esperou >= ESPERA_MAX:
            break
        R.log(f"{it['id']}: interrompida por cota ({'com' if prog else 'sem'} progresso); "
              f"nova tentativa em {ESPERA_COTA//60} min")
        time.sleep(ESPERA_COTA)
        esperou += ESPERA_COTA
    nc = len(turnos)
    ok = nc > 0 and (not ruim(it, turnos[-1]) or sum(t["segundos"] for t in turnos) >= R.TETO[it["tarefa"]]
                     or turnos[-1].get("estourou_teto"))
    status = "concluida" if ok else "falha_infra_esgotada"
    if ok and it["tarefa"] in ("t2", "t3"):
        R.snapshot(work, run / "v1")
        extra = ""
        if it["tarefa"] == "t2":
            subprocess.run(R._base(run, work) + ["--unshare-net", str(R.T2_ASSETS / "render.sh"), str(work),
                           str(work / "out/previa.png")], capture_output=True, timeout=600)
            extra = R.REVISAO_T2
        rev, esperou_r, prompt_r, j = [], 0, R.REVISAO.format(extra=extra), 0
        while True:
            j += 1
            usado = sum(t["segundos"] for t in rev)
            t2 = R.turno(it, run, work, ro, prompt_r if not rev else CONTINUA, sessao, f"revisao-{j}",
                         R.TETO["revisao"] - usado)
            tentativas.append({"turno": "revisao", "rotulo": t2.get("rotulo"), "infra": ruim(it, t2),
                               "erro": t2["erro"], "progresso": progresso_retomado(it, t2)})
            if progresso_retomado(it, t2):
                rev.append(t2)
            if not ruim(it, t2) or t2.get("estourou_teto") or esperou_r >= ESPERA_MAX:
                break
            R.log(f"{it['id']}: revisão interrompida por cota; nova tentativa em {ESPERA_COTA//60} min")
            time.sleep(ESPERA_COTA)
            esperou_r += ESPERA_COTA
        if not rev or ruim(it, rev[-1]) and not rev[-1].get("estourou_teto"):
            status = "revisao_falha_infra_esgotada"
        turnos += rev
        R.snapshot(work, run / "v2")
    elif ok:
        R.snapshot(work, run / "final")
    depois = integridade_claude()
    if depois != antes:
        R.log(f"!!! {it['id']}: ~/.claude mudou: {[k for k in set(depois) | set(antes) if depois.get(k) != antes.get(k)]}")
    meta2 = {**it, "versoes": vers, "turnos": turnos, "n_criacao": nc, "tentativas": tentativas, "status": status,
             "continuacoes": max(0, nc - 1) + max(0, len(turnos) - nc - 1),
             "d6": True, "registrado_em": dt.datetime.now().isoformat()}
    (R.RUNS / f"{it['id']}.meta.json").write_text(json.dumps(meta2, ensure_ascii=False, indent=1))
    seg = sum(t["segundos"] for t in turnos)
    R.log(f"{it['id']}: {status} (D6) em {seg/60:.1f} min; turnos={len(turnos)}")


def tratar(acao: str, it: dict, vers: dict):
    try:
        if acao == "revisar_sem_meta":  # meta reconstruído dos arquivos; a revisão segue pelo caminho normal
            mp = R.RUNS / f"{it['id']}.meta.json"
            mp.write_text(json.dumps({**it, "versoes": vers, "turnos": [turno_de_arquivos(it)], "n_criacao": 1,
                                      "tentativas": [], "status": "revisao_falha_infra_esgotada", "d6": True,
                                      "sem_meta": True}, ensure_ascii=False, indent=1))
            R.log(f"{it['id']}: meta reconstruído (v1 pronta, revisão interrompida sem meta)")
            so_revisao(it)
        elif acao == "revisar":
            so_revisao(it)
        elif acao == "continuar":
            mp = R.RUNS / f"{it['id']}.meta.json"
            meta = (json.loads(mp.read_text()) if mp.exists() else
                    {"turnos": [turno_de_arquivos(it)], "tentativas": [], "n_criacao": 1, "sem_meta": True})
            n = rodada(it["id"])
            (R.RUNS / f"{it['id']}.r{n}.meta-falha.json").write_text(json.dumps(meta, ensure_ascii=False))
            R.log(f"{it['id']}: retomada (D6) — continua a criação na mesma sessão")
            criar_continuando(it, vers, meta)
        else:
            if acao == "pausado":
                (R.RUNS / f"{it['id']}.meta.json").unlink()
                R.log(f"{it['id']}: retomada — fim da pausa, criação do zero")
            else:
                n = arquivar_rodada(it["id"])
                R.log(f"{it['id']}: retomada (D2) — criação do zero, rodada {n + 1} ({acao})")
            criar_continuando(it, vers)
    except Exception as e:  # noqa: BLE001
        R.log(f"{it['id']}: EXCEÇÃO da retomada: {e!r}")


def executar():
    cli = opcao("cli")
    vivo = subprocess.run(["pgrep", "-f", "^python3 runner/run.py executar"], capture_output=True, text=True)
    if vivo.stdout.strip():
        if not cli:
            sys.exit(f"runner principal vivo (PID {vivo.stdout.split()}); use --cli=X de uma raia já acabada")
        falta = [it["id"] for it in itens(cli) if not (R.RUNS / f"{it['id']}.meta.json").exists()]
        if falta:
            sys.exit(f"raia {cli} do runner principal ainda em curso ({len(falta)} sem meta: {falta[:4]}…)")
    # Trava por raia: duas retomadas da MESMA CLI nunca; de CLIs diferentes, sim (raias independentes).
    padrao = "^python3 runner/retomar.py executar" + (f" --cli={cli}$" if cli else "")
    outro = subprocess.run(["pgrep", "-f", padrao], capture_output=True, text=True)
    if len(outro.stdout.split()) > 1 or (not cli and len(subprocess.run(
            ["pgrep", "-f", "^python3 runner/retomar.py executar"], capture_output=True, text=True).stdout.split()) > 1):
        sys.exit(f"outra retomada já está rodando (PIDs {outro.stdout.split()})")
    conf = subprocess.run([sys.executable, str(R.REPO / "runner/manifesto.py"), "conferir"],
                          capture_output=True, text=True)
    R.log(conf.stdout.strip())
    if conf.returncode:
        R.log("ABORTADO: material servido difere do manifesto selado")
        sys.exit(1)
    acoes = classificar(cli)
    vers = R.versoes()
    R.log(f"=== RETOMADA (D2){' raia ' + cli if cli else ''}: {len(acoes)} itens; versões {vers}")
    raias: dict[str, list] = {}
    for a, it in acoes:
        raias.setdefault(it["cli"], []).append((a, it))

    def raia(cli):
        # Fase 1: braços do ranking; fase 2: braço-ponte P, só depois de TODA a fase 1 da raia
        # (autor, 30/11 21h24: prioridade às cotas dos modelos proprietários no agy).
        ordem = (opcao("ordem") or "").split(",")  # ex.: --ordem=D,C (autor, 01/12 07h01: Sol antes do Astra)
        chave = lambda x: ordem.index(x[1]["braco"]) if x[1]["braco"] in ordem else len(ordem)  # noqa: E731
        # --provas=t3,t2,t1 (autor, 01/12 09h00: Opus@agy começa pela T3, depois T2); sort estável
        provas = (opcao("provas") or "").split(",")
        cprova = lambda x: provas.index(x[1]["tarefa"]) if x[1]["tarefa"] in provas else len(provas)  # noqa: E731
        for fase in (sorted(sorted([x for x in raias[cli] if x[1]["braco"] != "P"], key=cprova), key=chave),
                     sorted([x for x in raias[cli] if x[1]["braco"] == "P"], key=cprova)):
            with ThreadPoolExecutor(PARALELO.get(cli, R.RAIA_PARALELO)) as ex:
                for f in [ex.submit(tratar, a, it, vers) for a, it in fase]:
                    f.result()

    with ThreadPoolExecutor(max(1, len(raias))) as ex:
        list(ex.map(raia, raias))
    R.log("=== fim da retomada")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plano"
    if cmd == "plano":
        for a, it in classificar(opcao("cli")):
            print(a, it["id"], it["cli"])
    elif cmd == "executar":
        executar()
