"""Fotos de img/ para el manual: capturas de "pc manual" y "pc menu" y los dibujos del juego. Uso: imagenes.py PREFIJO"""
import os, sys
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import graficos as G
P = sys.argv[1]; D = {n: s for n, s, _ in G.dibujos()}; B = dict(zip(G.BALD, G.baldosas())); C = G.color
def sale(im, n):                                                                       # paleta exacta: los colores del chip
    a = np.array(im.convert("RGB")); c, k = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True); assert len(c) <= 256, (n, len(c))
    q = Image.fromarray(k.reshape(a.shape[:2]).astype(np.uint8), "P"); q.putpalette(c.astype(np.uint8).tobytes()); q.save("%s/img/%s.png" % (AQ, n), optimize=True)
def foto(n): return Image.open("%s_%s.ppm" % (P, n))
def pal(suelo=G.SUELO[0], gorro=None):
    p = [0, C(7, 7, 3), C(7, 7, 1), C(7, 4, 0), C(7, 5, 2), *suelo] + [G.BIAS << 3 | i for i in range(8)]
    if gorro is not None: p[13] = p[gorro]
    return p
def pinta(q, p): return Image.fromarray(np.array([[G.rgb(p[max(0, int(c))]) for c in f] for f in q], np.uint8)).resize((len(q[0]) * 16, len(q) * 8), 0)
def junta(f): return [sum((list(b) for b in r), []) for t in f for r in zip(*(B[k] for k in t))]
for i in range(1, 20): sale(foto("nivel%d" % i).crop((0, 0, 672, 330)), "nivel%d" % i)
for n in ("menu1", "menu2", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla")
for n, x, y in (("escalera", 0, 3), ("cuerda", 12, 6), ("salto", 17, 9), ("agacha", 7, 9), ("disparo", 7, 9), ("rocas", 1, 6)): sale(foto(n).crop((x * 24, y * 22, (x + 9) * 24, (y + 6) * 22)), "m_" + n)
sale(foto("menu1").crop((0, 150, 672, 272)), "paisaje"); sale(foto("menu1").crop((0, 0, 672, 272)), "carga")
for n, k, g in (("r_anda", "P_anda1", 13), ("r_pie", "P_pie", 13), ("r_trepa", "P_trepa1", 13), ("aka", "E_n0", G.ROJ), ("murasaki", "E_n0", 13), ("midori", "E_n0", G.VER), ("ao", "E_n0", G.CEL)): sale(pinta(D[k], pal(gorro=g)), n)
for n, t in (("llave", [["llave"]]), ("puerta", [["puertaCI", "puertaC"]]), ("abierta", [["puertaAI", "puertaA"]]), ("moneda", [["moneda"]]), ("escalera", [["escalera"]] * 2), ("cuerda", [["cuerda"] * 4]), ("roca", [["roca"]]), ("columna", [["col1"]]), ("pinchos", [["pinchos"] * 3])): sale(pinta(junta(t), pal()), n)
for i, k in enumerate(("S0", "S2", "S3")): sale(pinta(D[k], pal(G.FASES[i])), "s%d" % (i + 1))
