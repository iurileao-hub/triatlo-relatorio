"""Adaptadores: comando de cada CLI e leitura da saída stream-json/jsonl.

Esquema comum de tokens: entrada, entrada_cache (leitura), escrita_cache, saida,
raciocinio (None quando a CLI soma o raciocínio dentro de `saida`, caso do Claude).
"""
from __future__ import annotations

import json
from pathlib import Path

from sandbox import cli_cmd

# Conjunto NATIVO completo do Claude Code menos a web (revisão adversarial do Carbon #04: a lista branca
# anterior tirava Agent/TodoWrite, que Codex e agy mantêm). Igual nas três provas, como nas outras CLIs.
SEM_WEB_CLAUDE = "WebSearch,WebFetch"


def comando(cli: str, modelo: str, tarefa: str, sessao: str | None, prompt_file: Path) -> tuple[list[str], bool]:
    """Devolve (argv, prompt_via_stdin)."""
    base = cli_cmd(cli)
    if cli == "claude":
        a = base + ["-p", "--model", modelo, "--effort", "high", "--output-format", "stream-json",
                    "--verbose", "--strict-mcp-config", "--disallowedTools", SEM_WEB_CLAUDE,
                    "--permission-mode", "bypassPermissions"]
        if sessao:
            a += ["--resume", sessao]
        return a, True
    if cli == "codex":
        comum = ["--json", "--skip-git-repo-check", "-m", modelo, "-c", 'model_reasoning_effort="high"',
                 "--dangerously-bypass-approvals-and-sandbox"]
        a = base + (["exec", "resume", sessao] + comum + ["-"] if sessao else ["exec"] + comum + ["-"])
        return a, True
    if cli == "agy":
        a = base + ["-p", prompt_file.read_text(), "--model", modelo, "--effort", "high",
                    "--output-format", "stream-json"]
        if sessao:
            a += ["--conversation", sessao]
        return a, False
    raise ValueError(cli)


def _linhas(texto: str):
    for ln in texto.splitlines():
        ln = ln.strip()
        if ln.startswith("{"):
            try:
                yield json.loads(ln)
            except json.JSONDecodeError:
                pass


def ler(cli: str, stdout: str) -> dict:
    r = {"sessao": None, "texto_final": "", "ferramentas": {}, "tokens": {
        "entrada": 0, "entrada_cache": 0, "escrita_cache": 0, "saida": 0, "raciocinio": None},
        "custo_informado_usd": None, "modelos_usados": None, "turnos": None, "erro": None}
    t = r["tokens"]

    def ferr(nome):
        r["ferramentas"][nome] = r["ferramentas"].get(nome, 0) + 1

    for ev in _linhas(stdout):
        if cli == "claude":
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                r["sessao"] = ev.get("session_id")
            elif ev.get("type") == "assistant":
                for c in ev.get("message", {}).get("content", []):
                    if c.get("type") == "tool_use":
                        ferr(c.get("name"))
            elif ev.get("type") == "result":
                r["sessao"] = ev.get("session_id") or r["sessao"]
                r["texto_final"] = ev.get("result") or ""
                u = ev.get("usage", {})
                t["entrada"] = u.get("input_tokens", 0)
                t["entrada_cache"] = u.get("cache_read_input_tokens", 0)
                t["escrita_cache"] = u.get("cache_creation_input_tokens", 0)
                t["saida"] = u.get("output_tokens", 0)
                r["custo_informado_usd"] = ev.get("total_cost_usd")
                r["modelos_usados"] = ev.get("modelUsage")
                r["turnos"] = ev.get("num_turns")
                if ev.get("is_error"):
                    r["erro"] = ev.get("result") or ev.get("subtype")
        elif cli == "codex":
            tp = ev.get("type")
            if tp == "thread.started":
                r["sessao"] = ev.get("thread_id")
            elif tp == "item.completed":
                it = ev.get("item", {})
                if it.get("type") == "agent_message":
                    r["texto_final"] = it.get("text", "")
                elif it.get("type") not in ("reasoning",):
                    ferr(it.get("type"))
            elif tp == "turn.completed":
                u = ev.get("usage", {})
                cache = u.get("cached_input_tokens", 0)
                t["entrada"] += u.get("input_tokens", 0) - cache  # input_tokens inclui o cache
                t["entrada_cache"] += cache
                t["escrita_cache"] += u.get("cache_write_input_tokens", 0)
                t["saida"] += u.get("output_tokens", 0)
                t["raciocinio"] = (t["raciocinio"] or 0) + u.get("reasoning_output_tokens", 0)
                r["turnos"] = (r["turnos"] or 0) + 1
            elif tp in ("turn.failed", "error"):
                r["erro"] = json.dumps(ev)[:500]
        elif cli == "agy":
            # Formato medido em 30/11 (agy 1.5.20): {"event": init|step_update|result, ...}.
            # input_tokens NÃO inclui cache_read_tokens; output_tokens JÁ inclui thinking_tokens.
            tp = ev.get("event")
            if tp == "init":
                r["sessao"] = ev.get("conversation_id") or r["sessao"]
                r["ferramentas_disponiveis"] = (ev.get("init") or {}).get("tools")
            elif tp == "step_update":
                su = ev.get("step_update", {})
                if su.get("step_type") == "tool" and su.get("state") == "DONE":
                    ferr(su.get("tool_name"))
            elif tp == "result":
                res = ev.get("result", {})
                r["sessao"] = res.get("conversation_id") or r["sessao"]
                r["texto_final"] = res.get("response") or ""
                u = res.get("usage", {})
                t["entrada"] = u.get("input_tokens", 0)
                t["entrada_cache"] = u.get("cache_read_tokens", 0)
                t["saida"] = u.get("output_tokens", 0)
                t["raciocinio"] = u.get("thinking_tokens")
                r["turnos"] = res.get("num_turns")
                if res.get("status") not in (None, "SUCCESS"):
                    r["erro"] = res.get("status")
    return r
