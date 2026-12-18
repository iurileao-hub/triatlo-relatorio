"""Leitor de meta com lista branca: o ÚNICO jeito de o coordenador inspecionar um `*.meta.json`.

Motivo: duas exposições acidentais (5ª, 01/12 13h25; 6ª, 01/12 18h27) vieram de despejar `turnos` à mão, que traz
o `texto_final` do competidor. Procedimento escrito não bastou; esta ferramenta não tem como imprimir texto livre.

Uso: python3 analise/meta_seguro.py <id> [<id>...]
"""
import json
import sys
from pathlib import Path

RUNS = Path("/srv/triatlo/runs")
ITEM = ("id", "braco", "cli", "tarefa", "status", "unidade", "n_criacao", "continuacoes", "registrado_em")
TURNO = ("rotulo", "segundos", "estourou_teto", "exit", "infra", "reconstruido", "turnos", "inicio", "fim")
TENT = ("turno", "rodada", "tentativa", "rotulo", "infra", "progresso")


def seguro(item_id: str) -> dict:
    m = json.loads((RUNS / f"{item_id}.meta.json").read_text())
    return {
        **{k: m.get(k) for k in ITEM},
        "turnos": [{**{k: t.get(k) for k in TURNO},
                    "erro": None if t.get("erro") is None else "sim",  # só a presença: a mensagem pode citar a peça
                    "ferramentas": dict(t.get("ferramentas") or {}),
                    "tokens": dict(t.get("tokens") or {})} for t in m.get("turnos", [])],
        "tentativas": [{k: t.get(k) for k in TENT} for t in m.get("tentativas", [])],
        "chaves_omitidas": sorted(set(m) - set(ITEM) - {"turnos", "tentativas"}),
    }


if __name__ == "__main__":
    for i in sys.argv[1:]:
        print(json.dumps(seguro(i), ensure_ascii=False))
