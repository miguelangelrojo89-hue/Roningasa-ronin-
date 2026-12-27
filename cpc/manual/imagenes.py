"""Fotos de img/ para el manual: capturas de "pc manual" y "pc menu" y los dibujos del juego. Uso: imagenes.py PREFIJO"""
import os, re, sys
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import build, graficos as G
P = sys.argv[1]; (_, dib, bal, _), (idx, tin) = build.datos(); D = dict(dib); B = dict(zip(G.BALD, bal))
def sale(im, n):                                                                       # paleta exacta: nunca pasa de los 27 colores del CPC
    a = np.array(im.convert("RGB")); c, k = np.unique(a.reshape(-1, 3), axis=0, return_inverse=True); assert len(c) <= 27, (n, len(c))
    q = Image.fromarray(k.reshape(a.shape[:2]).astype(np.uint8), "P"); q.putpalette(c.astype(np.uint8).tobytes()); q.save("%s/img/%s.png" % (AQ, n), optimize=True)
def foto(n): return Image.open("%s_%s.ppm" % (P, n)).resize((336, 192), 0)                # punto de modo 0: el doble de ancho que de alto
def pinta(q, pal): return Image.fromarray(np.array([[G.rgb27(pal[max(0, int(c))]) for c in f] for f in q], np.uint8)).resize((len(q[0]) * 16, len(q) * 8), 0)
def junta(f): return [sum((list(b) for b in r), []) for t in f for r in zip(*(B[k] for k in t))]
pal = G.paletas(); p0, p1 = pal[0], pal[2]
for i in range(1, 20): sale(foto("nivel%d" % i).crop((0, 0, 336, 165)), "nivel%d" % i)
for n in ("menu1", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla")
for n, x, y in (("escalera", 0, 3), ("cuerda", 12, 6), ("salto", 17, 9), ("agacha", 7, 9), ("disparo", 7, 9), ("rocas", 1, 6)): sale(foto(n).crop((x * 12, y * 11, (x + 9) * 12, (y + 6) * 11)), "m_" + n)
sale(foto("menu1").crop((0, 65, 336, 128)), "paisaje")
sale(Image.fromarray(np.array([G.rgb27(t) for t in tin], np.uint8)[np.array(idx, int)]).resize((320, 200), 0), "carga")
for n, k in (("r_anda", "P_anda1"), ("r_pie", "P_pie"), ("r_trepa", "P_trepa1"), ("aka", "E0_n0"), ("murasaki", "E1_n0"), ("midori", "E2_n0"), ("ao", "E3_n0")): sale(pinta(D[k], p0), n)
for n, t, q in (("llave", [["llave"]], p0), ("puerta", [["puertaC"]], p0), ("abierta", [["puertaA"]], p0), ("moneda", [["moneda"]], p0), ("escalera", [["escalera"]] * 2, p0), ("cuerda", [["cuerda"] * 4], p0),
                ("roca", [["roca"]], p1), ("columna", [["col1"]], p0), ("pinchos", [["pinchos"] * 3], p0)): sale(pinta(junta(t), q), n)
# el Shogun, recortado de cada fase sin el fondo: tintas 7, 8 y 15 de TFASE
def ti(c): return HW.index(c)
HW = [0x14, 0x04, 0x15, 0x1C, 0x18, 0x1D, 0x0C, 0x05, 0x0D, 0x16, 0x06, 0x17, 0x1E, 0x00, 0x1F, 0x0E, 0x07, 0x0F, 0x12, 0x02, 0x13, 0x1A, 0x19, 0x1B, 0x0A, 0x03, 0x0B]
h = open(AQ + "/../src/datos.h").read(); v = [int(x, 0) for x in re.findall(r"0x[0-9A-Fa-f]+|\d+", re.search(r"TFASE\[3\]\[16\]=(.*?);", h, re.S)[1])]; assert len(v) == 48
for i, k in enumerate(("S0", "S2", "S3")): sale(pinta(D[k], [ti(c) for c in v[16 * i:16 * i + 16]]), "s%d" % (i + 1))
