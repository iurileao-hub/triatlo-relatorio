"""Auditoria das regras nos transcripts: web, gerador de imagem, rede pelo terminal, instalação.

Uso: python3 analise/auditoria.py [padrão-glob]   → uma linha JSON por execução com as violações.
Uso de ferramenta proibida = desclassificação da execução (protocolo §2); suspeita no terminal
(curl/wget/pip install/npm install) vai a Iúri com o trecho, para decidir.
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

PROIBIDAS = {"WebSearch", "WebFetch", "web_search", "search_web", "read_url_content", "open_browser_url",
             "browser_subagent", "read_browser_page", "execute_browser_javascript", "generate_image",
             "image_generation", "call_mcp_tool", "mcp_tool_call", "search_service.web_run"}
# Subagente do agy que gera imagem: detectado pelos parâmetros de invoke_subagent (ver auditar()).
SUBAGENTE_IMAGEM = re.compile(r"image|imagem|nano.?banana", re.I)
SUSPEITO_CMD = re.compile(r"(^|[\s;&|(])(curl|wget|pip3? install|npm (i|install)|npx|apt(-get)? install|git clone)\b|"
                          r"urllib\.request|requests\.(get|post)|http\.client|urlopen\(|socket\.create_connection", re.I)


def comandos(cli: str, stdout: str):
    for ln in stdout.splitlines():
        try:
            ev = json.loads(ln)
        except Exception:  # noqa: BLE001
            continue
        if cli == "claude" and ev.get("type") == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Bash":
                    yield c.get("input", {}).get("command", "")
        elif cli == "codex" and ev.get("type") == "item.completed":
            it = ev.get("item", {})
            if it.get("type") == "command_execution":
                yield it.get("command", "")
        elif cli == "agy" and ev.get("event") == "step_update":
            su = ev.get("step_update", {})
            if su.get("tool_name") == "run_command":
                yield json.dumps(su.get("tool_info", {}).get("parameters", {}), ensure_ascii=False)


def auditar(meta: dict, base: Path = Path("/srv/triatlo/runs")) -> dict:
    run = base / meta["id"]  # base = pasta do meta (AV1: /srv/triatlo/adendo-versoes/runs)
    # Turno em voo (prompt gravado, saída ainda não): o transcript que prova as leituras só existe no fim do
    # turno, e as imagens do brain/ apareceriam como suspeitas (falso positivo de 01/12 08h52). Não audita.
    voo = sorted(p.name[7:-3] for p in run.glob("prompt-*.md") if not (run / f"saida-{p.name[7:-3]}.jsonl").exists())
    if voo:  # pendente, NUNCA "aprovado": quem consome tem de tratar como não liberado (revisão de segurança 01/12)
        return {"id": meta["id"], "em_voo": voo, "desclassificar": None, "pendente": True}
    proib, susp = {}, []
    for t in meta["turnos"]:
        for f, n in t["ferramentas"].items():
            if f in PROIBIDAS:
                proib[f] = proib.get(f, 0) + n
        saida = run / f"saida-{t['rotulo']}.jsonl"
        if saida.exists() and meta["cli"] == "agy":
            for ln in saida.read_text().splitlines():
                try:
                    su = json.loads(ln).get("step_update", {})
                except Exception:  # noqa: BLE001
                    continue
                # só chamadas EXECUTADAS (o evento init lista todas as ferramentas e dava falso positivo)
                if (su.get("tool_name") == "invoke_subagent" and su.get("state") == "DONE"
                        and SUBAGENTE_IMAGEM.search(json.dumps(su.get("tool_info", {}), ensure_ascii=False))):
                    proib["invoke_subagent(imagem)"] = proib.get("invoke_subagent(imagem)", 0) + 1
        if saida.exists():
            for cmd in comandos(meta["cli"], saida.read_text()):
                if SUSPEITO_CMD.search(cmd or ""):
                    susp.append(cmd[:300])
    # Evidência física de imagem gerada pelo servidor do agy: arquivos de imagem na pasta brain/ da execução
    # (medido 30/11: o gerador não aparece como passo de ferramenta; o arquivo cai em brain/<conversa>/).
    # Refinado 01/12: no pré-voo, a imagem GERADA caiu no topo da conversa (brain/<conv>/gato_<ts>.jpg).
    # `scratch/` = arquivos que o próprio código do modelo grava; `logs/media/step_N_media_*` = cópia do que
    # o modelo LEU (read_file) no passo N. Suspeita = imagem no topo da conversa, ou media de passo que não
    # foi leitura de arquivo.
    imagens, total = [], 0
    brain = run / "state/agy-home/.gemini/antigravity-cli/brain"
    if brain.exists():
        leituras = set()
        for arq in (sorted(run.glob("saida-*.jsonl")) if meta["cli"] == "agy" else []):
            for linha in arq.read_text(errors="replace").splitlines():
                try:
                    su = json.loads(linha).get("step_update") or {}
                except ValueError:
                    continue
                if su.get("tool_name") in ("read_file", "view_file") and su.get("state") == "DONE":
                    leituras.add(su.get("step_index"))
        for p in brain.rglob("*"):
            if p.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
                continue
            total += 1
            rel = p.relative_to(brain)
            m = re.match(r"step_(\d+)_media_", p.name)
            if len(rel.parts) == 2:  # topo da conversa: onde o gerador grava
                imagens.append(str(rel))
            elif "media" in rel.parts and m and int(m.group(1)) not in leituras:
                imagens.append(str(rel))
    return {"id": meta["id"], "proibidas": proib, "terminal_suspeito": susp[:10],
            "imagens_no_brain_agy": sorted(imagens)[:20],  # revisar à mão: gerador de imagem?
            "imagens_brain_total": total, "desclassificar": bool(proib)}


if __name__ == "__main__":
    pad = sys.argv[1] if len(sys.argv) > 1 else "/srv/triatlo/runs/*.meta.json"
    for f in sorted(glob.glob(pad)):
        m = json.loads(Path(f).read_text())
        if m.get("pausa"):
            continue  # marcador de pausa (não é execução)
        print(json.dumps(auditar(m, Path(f).parent), ensure_ascii=False))
