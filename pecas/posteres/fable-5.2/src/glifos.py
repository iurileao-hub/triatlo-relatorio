# -*- coding: utf-8 -*-
"""Confere, lendo a tabela cmap dos TTF, se cada fonte tem os caracteres usados."""
import struct, sys, os

def cmap(path):
    d = open(path, 'rb').read()
    n = struct.unpack('>H', d[4:6])[0]
    tabs = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack('>4sIII', d[12 + 16 * i: 28 + 16 * i])
        tabs[tag.decode()] = (off, ln)
    off, _ = tabs['cmap']
    nsub = struct.unpack('>H', d[off + 2: off + 4])[0]
    cps = set()
    for i in range(nsub):
        pid, eid, so = struct.unpack('>HHI', d[off + 4 + 8 * i: off + 12 + 8 * i])
        o = off + so
        fmt = struct.unpack('>H', d[o:o + 2])[0]
        if fmt == 4:
            segx2 = struct.unpack('>H', d[o + 6:o + 8])[0]
            seg = segx2 // 2
            ends = struct.unpack(f'>{seg}H', d[o + 14:o + 14 + segx2])
            starts = struct.unpack(f'>{seg}H', d[o + 16 + segx2:o + 16 + 2 * segx2])
            for s, e in zip(starts, ends):
                if s <= e and e != 0xFFFF:
                    cps.update(range(s, e + 1))
        elif fmt == 12:
            ng = struct.unpack('>I', d[o + 12:o + 16])[0]
            for g in range(ng):
                s, e, _ = struct.unpack('>III', d[o + 16 + 12 * g:o + 28 + 12 * g])
                cps.update(range(s, e + 1))
    return cps

if __name__ == '__main__':
    base = os.path.join(os.path.dirname(__file__), '..', '..', 'fontes')
    teste = "áàâãéêíóôõúçÁÉÍÓÚÇ«»“”‘’—–·×÷→←↑↓≈±°µτφψ²³⁵⁻¹⁰₀ₑ∞−√①②③④⑤⑥⑦⑧⑨⑩⑪½’…‰→▲●"
    for rel in ("Fraunces/Fraunces-Variable.ttf", "Fraunces/Fraunces-Italic-Variable.ttf",
                "Archivo/Archivo-Variable.ttf", "Archivo/Archivo-Italic-Variable.ttf",
                "JetBrainsMono/JetBrainsMono-Variable.ttf", "IBMPlexMono/IBMPlexMono-Regular.ttf",
                "Literata/Literata-Variable.ttf", "BarlowCondensed/BarlowCondensed-Regular.ttf"):
        cp = cmap(os.path.join(base, rel))
        falta = [c for c in teste if ord(c) not in cp]
        print(f"{rel:48s} {len(cp):5d} glifos; faltam: {''.join(falta)}")
