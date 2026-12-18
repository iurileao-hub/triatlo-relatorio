"""Sandbox bwrap dos competidores do Triatlo.

Dentro do sandbox:
- /home/ubuntu é um tmpfs vazio (protocolo, memória, transcripts, dados: invisíveis);
- /tmp e /run/user/1001 são próprios (scratchpad, sockets do tmux: invisíveis);
- /srv/triatlo mostra só assets (só leitura) e a pasta da PRÓPRIA execução;
- PID namespace próprio (não vê processos nem argv de outras execuções).
Voltam para dentro só os binários das CLIs (só leitura) e a configuração mínima
com credencial de cada uma (ver _claude/_codex/_agy).

Credenciais:
- Claude: monta o ~/.claude REAL (rw) e mascara o resto. Motivo: o token de
  acesso vence esta noite e a renovação precisa gravar no arquivo real (cópia
  renovada poderia invalidar o login do autor).
- Codex e agy: cópia por execução (o Codex renovou em 27/11 e só renova de novo
  dias depois; o refresh token do Google não gira).
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

HOME = Path("/home/ubuntu")
SRV = Path("/srv/triatlo")
ASSETS = SRV / "assets"
CLAUDE_BIN = (HOME / ".local/bin/claude").resolve()  # versão vigente, resolvida a cada importação
NODE_BIN = Path(shutil.which("codex") or HOME / ".nvm/versions/node/v24.22.3/bin/codex").parent
AGY_BIN = HOME / ".local/bin/agy"

# Partes do ~/.claude que podem contaminar (instruções, memória, histórico, plugins).
CLAUDE_MASK_DIRS = [
    "skills", "commands", "plugins", "sessions", "file-history", "paste-cache",
    "uploads", "backups", "downloads", "shell-snapshots", "session-env", "jobs",
    "daemon", "channels", "bridge-spawn", "feedback", "security", "telemetry",
    "ide", "state", "cache", "todos", "agents", "output-styles", "rules", "hooks",
]
CLAUDE_MASK_FILES = ["history.jsonl", "daemon.log", "settings.local.json", "CLAUDE.md"]  # CLAUDE.md: vazio no host, só para virar ponto de montagem

AGY_SETTINGS = {
    "permissions": {
        "allow": ["read_file(*)", "write_file(*)", "command(*)"],
        "deny": ["read_url(*)", "execute_url(*)", "download_url(*)", "mcp(*)",
                 "search_web(*)", "web_search(*)", "generate_image(*)"],
    },
    "disableSlashCommands": True,
    # As regras de permissão NÃO cobrem busca nem imagem (medido no pré-voo de 30/11: Carbon buscou e gerou imagem).
    "disabledTools": ["search_web", "read_url_content", "generate_image", "open_browser_url", "browser_subagent",
                      "read_browser_page", "execute_browser_javascript", "capture_browser_screenshot",
                      "click_browser_pixel", "call_mcp_tool", "search_marketplace", "schedule"],
    # O terminal do agy tentava montar o próprio sandbox dentro do bwrap → EPERM intermitente.
    "enableTerminalSandbox": False,
}


def _base(run_dir: Path, work_dir: Path) -> list[str]:
    a = [
        "bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
        "--tmpfs", "/tmp", "--tmpfs", "/run/user",  # /run/user/1001 só existe com sessão aberta: mascarar o pai
        "--tmpfs", str(HOME), "--tmpfs", str(SRV),
        "--ro-bind", str(ASSETS), str(ASSETS),
        # Só work/ e state/ ficam visíveis: snapshots (v1/v2), logs e prompts arquivados ficam fora do alcance
        # do competidor (revisão adversarial #3, 30/11).
        "--bind", str(work_dir), str(work_dir),
        "--unshare-pid", "--die-with-parent",
        "--setenv", "HOME", str(HOME),
        "--setenv", "PATH", f"{NODE_BIN}:/usr/local/bin:/usr/bin:/bin",
        "--setenv", "LANG", "C.UTF-8",
        "--chdir", str(work_dir),
    ]
    for v in ("TERM", "COLORTERM", "SSH_AUTH_SOCK", "TMUX", "CLAUDECODE"):
        a += ["--unsetenv", v]
    return a


# Pontos do ~/.claude real em que uma escrita contaminaria o Claude Code de Iúri ou execuções seguintes.
CLAUDE_SENSIVEIS = ["CLAUDE.md", "agents", "rules", "output-styles", "commands", "skills", "plugins",
                    "settings.json", "settings.local.json", "hooks", ".credentials.json"]


def integridade_claude() -> dict:
    """Assinatura dos pontos sensíveis do ~/.claude real (existência + mtime + tamanho)."""
    real = HOME / ".claude"
    out = {}
    for n in CLAUDE_SENSIVEIS:
        p = real / n
        if p.exists():
            st = p.stat()
            out[n] = (p.is_dir(), int(st.st_mtime) if n != ".credentials.json" else 0,
                      st.st_size if p.is_file() and n != ".credentials.json" else 0)
    return out


def _claude(state: Path) -> list[str]:
    real = HOME / ".claude"
    for d in ("agents", "rules", "output-styles", "hooks"):  # vazias: só existem para serem mascaradas
        (real / d).mkdir(exist_ok=True)
    (state / "claude-projects").mkdir(parents=True, exist_ok=True)
    empty = state / "vazio.json"
    empty.write_text("{}\n")
    a = ["--ro-bind", str(HOME / ".local/share/claude"), str(HOME / ".local/share/claude"),
         "--bind", str(real), str(real),
         "--bind", str(state / "claude-projects"), str(real / "projects"),
         "--ro-bind", str(empty), str(real / "settings.json"),
         "--setenv", "DISABLE_AUTOUPDATER", "1",
         # skills sincronizadas da conta claude.ai do autor entravam no contexto
         # (pré-voo final, 30/11); ficam só as skills nativas do Claude Code, como o agy fica com as dele
         "--setenv", "CLAUDE_CODE_DISABLE_POLICY_SKILLS", "1"]
    for d in CLAUDE_MASK_DIRS:
        if (real / d).is_dir():
            a += ["--tmpfs", str(real / d)]
    for f in CLAUDE_MASK_FILES:
        if (real / f).exists():
            a += ["--ro-bind", "/dev/null", str(real / f)]
    for f in real.glob("settings.json.bak*"):
        a += ["--ro-bind", "/dev/null", str(f)]
    # CLAUDE.md do usuário: arquivo vazio no host, montado só-leitura sobre /dev/null (prevenção, não só detecção).
    return a


def _codex(state: Path) -> list[str]:
    ch = state / "codex-home"
    ch.mkdir(parents=True, exist_ok=True)
    for f in ("auth.json", "models_cache.json", "installation_id"):
        src = HOME / ".codex" / f
        if src.exists():
            shutil.copy2(src, ch / f)
    os.chmod(ch / "auth.json", 0o600)
    # Triatlo: config mínima. Sem busca na web (ligada por padrão nesta versão — medido no pré-voo de 30/11)
    # e sem gerador de imagem; sem MCP, memória, skills, plugins.
    (ch / "config.toml").write_text(
        'web_search = "disabled"\n\n[features]\nimage_generation = false\napps = false\nplugins = false\n'
        'remote_plugin = false\nin_app_browser = false\nskill_search = false\n')  # apps = 2ª porta da web (codex_apps)
    return ["--ro-bind", str(HOME / ".nvm"), str(HOME / ".nvm"),
            "--setenv", "CODEX_HOME", str(ch)]


def _agy(state: Path) -> list[str]:
    g = state / "agy-home"
    cli = g / ".gemini/antigravity-cli"
    cli.mkdir(parents=True, exist_ok=True)
    real = HOME / ".gemini/antigravity-cli"
    for f in ("antigravity-oauth-token", "installation_id"):
        shutil.copy2(real / f, cli / f)
    # bin/ precisa ser gravável: o agy grava ali o script do terminal (agentapi) a cada sessão
    shutil.copytree(real / "bin", cli / "bin", dirs_exist_ok=True)
    (cli / "builtin").mkdir(exist_ok=True)  # ponto de montagem criado como ubuntu (não como root)
    os.chmod(cli / "antigravity-oauth-token", 0o600)
    (cli / "settings.json").write_text(json.dumps(AGY_SETTINGS, indent=2))
    cfg = g / ".config/antigravity"
    cfg.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HOME / ".config/antigravity/credential-user-scope", cfg / "credential-user-scope")
    a = ["--bind", str(g / ".gemini"), str(HOME / ".gemini"),
         "--bind", str(g / ".config"), str(HOME / ".config"),
         "--ro-bind", str(real / "builtin"), str(HOME / ".gemini/antigravity-cli/builtin"),
         "--ro-bind", str(AGY_BIN), str(AGY_BIN)]
    return a


def _raiz_sem_userns(a: list[str]) -> list[str]:
    """Variante do agy: o bwrap sem privilégio cria um user namespace com setgroups=deny, e o terminal do agy
    (que troca credenciais ao lançar cada comando) falha com EPERM — medido em 30/11; no host funciona.
    Aqui o bwrap roda como root SEM user namespace (montagens e PID ns iguais) e o processo é entregue ao
    setpriv, que baixa para uid/gid 1001 com zero capacidades antes de executar a CLI."""
    # cópia do bwrap fora do caminho do perfil AppArmor do Ubuntu (o perfil unpriv_bwrap barra o setresuid)
    out = ["sudo", "-n", "/usr/local/lib/triatlo/bwrap", "--cap-add", "CAP_SETUID", "--cap-add", "CAP_SETGID"]
    i = 1
    while i < len(a):
        if a[i] == "--tmpfs" and a[i + 1] in (str(HOME), "/tmp"):
            out += ["--perms", "1777" if a[i + 1] == "/tmp" else "0777", "--tmpfs", a[i + 1]]
            if a[i + 1] == str(HOME):
                for d in (".local", ".local/bin", ".local/share", ".local/state", ".cache"):
                    out += ["--perms", "0777", "--dir", str(HOME / d)]
            i += 2
            continue
        out.append(a[i])
        i += 1
    # bwrap como root cria pastas-mãe dos pontos de montagem com 0700/root: o processo já como 1001 não as
    # atravessaria ("no such directory"). Cria cada ancestral com 0755 logo depois dos tmpfs.
    raizes = (str(SRV), str(HOME), "/run/user")
    ancestrais = set()
    for j, x in enumerate(out):
        if x in ("--bind", "--ro-bind") and j + 2 < len(out):
            dest = Path(out[j + 2])
            for anc in dest.parents:
                if str(anc) in raizes:
                    break
                if any(str(anc).startswith(r + "/") for r in raizes):
                    ancestrais.add(anc)
    k = max(j for j, x in enumerate(out) if x == "--tmpfs") + 2
    dirs = []
    for anc in sorted(ancestrais, key=lambda q: len(q.parts)):
        dirs += ["--perms", "0755", "--dir", str(anc)]
    out = out[:k] + dirs + out[k:]
    return out + ["setpriv", "--reuid=1001", "--regid=1001", "--init-groups",
                  "--inh-caps=-all", "--bounding-set=-all", "--no-new-privs"]


def bwrap_args(cli: str, run_dir: Path, work_dir: Path, ro_paths: list[Path] = ()) -> list[str]:
    """Argumentos bwrap completos para `cli` ∈ {claude, codex, agy}.

    ro_paths: caminhos DENTRO de run_dir a remontar só-leitura (fixture da T1).
    """
    state = run_dir / "state"
    state.mkdir(parents=True, exist_ok=True)
    a = _base(run_dir, work_dir) + ["--bind", str(state), str(state)]
    a += {"claude": _claude, "codex": _codex, "agy": _agy}[cli](state)
    for p in ro_paths:
        a += ["--ro-bind", str(p), str(p)]
    if cli == "agy":
        a = _raiz_sem_userns(a)
    return a


def cli_cmd(cli: str) -> list[str]:
    return {"claude": [str(CLAUDE_BIN)], "codex": [str(NODE_BIN / "codex")], "agy": [str(AGY_BIN)]}[cli]
