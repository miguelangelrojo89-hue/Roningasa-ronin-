"""Pinta lo que quedo en la memoria del EF9345 (copia de apuntes.s) y repasa que el fondo este entero. Las letras de la ROM no las tengo: salen con las de la version del Oric. ver.py APUNTES SALIDA.png [escala]"""
import os, sys
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import dibujos as D
def fuente():
    import importlib.util; s = importlib.util.spec_from_file_location("do", AQ + "/../../oric/src/dibujos.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.fuente()
F = fuente(); P = [(255 * (c & 1), 255 * (c >> 1 & 1), 255 * (c >> 2 & 1)) for c in range(8)]
def lineas(v, c, b):
    if b & 0x80: base = {8: 0x1800, 10: 0x2000, 11: 0x2800}[b >> 4]; return [v[base + (c >> 2 & 31) * 64 + (c & 3) + 4 * i] for i in range(10)]
    r = F[(c - 32) * 8:(c - 32) * 8 + 8] if 32 <= c < 96 else bytes(8); return [0] + [sum(2 << i for i in range(5) if q >> (4 - i) & 1) for q in r] + [0]
def pinta(v):
    im = Image.new("RGB", (336, 266)); m = {}
    for f in range(25):
        y = 0 if f == 0 else f + 7
        for x in range(40):
            a = y * 64 + x; c, b, t = v[a], v[a + 0x800], v[a + 0x1000]; L = lineas(v, c, b); dx = dy = None
            if not b & 0x80 and b & 10: dx = 1 - m.get((x - 1, f, "x"), 1); m[x, f, "x"] = dx; dy = 1 - m.get((x, f - 1, "y"), 1); m[x, f, "y"] = dy
            for j in range(10):
                for i in range(8):
                    p = L[j] >> i & 1 if dx is None else L[(j + 10 * dy) >> 1] >> ((i + 8 * dx) >> 1) & 1; im.putpixel((8 + x * 8 + i, 8 + f * 10 + j), P[t >> 4 & 7] if p else P[t & 7])
    return im
def repasa(v, g):
    n = 0; mal = []
    for y in range(15):
        for x in range(28):
            a = (y + 11) * 64 + x + 6; q = g[y * 32 + x]; c, b = v[a], v[a + 0x800]
            if q >> 5: ok = b == 0xA0 and 32 + (q >> 5) * 12 - 12 <= c < 32 + (q >> 5) * 12
            else: ok = b == 0x80 and (c == 32 + (q & 31) or 53 <= c < 61)
            if not ok: mal.append((x, y, q, c, b))
    return mal
if __name__ == "__main__":
    z = open(sys.argv[1], "rb").read(); v, g = z[-16864:-480], z[-480:]; print("casillas mal:", repasa(v, g)[:4]); e = int(sys.argv[3]) if len(sys.argv) > 3 else 2; im = pinta(v); im.resize((im.width * e, im.height * e), 0).save(sys.argv[2])
