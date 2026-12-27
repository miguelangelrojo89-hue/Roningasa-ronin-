"""Fotos de img/ para el manual: las de "pc fotos" y "pc menu" (../pruebas/pc.py) y los dibujos del juego. Uso: imagenes.py PREFIJO"""
import os, sys
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ + "/../src", AQ + "/../pruebas"]
import dibujos as D, pantallas, z80
P = sys.argv[1]; ROJ, MAG, VER, CIA, AMA, BLA = range(66, 72)
def sale(im, n):                                                                       # paleta exacta
    a = np.array(im.convert("RGB")); c, k = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True); assert len(c) <= 15, (n, len(c))
    q = Image.fromarray(k.reshape(a.shape[:2]).astype(np.uint8), "P"); q.putpalette(c.astype(np.uint8).tobytes()); q.save("%s/img/%s.png" % (AQ, n), optimize=True)
def foto(n): return z80.imagen(open("%s_%s.scr" % (P, n), "rb").read())
def pinta(s, color):
    a = np.zeros((len(s), len(s[0]), 3), np.uint8)
    for j, r in enumerate(s):
        for i, c in enumerate(r):
            if c == "#": a[j, i] = pantallas.COL[color(j, i) & 7 | 8]
    return Image.fromarray(a).resize((len(s[0]) * 8, len(s) * 8), 0)
for i in range(1, 20): sale(foto("nivel%d" % i).crop((0, 0, 512, 320)), "nivel%d" % i)
for n in ("menu1", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla")
for n, x, y in (("escalera", 16, 40), ("cuerda", 96, 72), ("salto", 136, 96), ("agacha", 88, 96), ("disparo", 80, 96), ("rocas", 24, 64)): sale(foto(n).crop((2 * x, 2 * y, 2 * x + 192, 2 * y + 128)), "m_" + n)
sale(foto("menu1").crop((0, 114, 512, 274)), "paisaje")
sale(z80.imagen(pantallas.scr(*pantallas.carga())), "carga")
for n, k in (("r_anda", "anda1"), ("r_pie", "pie"), ("r_trepa", "trepa1")): sale(pinta(D.P[k], lambda j, i: AMA if j < 4 else CIA), n)
for n, c in (("aka", ROJ), ("murasaki", MAG), ("midori", VER), ("ki", AMA)): sale(pinta(D.E["n0"], lambda j, i: c if j < 4 else BLA), n)
for n, f, c in (("llave", ["llave"], AMA), ("puerta", ["puertaC"], ROJ), ("moneda", ["moneda0"], AMA), ("cuerda", ["cuerda"] * 4, AMA), ("roca", ["roca"], BLA), ("columna", ["col1"], BLA), ("pinchos", ["pinchos"] * 3, ROJ)):
    s = ["".join(r) for r in zip(*(D.B[k] for k in f))]; s = s[:8] if n == "moneda" else s; sale(pinta(s, lambda j, i: c), n)
sale(pinta(D.B["escalera"] * 2, lambda j, i: VER), "escalera")
for k, (n, ace, arm) in enumerate(((0, ROJ, CIA), (2, AMA, VER), (3, MAG, ROJ))):       # el Shogun, con los colores que lleva cada cuadro en el juego
    def c(j, i): f = j // 8 * 8 + 4; return AMA if 20 <= f < 27 and 8 <= i < 16 else ace if f < 13 else BLA if f < 20 else arm if f < 33 else AMA
    sale(pinta(D.shogun(n), c), "s%d" % (k + 1))
