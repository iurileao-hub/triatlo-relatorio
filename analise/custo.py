"""Custo-API-equivalente e tempo por execução, com a régua única de precos.toml.

Uso: python3 analise/custo.py [padrão-glob]   (padrão: /srv/triatlo/runs/*.meta.json)

Regras:
- Claude: usa `modelUsage` (inclui modelos auxiliares que o Claude Code chama, p.ex. Haiku);
  modelo fora da tabela → usa o custo que o próprio Claude Code informou e marca `fora_da_tabela`.
- Codex: reasoning_output_tokens é SUBCONJUNTO de output_tokens (convenção da API da OpenAI);
  se algum turno trouxer raciocínio > saída, trata como separado e marca `raciocinio_separado`.
- agy: output_tokens já inclui thinking_tokens (medido em 30/11: 4533 ⊇ 4528).
- O custo do Claude informado pelo próprio Claude Code fica ao lado, como conferência.
- Codex e agy informam o uso ACUMULADO da sessão quando ela é retomada (medido 30/11 pela taxa de saída:
  revisão − criação volta à taxa da criação; no Claude a taxa já é igual nos dois turnos). Turno retomado =
  diferença campo a campo para o turno anterior. A diferença inclui tentativas falhas de revisão na mesma
  sessão (gasto real). Diferença negativa → usa o bruto e marca `acumulado_incoerente`.
- Claude: `modelUsage` e `total_cost_usd` TAMBÉM são acumulados da sessão (achado 20h25, T2 do Opus:
  outputTokens 246796 = 239119 + 7677); só o `usage` do evento é do turno. Turno retomado = diferença por
  modelo e por campo. Conferência: o evento `result` traz `model_usage_since_last_result` (só do turno).
  Saída/raciocínio do Claude vêm do `modelUsage` (inclui subagentes), não do `usage`.
"""
from __future__ import annotations

import glob
import json
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PRECOS = tomllib.loads((REPO / "precos.toml").read_text())["modelos"]


def chave_preco(modelo: str) -> str | None:
    m = re.sub(r"-(low|medium|high|xhigh|max)$", "", modelo)
    m = re.sub(r"\[.*\]$", "", m)
    for k, v in PRECOS.items():
        if k == m or v.get("id") == m or k == m.replace(".", "-"):
            return k
    return None


def custo_tokens(modelo: str, entrada=0, cache_l=0, cache_e=0, saida=0, cache_e_1h=0) -> float | None:
    k = chave_preco(modelo)
    if not k:
        return None
    p = PRECOS[k]
    return (entrada * p["entrada"] + cache_l * p["cache_leitura"] + cache_e * p.get("cache_escrita", 0)
            + cache_e_1h * p.get("cache_escrita_1h", 2 * p["entrada"]) + saida * p["saida"]) / 1e6


def custo_turno(cli: str, modelo: str, t: dict) -> dict:
    tok = t["tokens"]
    obs = []
    if cli == "claude" and t.get("modelos_usados"):
        total = 0.0
        for m, u in t["modelos_usados"].items():
            e1h = u.get("cacheCreationEphemeral1hInputTokens", 0)
            e5m = u.get("cacheCreationEphemeral5mInputTokens", u.get("cacheCreationInputTokens", 0) - e1h)
            c = custo_tokens(m, u.get("inputTokens", 0), u.get("cacheReadInputTokens", 0), e5m,
                             u.get("outputTokens", 0), e1h)
            if c is None:
                c = u.get("costUSD", 0.0)
                obs.append(f"fora_da_tabela:{m}")
            total += c
        return {"usd": total, "obs": obs}
    saida = tok["saida"]
    if cli == "codex" and tok.get("raciocinio") and tok["raciocinio"] > tok["saida"]:
        saida += tok["raciocinio"]
        obs.append("raciocinio_separado")
    c = custo_tokens(modelo, tok["entrada"], tok["entrada_cache"], tok["escrita_cache"], saida)
    if c is None:
        obs.append("sem_preco")
    return {"usd": c, "obs": obs}


