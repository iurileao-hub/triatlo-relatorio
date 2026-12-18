"""Lê a tabela cmap de um TTF (só stdlib) para checar cobertura de glifos."""
import struct, sys
def cmap(path):
    d = open(path, 'rb').read()
    n = struct.unpack('>H', d[4:6])[0]
    tabs = {}
    for i in range(n):
        tag, _, off, ln = struct.unpack('>4sIII', d[12+16*i:28+16*i]); tabs[tag] = off
    off = tabs[b'cmap']
    nt = struct.unpack('>H', d[off+2:off+4])[0]
    cps = set()
    for i in range(nt):
        pid, eid, so = struct.unpack('>HHI', d[off+4+8*i:off+12+8*i])
        st = off + so
        fmt = struct.unpack('>H', d[st:st+2])[0]
        if fmt == 4:
            segx2 = struct.unpack('>H', d[st+6:st+8])[0]; seg = segx2 // 2
            ends = struct.unpack(f'>{seg}H', d[st+14:st+14+segx2])
            starts = struct.unpack(f'>{seg}H', d[st+16+segx2:st+16+2*segx2])
            for s, e in zip(starts, ends):
                cps.update(range(s, e + 1))
        elif fmt == 12:
            ng = struct.unpack('>I', d[st+12:st+16])[0]
            for g in range(ng):
                s, e, _ = struct.unpack('>III', d[st+16+12*g:st+28+12*g]); cps.update(range(s, e + 1))
    return cps
if __name__ == '__main__':
    chars = sys.argv[1]
    for p in sys.argv[2:]:
        c = cmap(p)
        print(p.split('/')[-1], 'faltam:', ''.join(ch for ch in chars if ord(ch) not in c))
