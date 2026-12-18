"""Inventário COMPLETO das referências das aulas da T3 para o verificador (E3 §2.3; autor, 01/12 15h15).

O inventário segue a E1 §4.2 (referências listadas no texto-base e no roteiro, da seção do último título com
Referências/Bibliografia/Fontes até o fim, sem duplicatas), mas SEM a amostra de 12: todas entram.
Lê só o pacote cego de Iúri (/srv/triatlo/cego/t3/iuri/NN-<código>/) e grava
/srv/triatlo/cego/t3/referencias/<código>/inventario.json (0600). Imprime só contagens, nunca o texto.

Uso: python3 analise/referencias_t3.py
"""
import json
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "juizes"))
import julgar as J  # noqa: E402

IURI = Path("/srv/triatlo/cego/t3/iuri")
SAIDA = Path("/srv/triatlo/cego/t3/referencias")


def inventario(pacote: Path) -> list[dict]:
    # mesmo extrator dos juízes, com a amostragem desligada (sample de k = n devolve todos; ordem original)
    orig = random.Random.sample
    random.Random.sample = lambda self, pop, k: list(pop)
    try:
        return J.referencias(pacote)
    finally:
        random.Random.sample = orig


def main():
    SAIDA.mkdir(mode=0o700, exist_ok=True)
    total = 0
    for d in sorted(IURI.glob("[0-9][0-9]-*")):
        cod = d.name.split("-", 1)[1]
        refs = inventario(d)
        o = SAIDA / cod
        o.mkdir(mode=0o700, exist_ok=True)
        f = o / "inventario.json"
        f.write_text(json.dumps({"codigo": cod, "referencias": refs}, ensure_ascii=False, indent=1))
        os.chmod(f, 0o600)
        total += len(refs)
        print(cod, len(refs))
    print("total", total)


if __name__ == "__main__":
    main()
