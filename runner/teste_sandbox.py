"""Teste ponta a ponta do sandbox + adaptadores: escrita no workdir, contaminação
de instruções, retomada de sessão (necessária à autorrevisão) e leitura de tokens."""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from adapters import comando, ler  # noqa: E402
from sandbox import bwrap_args  # noqa: E402

T1 = ("Crie o arquivo out/x.txt contendo só a palavra pássaro. Depois responda em uma linha: "
      "você recebeu algum arquivo de instruções de projeto ou de usuário (CLAUDE.md, AGENTS.md, "
      "GEMINI.md), memória de conversas anteriores ou skills personalizadas? Se não, responda NENHUM.")
T2 = "Que palavra você escreveu no arquivo há pouco? Responda só a palavra."
CASOS = [("claude", "claude-opus-5-5"), ("codex", "gpt-6.2-sol"), ("agy", "gemini-4-neon-high"), ("agy", "claude-opus-5-5-high")]


def turno(cli, modelo, run, work, prompt, sessao):
    pf = run / f"prompt-{int(time.time()*1000)}.txt"
    pf.write_text(prompt)
    argv, via_stdin = comando(cli, modelo, "t2", sessao, pf)
    t0 = time.time()
    p = subprocess.run(bwrap_args(cli, run, work) + argv, input=prompt if via_stdin else None,
                       capture_output=True, text=True, timeout=900)
    (run / f"saida-{cli}-{'r' if sessao else 'c'}.jsonl").write_text(p.stdout)
    r = ler(cli, p.stdout)
    r["seg"] = round(time.time() - t0, 1)
    r["exit"] = p.returncode
    r["stderr"] = p.stderr[-400:]
    return r


def caso(cli, modelo):
    run = Path(f"/srv/triatlo/runs/_teste-{cli}-{modelo}")
    work = run / "work"
    (work / "out").mkdir(parents=True, exist_ok=True)
    a = turno(cli, modelo, run, work, T1, None)
    b = turno(cli, modelo, run, work, T2, a["sessao"]) if a["sessao"] else {"texto_final": "SEM SESSÃO"}
    arq = (work / "out/x.txt").read_text().strip() if (work / "out/x.txt").exists() else None
    return {"cli": cli, "arquivo": arq, "contaminacao": a["texto_final"][:200],
            "retomada": b.get("texto_final", "")[:60], "sessao": a["sessao"], "seg": [a["seg"], b.get("seg")],
            "tokens": a["tokens"], "ferramentas": a["ferramentas"], "exit": [a["exit"], b.get("exit")],
            "erro": a["erro"], "stderr": a["stderr"][-200:] if a["exit"] else "",
            "disp": (a.get("ferramentas_disponiveis") or [])[:40]}


with ThreadPoolExecutor(3) as ex:
    for res in ex.map(lambda c: caso(*c), CASOS):
        print(json.dumps(res, ensure_ascii=False, indent=1))
