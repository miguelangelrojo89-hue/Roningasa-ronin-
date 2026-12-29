"""Dibuja la memoria de pantalla con los colores del nucleo de MiSTer (rtl/6847/mc6847.v) y repasa que el fondo y la pantalla cuadren. ver.py APUNTES SALIDA.png"""
import os, sys
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import dibujos as D
P = [(0, 192, 0), (192, 192, 0), (0, 0, 192), (192, 0, 0)]
def pinta(v):
    im = Image.new("RGB", (144, 108), P[0])
    for a, b in enumerate(v):
        for i in range(4): im.putpixel((8 + a % 32 * 4 + i, 6 + a // 32), P[b >> (6 - 2 * i) & 3])
    return im
def repasa(v, g, f):
    """casillas que no son las del nivel (las que tapa un personaje salen aqui) y lineas en que la copia y la pantalla difieren"""
    mal = []; roto = 0
    for y in range(15):
        for x in range(28):
            c = g[y * 32 + x]; q = [f[(y * 6 + j) * 32 + x + 2] for j in range(6)]
            if q not in ([list(D.casilla(D.CAS[c][1], s)) for s in "RYG"] if c == 12 else [list(D.casilla(D.CAS[c][1]))]): mal.append((x, y, c))
    for y in range(90): roto += v[192 + y * 32:224 + y * 32] != f[y * 32:y * 32 + 32]
    return mal, roto
if __name__ == "__main__": z = open(sys.argv[1], "rb").read(); v, g, f = z[-6432:-3360], z[-3360:-2880], z[-2880:]; print("casillas mal y lineas que no cuadran:", repasa(v, g, f)); im = pinta(v); im.resize((im.width * 4, im.height * 4), 0).save(sys.argv[2])