CAMPOS = ("entrada", "entrada_cache", "escrita_cache", "saida", "raciocinio")


def por_turno(cli: str, turnos: list[dict]) -> tuple[list[dict], list[str]]:
    """Converte o uso acumulado (Codex, agy) em uso por turno; Claude passa direto."""
    if cli == "claude":
        out, obs = [turnos[0]], []
        for ant, t in zip(turnos, turnos[1:]):
            mu_a, mu_t = ant.get("modelos_usados") or {}, t.get("modelos_usados") or {}
            dif = {}
            for mod, u in mu_t.items():
                a = mu_a.get(mod, {})
                dif[mod] = {k: (v - a.get(k, 0)) if isinstance(v, (int, float)) else v for k, v in u.items()}
            ruim = any(v < 0 for u in dif.values() for v in u.values() if isinstance(v, (int, float)))
            ci = (t.get("custo_informado_usd") or 0) - (ant.get("custo_informado_usd") or 0)
            out.append(t if ruim else {**t, "modelos_usados": dif, "custo_informado_usd": ci})
            obs.append("acumulado_incoerente" if ruim else "acumulado_descontado")
        return out, obs
    out, obs = [turnos[0]], []
    for ant, t in zip(turnos, turnos[1:]):
        d = {k: (t["tokens"].get(k) or 0) - (ant["tokens"].get(k) or 0) for k in CAMPOS}
        if any(v < 0 for v in d.values()):
            out.append(t)
            obs.append("acumulado_incoerente")
        else:
            out.append({**t, "tokens": d})
            obs.append("acumulado_descontado")
    return out, obs


RUNS = Path("/srv/triatlo/runs")


def saidas_do_item(item_id: str) -> list[Path]:
    """Todas as saídas de turno do item: a pasta viva e as arquivadas (`.rN-ultima`, `.rN-falha-*`, `.falha-*`)."""
    pastas = [RUNS / item_id] + [p for p in RUNS.glob(f"{item_id}.*") if p.is_dir()]
    return sorted(f for p in pastas for f in p.glob("saida-*.jsonl"))


def gasto_total(meta: dict) -> dict:
    """E1 §5.5: gasto total = tudo o que foi consumido no item, inclusive tentativas falhas, arquivadas e as
    continuações sem progresso que ficam fora do meta. Os três CLIs informam uso ACUMULADO da sessão, então o
    gasto de cada sessão é o máximo campo a campo entre os seus turnos (robusto a turno morto com 0 tokens);
    sessões distintas somam. Turno sem sessão ou sem contagem (Codex em `turn.failed`) entra em
    `sem_contagem`: gasto real, valor desconhecido (nulo, não zero)."""
    sys.path.insert(0, str(REPO / "runner"))
    from adapters import ler
    cli, sessoes, sem = meta["cli"], {}, 0
    arquivos = saidas_do_item(meta["id"])
    for f in arquivos:
        t = ler(cli, f.read_text(errors="replace"))
        contou = bool(t.get("modelos_usados")) or any((t.get("tokens") or {}).get(k) for k in CAMPOS)
        if not t.get("sessao") or not contou:
            sem += 1
            continue
        sid = t["sessao"]
        s = sessoes.setdefault(sid, {"tokens": {k: 0 for k in CAMPOS}, "modelos_usados": {}})
        for k in CAMPOS:
            s["tokens"][k] = max(s["tokens"][k], (t["tokens"].get(k) or 0))
        for mod, u in (t.get("modelos_usados") or {}).items():
            d = s["modelos_usados"].setdefault(mod, {})
            for k, v in u.items():
                if isinstance(v, (int, float)):
                    d[k] = max(d.get(k, 0), v)
    if cli == "claude":
        for s in sessoes.values():
            if not s["modelos_usados"]:
                s.pop("modelos_usados")
    custos = [custo_turno(cli, meta["modelo"], s) for s in sessoes.values()]
    return {"usd_total": round(sum(c["usd"] or 0 for c in custos), 4), "sessoes": len(sessoes),
            "turnos_arquivo": len(arquivos), "sem_contagem": sem}


