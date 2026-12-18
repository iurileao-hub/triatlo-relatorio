#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mede no Chromium a largura dos textos pedidos pelo gerador (ferramenta de desenvolvimento).

gerar.py grava _pedidos.json com [classe CSS, texto] quando falta uma largura;
este script mede com o CSS do próprio pôster e acrescenta o resultado a
larguras.json, que o gerador passa a ler (o gerador em si só usa a biblioteca padrão).
"""
import html, json, os, re, subprocess, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(AQUI, ".."))
CHROME = "/srv/triatlo/assets/chromium/chrome-headless-shell-linux-arm64/chrome-headless-shell"
ped = json.load(open(os.path.join(AQUI, "_pedidos.json"), encoding="utf-8"))
css = re.search(r"<style>(.*?)</style>", open(os.path.join(OUT, "poster.html"), encoding="utf-8").read(), re.S).group(1)
itens = "".join(f'<text class="{c}" x="10" y="{200 + 5 * i}" xml:space="preserve">{html.escape(t)}</text>' for i, (c, t) in enumerate(ped))
pag = f'''<!doctype html><meta charset="utf-8"><style>{css}</style><body><div id="poster"><svg width="7000" height="4950">{itens}</svg></div>
<script>(async()=>{{await document.fonts.ready;for(const t of document.querySelectorAll('text'))getComputedStyle(t).fontFamily;await document.fonts.ready;await new Promise(r=>setTimeout(r,800));
const w=[...document.querySelectorAll('text')].map(t=>t.getComputedTextLength());const p=document.createElement('pre');p.id='m';p.textContent=JSON.stringify(w);document.body.appendChild(p);}})();</script>'''
tmp = os.path.join(OUT, "_medir.html")
open(tmp, "w", encoding="utf-8").write(pag)
try:
    r = subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--window-size=7000,4950", "--virtual-time-budget=8000",
                        "--allow-file-access-from-files", f"--user-data-dir={tempfile.mkdtemp(prefix='med-')}", "--dump-dom", "file://" + tmp],
                       capture_output=True, text=True, timeout=180)
finally:
    os.remove(tmp)
w = json.loads(re.search(r'<pre id="m">(.*?)</pre>', r.stdout, re.S).group(1))
arq = os.path.join(AQUI, "larguras.json")
cache = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}
for (c, t), v in zip(ped, w):
    cache[c + "|" + t] = round(v, 1)
json.dump(cache, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
os.remove(os.path.join(AQUI, "_pedidos.json"))
print(f"{len(ped)} larguras medidas; cache com {len(cache)}")
