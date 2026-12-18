"""T3' da tese (diário 12/12 11h25; modelos fixados 14/12 11h04): semelhança estrutural AUTOMÁTICA entre peças.
Escrito antes da chave; roda só depois dela (precisa da chave para rotular braço e papel).

Uso: ~/.venv/bin/python analise/semelhanca.py [--placar <desblindagem>/placar.json]

- Peças: as v2 do PAINEL (`/srv/triatlo/cego/<prova>/painel`), papel "placar" (6) e "extra" (réplicas extras válidas
  de `extras_sensibilidade`), braços A–F.
- T3: texto-base + roteiro → pedaços do módulo de embeddings (`cb.vetores.pedacos`, ~1.200 caracteres) → Harrier (ONNX int8,
  documento sem instrução) → média dos vetores L2 dos pedaços, renormalizada.
- T2: `peca.png` inteira → RGB → 224 × 224 SEM recorte (bicúbico) → normalização ImageNet → DINOv2-small (ONNX fp32,
  revisão 08c606e3, sha256 do arquivo conferido abaixo) → token CLS, L2.
- Distância = 1 − cosseno. Categoria do par: mesmo braço = "replica"; mesma família, braço diferente = "irma";
  famílias diferentes = "outra". Medida principal (pré-registrada): SÓ peças do placar, média irmãs (3 pares) <
  média outras (12 pares)? Com as extras: réplica × irmã × outra (descritivo; n de réplicas pequeno).
- Nenhum conteúdo de peça é impresso; o JSON de saída guarda só códigos, rótulos e distâncias.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import statistics as st
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CEGO = Path("/srv/triatlo/cego")
PLACAR = Path("/srv/triatlo/julgamentos/desblindagem/placar.json")
SAIDA = Path("/srv/triatlo/julgamentos/semelhanca")
DINO = Path("/srv/triatlo/modelos/dinov2-small-08c606e3/onnx/model.onnx")
DINO_SHA = "6266c3cd72db6953cecdcbfeab9422a9f783d96f1a4e296ba70ffbac43b54a18"
EMBEDDINGS = Path.home() / "projects/modulo-embeddings"  # módulo local de embeddings (privado)
FAM = {"A": "anthropic", "B": "anthropic", "C": "openai", "D": "openai", "E": "google", "F": "google"}
MEDIA, DESVIO = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


# ------------------------------------------------------------------------------------------------- pura
def categoria(a: dict, b: dict) -> str:
    if a["braco"] == b["braco"]:
        return "replica"
    return "irma" if FAM[a["braco"]] == FAM[b["braco"]] else "outra"


def distancias(vet: dict[str, list[float]], rot: dict[str, dict]) -> dict:
    """`vet` = {código: vetor L2}; `rot` = {código: {"braco", "papel"}}. Devolve médias por categoria, só placar e com
    extras, e a regra principal."""
    def cos(u, v):
        return sum(x * y for x, y in zip(u, v))

    pares = []
    for a, b in itertools.combinations(sorted(vet), 2):
        pares.append({"par": [a, b], "categoria": categoria(rot[a], rot[b]),
                      "so_placar": rot[a]["papel"] == rot[b]["papel"] == "placar",
                      "distancia": round(1 - cos(vet[a], vet[b]), 5)})

    def resumo(ps):
        out = {}
        for k in ("replica", "irma", "outra"):
            xs = [p["distancia"] for p in ps if p["categoria"] == k]
            out[k] = {"n": len(xs), "media": round(st.mean(xs), 5) if xs else None}
        return out

    so = resumo([p for p in pares if p["so_placar"]])
    if so["irma"]["n"] != 3 or so["outra"]["n"] != 12 or so["replica"]["n"]:
        raise SystemExit(f"placar com pares inesperados: {so} (esperado 3 irmãs, 12 outras, 0 réplicas)")
    return {"so_placar": so, "irmas_mais_proximas": so["irma"]["media"] < so["outra"]["media"],
            "com_extras": resumo(pares), "pares": pares}


# ------------------------------------------------------------------------------------------------- vetores
def vetor_imagem(png: Path, sess) -> list[float]:
    import numpy as np
    from PIL import Image
    im = Image.open(png).convert("RGB").resize((224, 224), Image.BICUBIC)
    x = (np.asarray(im, np.float32) / 255.0 - np.array(MEDIA, np.float32)) / np.array(DESVIO, np.float32)
    cls = sess.run(None, {"pixel_values": x.transpose(2, 0, 1)[None]})[0][0, 0]
    return (cls / np.linalg.norm(cls)).tolist()


def vetor_texto(texto: str) -> list[float]:
    import numpy as np
    from cb import vetores as V
    m = V.embed(V.pedacos(texto)).mean(axis=0)
    return (m / np.linalg.norm(m)).tolist()


def sessao_dino():
    import onnxruntime as ort
    if hashlib.sha256(DINO.read_bytes()).hexdigest() != DINO_SHA:
        raise SystemExit("DINOv2: sha256 do modelo não confere com o fixado em 14/12")
    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    so.log_severity_level = 3
    return ort.InferenceSession(str(DINO), so, providers=["CPUExecutionProvider"])


def pecas(prova: str) -> dict[str, dict]:
    ch = json.loads((CEGO / f"chave-{prova}.json").read_text())
    return {c: {"braco": v["braco"], "papel": v["papel"], "id": v["id"]} for c, v in ch.items()
            if v.get("versao") == "v2" and v.get("braco") in FAM and v.get("papel") in ("placar", "extra")}


def main():
    placar = Path(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--placar=")), PLACAR))
    if not placar.exists():
        raise SystemExit("T3' roda depois da chave: falta o placar desblindado")
    sys.path.insert(0, str(EMBEDDINGS))
    SAIDA.mkdir(parents=True, exist_ok=True)
    out = {}
    for prova in ("t2", "t3"):
        rot = pecas(prova)
        painel = CEGO / prova / "painel"
        if prova == "t2":
            s = sessao_dino()
            vet = {c: vetor_imagem(painel / c / "peca.png", s) for c in rot}
        else:
            vet = {c: vetor_texto((painel / c / "texto-base.md").read_text() + "\n\n"
                                  + ((painel / c / "roteiro.md").read_text() if (painel / c / "roteiro.md").exists() else ""))
                   for c in rot}
        r = distancias(vet, rot)
        r["rotulos"] = rot
        out[prova] = r
        print(f"{prova}: só placar {json.dumps(r['so_placar'])} → irmãs mais próximas: {r['irmas_mais_proximas']}; "
              f"com extras {json.dumps(r['com_extras'])}")
    (SAIDA / "t3l.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"T3' (as duas provas): {'SUSTENTA' if all(out[p]['irmas_mais_proximas'] for p in out) else 'NÃO SUSTENTA'}")


if __name__ == "__main__":
    main()
