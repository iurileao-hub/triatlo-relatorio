"""Manifesto do material servido aos competidores (revisão adversarial #26).

Uso: python3 runner/manifesto.py gerar     → escreve manifesto.json (vai na tag)
     python3 runner/manifesto.py conferir  → sai com código 1 se algo divergir
O runner chama `conferir` antes de executar a valer.
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SRV = Path("/srv/triatlo")


def h_arq(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def h_arvore(raiz: Path) -> str:
    d = hashlib.sha256()
    for p in sorted(x for x in raiz.rglob("*") if x.is_file() and not x.is_symlink()):
        d.update(str(p.relative_to(raiz)).encode() + b"\0" + h_arq(p).encode() + b"\n")
    for p in sorted(x for x in raiz.rglob("*") if x.is_symlink()):
        d.update(b"L:" + str(p.relative_to(raiz)).encode() + b"->" + str(p.readlink()).encode() + b"\n")
    return d.hexdigest()


def montar() -> dict:
    m = {}
    for t in ("t1-revisao", "t2-infografico", "t3-aula"):
        m[f"prompt/{t}"] = h_arq(REPO / "tarefas" / t / "prompt.md")
    m["schema/t1"] = h_arq(REPO / "tarefas/t1-revisao/schema.json")
    m["gabarito/t1 (selado)"] = h_arq(REPO / "tarefas/t1-revisao/gabarito.json")
    for r in ("repo-grande", "repo-medio", "repo-pequeno"):
        m[f"fixture/t1/{r}"] = h_arvore(SRV / "fixtures/t1" / r / "src")
    m["assets/t2/fontes"] = h_arvore(SRV / "assets/t2/fontes")
    for f in ("render.sh", "previa.sh"):
        m[f"assets/t2/{f}"] = h_arq(SRV / "assets/t2" / f)
    m["assets/chromium"] = h_arvore(SRV / "assets/chromium")
    for f in ("run.py", "sandbox.py", "adapters.py"):
        m[f"runner/{f}"] = h_arq(REPO / "runner" / f)
    m["bracos.toml"] = h_arq(REPO / "bracos.toml")
    return m


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "conferir"
    alvo = REPO / "manifesto.json"
    if cmd == "gerar":
        alvo.write_text(json.dumps(montar(), indent=1, ensure_ascii=False))
        print(f"manifesto gerado: {len(montar())} itens")
    else:
        atual, selado = montar(), json.loads(alvo.read_text())
        dif = [k for k in set(atual) | set(selado) if atual.get(k) != selado.get(k)]
        if dif:
            print("MANIFESTO DIVERGE:", sorted(dif))
            sys.exit(1)
        print(f"manifesto confere ({len(atual)} itens)")
