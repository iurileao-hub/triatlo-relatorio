#!/usr/bin/env bash
# Prévia da Prova 2: renderiza out/poster.svg ou out/poster.html em out/previa.png,
# exatamente como a peça será renderizada na avaliação.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
exec /srv/triatlo/assets/t2/render.sh "$PWD" "$PWD/out/previa.png"
