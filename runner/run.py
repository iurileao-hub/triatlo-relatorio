"""Runner do Triatlo.

Uso:
  python3 runner/run.py plano                 # gera e mostra o plano sorteado (não executa)
  python3 runner/run.py executar [--piloto]   # executa (retomável: pula o que já concluiu)
  python3 runner/run.py estado                # resumo do andamento

Três raias (uma por provedor), RAIA_PARALELO execuções simultâneas por raia.
Falha de infraestrutura → até 2 repetições com espera; falha do modelo → registrada como está.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from adapters import comando, ler  # noqa: E402
from sandbox import _base, bwrap_args, cli_cmd, integridade_claude  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SRV = Path("/srv/triatlo")
RUNS = SRV / "runs"
FIX_T1 = SRV / "fixtures/t1"
T2_ASSETS = SRV / "assets/t2"
SEMENTE = 20261130
RAIA_PARALELO = 2
TETO = {"t1": 60 * 60, "t2": 60 * 60, "t3": 60 * 60, "revisao": 20 * 60}
REPOS_T1 = ["repo-grande", "repo-medio", "repo-pequeno"]
ESPERA_INFRA = [10 * 60, 30 * 60]  # antes da 1ª e da 2ª repetição

REVISAO = ("Revisão (rodada única). Releia o enunciado da tarefa e examine o que você entregou em `out/`.{extra} "
           "Liste os problemas mais importantes que encontrar e registre essa lista em `out/revisao.md`; "
           "depois corrija-os e salve a versão final nos mesmos arquivos de entrega. Esta é sua única rodada "
           "de revisão. Não há ninguém disponível para responder perguntas.")
REVISAO_T2 = (" A prévia renderizada da sua peça está em `out/previa.png`, exatamente como ela será avaliada;"
              " olhe a imagem.")

PADROES_INFRA = re.compile(
    r"rate.?limit|429|overloaded|529|503|502|quota|usage limit|limit reached|ECONNRESET|ETIMEDOUT|"
    r"network|unauthorized|401|authentication|login|no output produced|ENOTFOUND|socket hang up",
    re.I)

_lock = threading.Lock()
LOG = SRV / "runner.log"


def log(msg: str):
    linha = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    with _lock:
        with open(LOG, "a") as f:
            f.write(linha + "\n")
    print(linha, flush=True)


def sha(p: Path | str) -> str:
    b = Path(p).read_bytes() if isinstance(p, Path) else p.encode()
    return hashlib.sha256(b).hexdigest()


def bracos() -> dict:
    return tomllib.loads((REPO / "bracos.toml").read_text())["braco"]


def plano(piloto: bool = False) -> list[dict]:
    br = bracos()
    itens = []
    if piloto:
        # Piloto descartável: um braço por CLI, T1 no repo menor, T2 e T3 uma vez.
        for b in ("B", "D", "F"):
            itens += [{"tarefa": "t1", "braco": b, "unidade": "repo-pequeno"},
                      {"tarefa": "t2", "braco": b, "unidade": "r1"},
                      {"tarefa": "t3", "braco": b, "unidade": "r1"}]
    else:
        for b in br:
            itens += [{"tarefa": "t1", "braco": b, "unidade": r} for r in REPOS_T1]
            itens += [{"tarefa": t, "braco": b, "unidade": f"r{i}"} for t in ("t2", "t3") for i in (1, 2, 3)]
    so = [a.split("=",1)[1].split(",") for a in sys.argv if a.startswith("--tarefas=")]
    if so:
        itens = [it for it in itens if it["tarefa"] in so[0]]
    rnd = random.Random(SEMENTE + (1 if piloto else 0))
    rnd.shuffle(itens)
    for i, it in enumerate(itens):
        it["ordem"] = i
        it["cli"] = br[it["braco"]]["cli"]
        it["modelo"] = br[it["braco"]]["modelo"]
        it["id"] = f"{'piloto-' if piloto else ''}{it['tarefa']}-{it['braco']}-{it['unidade']}"
    return itens


def versoes() -> dict:
    out = {}
    for cli in ("claude", "codex", "agy"):
        try:
            out[cli] = subprocess.run(cli_cmd(cli) + ["--version"], capture_output=True, text=True,
                                      timeout=60).stdout.strip().splitlines()[-1]
        except Exception as e:  # noqa: BLE001
            out[cli] = f"erro: {e}"
    return out


def preparar(it: dict) -> tuple[Path, Path, list[Path], str]:
    run = RUNS / it["id"]
    work = run / "work"
    if run.exists():
        shutil.rmtree(run)  # tentativa anterior incompleta: recomeça limpa (meta antigo vai ao log)
    (work / "out").mkdir(parents=True)
    ro = []
    prompt = (REPO / "tarefas" / {"t1": "t1-revisao", "t2": "t2-infografico", "t3": "t3-aula"}[it["tarefa"]]
              / "prompt.md").read_text()
    if it["tarefa"] == "t1":
        shutil.copytree(FIX_T1 / it["unidade"] / "src", work / "src", symlinks=True)
        shutil.copy2(REPO / "tarefas/t1-revisao/schema.json", work / "schema.json")
        ro.append(work / "src")
    elif it["tarefa"] == "t2":
        shutil.copytree(T2_ASSETS / "fontes", work / "fontes")
        shutil.copy2(T2_ASSETS / "previa.sh", work / "previa.sh")
        ro.append(work / "fontes")
    return run, work, ro, prompt


def turno(it, run, work, ro, prompt, sessao, rotulo, teto) -> dict:
    pf = run / f"prompt-{rotulo}.md"
    pf.write_text(prompt)
    argv, via_stdin = comando(it["cli"], it["modelo"], it["tarefa"], sessao, pf)
    ini = time.time()
    try:
        p = subprocess.run(bwrap_args(it["cli"], run, work, ro) + argv, input=prompt if via_stdin else None,
                           capture_output=True, text=True, timeout=teto)
        stdout, stderr, code, estourou = p.stdout, p.stderr, p.returncode, False
    except subprocess.TimeoutExpired as e:
        stdout = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
        code, estourou = None, True
    fim = time.time()
    (run / f"saida-{rotulo}.jsonl").write_text(stdout)
    (run / f"stderr-{rotulo}.txt").write_text(stderr)
    r = ler(it["cli"], stdout)
    r.update({"rotulo": rotulo, "inicio": dt.datetime.fromtimestamp(ini).isoformat(),
              "fim": dt.datetime.fromtimestamp(fim).isoformat(), "segundos": round(fim - ini, 1),
              "exit": code, "estourou_teto": estourou, "prompt_sha256": sha(prompt)})
    sem_saida = not stdout.strip() or (r["sessao"] is None and not estourou)
    r["infra"] = bool((code not in (0, None) or sem_saida or r["erro"])
                      and PADROES_INFRA.search(stderr + " " + str(r["erro"])))  # nunca o texto do modelo
    if sem_saida and not r["infra"]:
        r["infra"] = True  # nenhum evento: falha do harness, não do modelo
    return r


def snapshot(work: Path, destino: Path):
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(work / "out", destino, symlinks=True)  # nunca seguir link criado pelo competidor


def executar_item(it: dict, vers: dict):
    run_meta = RUNS / f"{it['id']}.meta.json"
    if run_meta.exists() and json.loads(run_meta.read_text()).get("status") == "concluida":
        return
    tentativas, turnos = [], []
    # 1) Criação: falha de infraestrutura → nova criação do zero (a tentativa falha é arquivada, não apagada).
    for tent in range(3):
        if tent:
            log(f"{it['id']}: falha de infraestrutura na criação; nova tentativa em {ESPERA_INFRA[tent-1]//60} min")
            time.sleep(ESPERA_INFRA[tent - 1])
            velho = RUNS / it["id"]
            if velho.exists():
                velho.rename(RUNS / f"{it['id']}.falha-criacao-{tent}")
        run, work, ro, prompt = preparar(it)
        log(f"{it['id']}: início (criação, tentativa {tent+1})")
        antes = integridade_claude()
        t1 = turno(it, run, work, ro, prompt, None, "criacao", TETO[it["tarefa"]])
        tentativas.append({"turno": "criacao", "tentativa": tent + 1, "infra": t1["infra"], "erro": t1["erro"]})
        if not t1["infra"]:
            break
    turnos.append(t1)
    status = "concluida" if not t1["infra"] else "falha_infra_esgotada"
    # 2) Revisão (T2/T3): só o turno que falhou é repetido, retomando a MESMA sessão (revisão adversarial #15).
    if not t1["infra"] and it["tarefa"] in ("t2", "t3"):
        snapshot(work, run / "v1")
        extra = ""
        if it["tarefa"] == "t2":
            # render DENTRO do sandbox (home vazia, sem rede): a peça não alcança arquivos do host
            subprocess.run(_base(run, work) + ["--unshare-net", str(T2_ASSETS / "render.sh"), str(work),
                           str(work / "out/previa.png")], capture_output=True, timeout=600)
            extra = REVISAO_T2
        if t1["sessao"]:
            for tent in range(3):
                if tent:
                    log(f"{it['id']}: falha de infraestrutura na revisão; repete só a revisão em "
                        f"{ESPERA_INFRA[tent-1]//60} min")
                    time.sleep(ESPERA_INFRA[tent - 1])
                t2 = turno(it, run, work, ro, REVISAO.format(extra=extra), t1["sessao"], f"revisao-{tent+1}",
                           TETO["revisao"])
                tentativas.append({"turno": "revisao", "tentativa": tent + 1, "infra": t2["infra"],
                                   "erro": t2["erro"]})
                if not t2["infra"]:
                    break
            turnos.append(t2)
            if t2["infra"]:
                status = "revisao_falha_infra_esgotada"  # v1 válida; v2 = v1 (registrado)
        else:
            status = "sem_sessao_para_revisao"
        snapshot(work, run / "v2")
    elif not t1["infra"]:
        snapshot(work, run / "final")
    depois = integridade_claude()
    if depois != antes:
        log(f"!!! {it['id']}: ~/.claude mudou em ponto sensível: {sorted(set(depois) ^ set(antes))}")
    meta = {**it, "versoes": vers, "turnos": turnos, "tentativas": tentativas, "status": status,
            "registrado_em": dt.datetime.now().isoformat()}
    run_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    seg = sum(t["segundos"] for t in turnos)
    log(f"{it['id']}: {status} em {seg/60:.1f} min; saída={sum(t['tokens']['saida'] for t in turnos)} tok")


def executar(piloto: bool):
    if not piloto:
        conf = subprocess.run([sys.executable, str(REPO / "runner/manifesto.py"), "conferir"],
                              capture_output=True, text=True)
        log(conf.stdout.strip())
        if conf.returncode:
            log("ABORTADO: material servido difere do manifesto selado")
            sys.exit(1)
    itens = plano(piloto)
    vers = versoes()
    log(f"=== {'PILOTO' if piloto else 'EXECUÇÃO'}: {len(itens)} itens; versões {vers}")
    raias: dict[str, list] = {}
    for it in itens:
        raias.setdefault(it["cli"], []).append(it)

    def raia(cli):
        with ThreadPoolExecutor(RAIA_PARALELO) as ex:
            for f in [ex.submit(checado, it, vers) for it in raias[cli]]:
                f.result()

    def checado(it, vers0):
        v = versoes()
        if v[it["cli"]] != vers0[it["cli"]]:
            log(f"!!! versão de {it['cli']} mudou: {vers0[it['cli']]} → {v[it['cli']]} (registrar desvio)")
        try:
            executar_item(it, v)
        except Exception as e:  # noqa: BLE001
            log(f"{it['id']}: EXCEÇÃO do runner: {e!r}")

    with ThreadPoolExecutor(len(raias)) as ex:
        list(ex.map(raia, raias))
    log("=== fim")


def estado():
    metas = sorted(RUNS.glob("*.meta.json"))
    por = {}
    for m in metas:
        d = json.loads(m.read_text())
        por.setdefault(d["status"], []).append(d["id"])
    for k, v in por.items():
        print(f"{k}: {len(v)}")
    print(f"total registrado: {len(metas)}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "plano"
    if cmd == "plano":
        for it in plano("--piloto" in sys.argv):
            print(it["ordem"], it["id"], it["cli"], it["modelo"])
    elif cmd == "executar":
        executar("--piloto" in sys.argv)
    elif cmd == "estado":
        estado()
