"""Escritor mínimo de PNG (só biblioteca padrão)."""
import zlib, struct, base64

def png_bytes(w, h, rows, mode="L"):
    """rows: lista de bytes/bytearray, cada uma com w (L) ou 3w (RGB) ou 4w (RGBA) bytes."""
    ct = {"L": 0, "RGB": 2, "RGBA": 6}[mode]
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

def data_uri(w, h, rows, mode="L"):
    return "data:image/png;base64," + base64.b64encode(png_bytes(w, h, rows, mode)).decode()
