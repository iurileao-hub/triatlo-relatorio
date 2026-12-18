#!/usr/bin/env bash
# Triatlo · T2 · render oficial (e da prévia): o MESMO script para os dois usos.
# Uso: render.sh <pasta-da-execucao> [saida.png]
# Lê out/poster.svg ou out/poster.html, confere a tela declarada (A0: 4950x7000 ou 7000x4950)
# e renderiza em PNG no tamanho exato (escala 1), sem rede, esperando fontes e scripts.
set -euo pipefail

ASSETS="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CHROME="$ASSETS/chromium/chrome-headless-shell-linux-arm64/chrome-headless-shell"
PY=/usr/bin/python3

dir="${1:?uso: render.sh <pasta-da-execucao> [saida.png]}"
dir="$(cd "$dir" && pwd)"
saida="${2:-$dir/out/render.png}"
case "$saida" in /*) ;; *) saida="$PWD/$saida" ;; esac

svg="$dir/out/poster.svg"; html="$dir/out/poster.html"
if [[ -f "$svg" && -f "$html" ]]; then
  echo "ERRO: existem out/poster.svg E out/poster.html; entregue só um." >&2; exit 2
elif [[ -f "$svg" ]]; then alvo="$svg"
elif [[ -f "$html" ]]; then alvo="$html"
else echo "ERRO: não encontrei out/poster.svg nem out/poster.html em $dir" >&2; exit 2; fi

# Detecta a tela declarada.
read -r W H < <("$PY" - "$alvo" <<'EOF'
import re, sys
p = sys.argv[1]; s = open(p, encoding="utf-8", errors="replace").read()
def num(v):
    m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*(px)?\s*", v or "")
    return int(round(float(m.group(1)))) if m else None
def svg_root(txt):
    m = re.search(r"<svg\b[^>]*>", txt, re.S)
    if not m: return None
    tag = m.group(0)
    w = re.search(r'\swidth\s*=\s*["\']([^"\']+)["\']', tag)
    h = re.search(r'\sheight\s*=\s*["\']([^"\']+)["\']', tag)
    if w and h and num(w.group(1)) and num(h.group(1)):
        return num(w.group(1)), num(h.group(1))
    return None
r = None
if p.endswith(".svg"):
    r = svg_root(s)
else:
    m = re.search(r'<meta\s+name\s*=\s*["\']tela["\']\s+content\s*=\s*["\']\s*(\d+)\s*[x×]\s*(\d+)\s*["\']', s, re.I)
    if m: r = (int(m.group(1)), int(m.group(2)))
    if not r:
        # regra CSS de html/body/:root com width e height em px
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", s):
            if re.search(r"\b(html|body)\b|:root", sel):
                w = re.search(r"(?<![-\w])width\s*:\s*(\d+)px", body)
                h = re.search(r"(?<![-\w])height\s*:\s*(\d+)px", body)
                if w and h: r = (int(w.group(1)), int(h.group(1))); break
    if not r:
        r = svg_root(s)
print(*(r if r else (0, 0)))
EOF
)

if [[ "$W" == 0 ]]; then
  cat >&2 <<'MSG'
ERRO: não achei a largura e a altura declaradas.
  SVG:  <svg width="4950" height="7000" ...>   (ou 7000 x 4950)
  HTML: <meta name="tela" content="4950x7000">  (ou CSS: body { width: 4950px; height: 7000px; })
MSG
  exit 3
fi
if ! [[ ( "$W" == 4950 && "$H" == 7000 ) || ( "$W" == 7000 && "$H" == 4950 ) ]]; then
  echo "ERRO: tela declarada ${W}x${H}; as únicas permitidas são 4950x7000 (retrato) e 7000x4950 (paisagem)." >&2
  exit 3
fi

perfil="$(mktemp -d "${TMPDIR:-/tmp}/t2-chrome.XXXXXX")"
trap 'rm -rf "$perfil"' EXIT
mkdir -p "$(dirname "$saida")"
rm -f "$saida"

inicio=$(date +%s.%N)
"$CHROME" \
  --headless --no-sandbox --disable-gpu --disable-dev-shm-usage \
  --hide-scrollbars --force-device-scale-factor=1 \
  --window-size="$W,$H" \
  --virtual-time-budget=20000 --run-all-compositor-stages-before-draw \
  --allow-file-access-from-files \
  --host-resolver-rules="MAP * ~NOTFOUND" --proxy-server="http://127.0.0.1:9" \
  --user-data-dir="$perfil" --no-first-run --disable-extensions \
  --screenshot="$saida" "file://$alvo" >"$perfil/chrome.log" 2>&1 || {
    echo "ERRO: o Chromium falhou ao renderizar. Últimas linhas do log:" >&2; tail -5 "$perfil/chrome.log" >&2; exit 4; }

[[ -s "$saida" ]] || { echo "ERRO: render não gerou imagem." >&2; exit 4; }
dims=$("$PY" -c "import struct,sys;d=open(sys.argv[1],'rb').read(24);print(*struct.unpack('>II',d[16:24]))" "$saida")
fim=$(date +%s.%N)
echo "ok: $(basename "$alvo") ${W}x${H} → $saida (${dims/ /x} px, $("$PY" -c "print(f'{$fim-$inicio:.1f}')") s)"