def cont_fora_do_meta(meta: dict) -> float:
    """Segundos de continuações D6 COM progresso que estão no disco mas sumiram do meta. Acontece quando o processo
    é morto dormindo entre tentativas e relançado: `retomar.turno_de_arquivos` reconstrói só o 1º turno de criação
    (achado 01/12 18h30: Carbon, repo-medio +134 s, repo-grande +67 s). Progresso = critério da D6 para sessão
    retomada (`retomar.progresso_retomado`): usou ferramenta. Toda continuação que ficou fora do meta terminou
    interrompida (senão o item teria concluído nela), então o ramo "terminou bem" não se aplica. Duração = mtime
    da saída − mtime do prompt, a mesma régua da reconstrução. O gasto em tokens não precisa disto (`gasto_total`
    já lê todos os arquivos, e o uso é acumulado na sessão)."""
    sys.path.insert(0, str(REPO / "runner"))
    from adapters import ler
    run = RUNS / meta["id"]
    conhecidos = {t.get("rotulo") for t in meta["turnos"]} | {t.get("rotulo") for t in meta.get("tentativas", [])}
    seg = 0.0
    for sf in run.glob("saida-criacao-cont-*.jsonl"):
        rot = sf.stem.removeprefix("saida-")
        pf = run / f"prompt-{rot}.md"
        if rot in conhecidos or not pf.exists():
            continue
        if sum((ler(meta["cli"], sf.read_text(errors="replace")).get("ferramentas") or {}).values()) > 0:
            seg += sf.stat().st_mtime - pf.stat().st_mtime
    return seg


def linha(meta: dict) -> dict:
    turnos, obs_ac = por_turno(meta["cli"], meta["turnos"])
    custos = [custo_turno(meta["cli"], meta["modelo"], t) for t in turnos]
    total = gasto_total(meta)
    fora = cont_fora_do_meta(meta)
    if fora:
        obs_ac = list(obs_ac) + ["continuacao_fora_do_meta"]
    return {
        "id": meta["id"], "braco": meta["braco"], "tarefa": meta["tarefa"], "status": meta["status"],
        "min_criacao": round((sum(t["segundos"] for t in turnos[:meta.get("n_criacao", 1)]) + fora) / 60, 1),
        "min_revisao": (round(sum(t["segundos"] for t in turnos[meta.get("n_criacao", 1):]) / 60, 1)
                        if len(turnos) > meta.get("n_criacao", 1) else None),
        "continuacoes": meta.get("continuacoes", 0),
        "usd": round(sum(c["usd"] or 0 for c in custos), 4),
        "usd_por_turno": [None if c["usd"] is None else round(c["usd"], 4) for c in custos],
        "usd_informado_claude": (round(sum(t.get("custo_informado_usd") or 0 for t in turnos), 4)
                                 if meta["cli"] == "claude" else None),
        "tok_saida": sum(t["tokens"]["saida"] if meta["cli"] != "claude" else
                         sum(u.get("outputTokens", 0) for u in (t.get("modelos_usados") or {}).values())
                         for t in turnos),
        "tok_raciocinio": sum((t["tokens"]["raciocinio"] or 0) if meta["cli"] != "claude" else
                              sum(u.get("thinkingTokens", 0) for u in (t.get("modelos_usados") or {}).values())
                              for t in turnos),
        "tok_entrada_total": sum(t["tokens"]["entrada"] + t["tokens"]["entrada_cache"]
                                 + t["tokens"]["escrita_cache"] for t in turnos),
        "estourou_teto": any(t.get("estourou_teto") for t in turnos),
        **total,
        "obs": sorted({o for c in custos for o in c["obs"]} | set(obs_ac)),
    }


if __name__ == "__main__":
    pad = sys.argv[1] if len(sys.argv) > 1 else "/srv/triatlo/runs/*.meta.json"
    for f in sorted(glob.glob(pad)):
        m = json.loads(Path(f).read_text())
        if m.get("pausa"):
            continue  # marcador de pausa (não é execução)
        print(json.dumps(linha(m), ensure_ascii=False))
