#!/usr/bin/env python3
"""E5: cadeia do Neon na T1 pela assinatura do agy (autorizada pelo autor em 07/12/2026).

Verificação (retoma do ponto onde parou) → trava dos vereditos → palpite de família. Não lê veredito: decide só por
existência de arquivos (`placar_e5.completo`) e pelo `agy usage`.

Por que um vigia de cota: o executor (`julgar_t1.py`) espera 10 min e tenta de novo, até 10 h, e depois grava
`falha.json`. Isso serve à janela de 5 h, mas a semanal fecha por dias, e cada tentativa contra cota fechada gasta um
pouco da cota (autor, 30/11). Aqui:
  - antes de cada cluster (`--max=1`), `agy usage`: janela de 5 h ou semanal em 0 % → dorme até o reset informado;
  - durante o cluster, a cada 5 min: cota em 0 % e o executor SEM processo filho (dormindo entre tentativas, nenhum
    turno em voo) → encerra o executor. A pasta da tentativa interrompida é refeita do zero na volta (como sempre).
Saída: /srv/triatlo/julgamentos/t1-cadeia-neon.out
"""
import datetime as dt
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "analise"))
import placar_e5 as P  # noqa: E402

BASE = Path("/srv/triatlo/julgamentos/placar")
CMD = ["python3", "juizes/julgar_t1.py", "executar", "--conjunto=placar"]
FOLGA = dt.timedelta(minutes=3)
VIGIA = 300  # s entre leituras da cota com o executor vivo


def log(msg: str):
    print(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} cadeia-neon: {msg}", flush=True)


def uso() -> dict[str, tuple[int | None, dt.datetime | None]]:
    """{"semanal"|"5h": (restante %, reset local)} da família Gemini; vazio se o agy não responder."""
    try:
        out = subprocess.run(["agy", "usage"], capture_output=True, text=True, timeout=90).stdout
    except (subprocess.TimeoutExpired, OSError):
        return {}
    r = {}
    for ln in out.splitlines():
        c = ln.split("\t")
        if len(c) < 4 or not c[0].startswith("Gemini"):
            continue
        chave = "semanal" if c[1].startswith("Weekly") else "5h" if c[1].startswith("Five") else None
        m = re.fullmatch(r"(\d+)%", c[2].strip())
        try:
            quando = dt.datetime.fromisoformat(c[3].strip().replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
        except ValueError:
            quando = None
        if chave:
            r[chave] = (int(m.group(1)) if m else None, quando)
    return r


LIMIAR_SEMANAL = 3  # % mínimo da semanal para abrir um cluster (~0,5 ponto por cluster)
REVER_SEMANAL = dt.timedelta(minutes=60)  # intervalo de 60 minutos (decisão do autor, 08/12)


def zerada(u: dict) -> dt.datetime | None:
    """Horário até o qual dormir, se não há cota para um cluster; senão None. A semanal manda sobre a de 5 h.
    08/12 06h20: a semanal RECUPERA aos poucos (0 % às 05h14, 3 % às 06h20; já vista em 07/12, 94 → 96 % em 2 h
    parada). Dormir até o reset semanal (14/12) desperdiçaria a recuperação: abaixo do limiar, relê a cada hora."""
    pct, quando = u.get("semanal", (None, None))
    if pct is not None and pct < LIMIAR_SEMANAL:
        agora = dt.datetime.now()
        return min(agora + REVER_SEMANAL, (quando + FOLGA) if quando else agora + REVER_SEMANAL)
    pct, quando = u.get("5h", (None, None))
    if pct == 0:
        return (quando or dt.datetime.now() + dt.timedelta(minutes=30)) + FOLGA
    return None


def dormir(ate: dt.datetime):
    while dt.datetime.now() < ate:
        time.sleep(min(600, max(5, (ate - dt.datetime.now()).total_seconds())))


def esperar_cota():
    while (ate := zerada(u := uso())):
        log(f"cota zerada {u}; dorme até {ate:%d/%m %H:%M}")
        dormir(ate)


def tem_filho(pid: int) -> bool:
    return bool(subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.strip())


def um_cluster(etapa: str) -> dt.datetime | None:
    """Roda o executor para UMA sessão nova; encerra-o se a cota zerar enquanto ele dorme entre tentativas e devolve
    o reset a esperar. 07/12 16h17: o `agy usage` lido logo depois do encerramento já não dizia 0 % (oscilação ou
    leitura vazia) e a cadeia reabriu contra a cota fechada; por isso o horário fica o do momento do encerramento."""
    p = subprocess.Popen(CMD + [f"--etapa={etapa}", "--juiz=neon", "--max=1"], cwd=REPO)
    while p.poll() is None:
        try:
            p.wait(timeout=VIGIA)
        except subprocess.TimeoutExpired:
            if (ate := zerada(uso())) and not tem_filho(p.pid):
                log(f"cota zerada com o executor dormindo (PID {p.pid}, sem filho): encerra; dorme até {ate:%d/%m %H:%M}")
                p.terminate()
                p.wait(timeout=60)
                return ate
    return None


def contagem() -> tuple[int, int, int, int]:
    b1, b2 = P.arquivos_vereditos(BASE / "t1", "neon")
    return sum(f.exists() for f in b1), len(b1), sum(f.exists() for f in b2), len(b2)


def main():
    log("início")
    rodadas_sem_avanco = 0
    while not P.completo(BASE / "t1", "neon"):
        antes = contagem()
        esperar_cota()
        if (ate := um_cluster("verificar")):
            dormir(ate)  # encerrado por cota: não conta como rodada sem avanço
            continue
        depois = contagem()
        rodadas_sem_avanco = 0 if depois != antes else rodadas_sem_avanco + 1
        log(f"B1 {depois[0]}/{depois[1]}, B2 {depois[2]}/{depois[3]}")
        if rodadas_sem_avanco >= 5:
            log("5 rodadas sem avanço com cota aberta: PARA (ver julgar.log)")
            return 1
    if (REPO / "analise/travas/t1-vereditos-neon.sha256").exists():
        # 14/12: a trava saiu às 13h34 e foi commitada (6196282); relançado só para o palpite
        log("verificação completa; trava dos vereditos já existe: segue para o palpite")
    else:
        log("verificação completa; trava dos vereditos")
        r = subprocess.run(["python3", "analise/placar_e5.py", "trava", "--juiz", "neon"], cwd=REPO)
        if r.returncode != 0:
            log("trava recusou: PARA")
            return 1
    for _ in range(60):  # 45 sessões; folga para cota e pausas
        esperar_cota()
        if (ate := um_cluster("palpite")):
            dormir(ate)
            continue
        # 14/12: era `if not … < 3`, que o Python lê `not (… < 3)` e parava depois da 1ª sessão
        if subprocess.run(CMD[:2] + ["estado", "--conjunto=placar"], cwd=REPO, capture_output=True,
                          text=True).stdout.count("palpite neon: 15/15") < 3:
            continue
        break
    log("fim")
    return 0


if __name__ == "__main__":
    sys.exit(main())
