"""Fotos de img/ para el manual: las pantallas las dibuja la version de PC del juego (../pruebas/pc.c), con los mismos datos que el C64, y los dibujos sueltos salen de dibujos.py. Uso: python3 -B imagenes.py"""
import os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import dibujos as D
T = tempfile.mkdtemp(); os.makedirs(AQ + "/img", exist_ok=True)
subprocess.run([sys.executable, "-B", AQ + "/../pruebas/pc.py", T + "/pc"], check=True); subprocess.run([T + "/pc", "manual", T], check=True)
def sale(im, n): im.convert("RGB").quantize(32, dither=0).save("%s/img/%s.png" % (AQ, n), optimize=True)
def foto(n, c=(-8, -8, 328, 208)): return Image.open("%s/%s.ppm" % (T, n)).crop((32 + c[0], 28 + c[1], 32 + c[2], 28 + c[3])).resize((2 * (c[2] - c[0]), 2 * (c[3] - c[1])), 0)
for i in range(1, 20): sale(foto("nivel%d" % i, (0, 0, 320, 160)), "nivel%d" % i)
for n in ("carga", "menu1", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla"); sale(foto("menu1", (0, 58, 320, 148)), "paisaje")
for n, x, y in (("escalera", 48, 40), ("cuerda", 128, 72), ("salto", 168, 96), ("agacha", 120, 96), ("disparo", 112, 96), ("rocas", 56, 64)): sale(foto(n, (x, y, x + 96, y + 64)), "m_" + n)
# ---------- dibujos sueltos: los mismos sprites que van en el juego
bl, t = D.sprites()
def sprite(n, w, h, *capas):
    im = np.zeros((h, w, 3))
    for k, y, c, multi in capas: D.ve_sprite(im, bl[t[k]], 0, y, c, multi)
    sale(Image.fromarray(im.astype(np.uint8)).resize((w * 8, h * 8), 0), n)
for n, k in (("r_anda", "anda1"), ("r_pie", "pie"), ("r_trepa", "trepa1")): sprite(n, 24, 21, ("PB_" + k, 0, 3, 1), ("PF_" + k, 0, 2, 0), ("PH_" + k, 0, 7, 0))
for n, c in (("aka", 2), ("murasaki", 4), ("midori", 5), ("ki", 7)): sprite(n, 24, 21, ("EB_n0", 0, 1, 1), ("EH_n0", 0, c, 0))
for k, n in enumerate((0, 1, 3)): sprite("s%d" % (k + 1), 24, 42, *[("J%d%d%s" % (n, j, l), 21 * j, c, l == "A") for j in range(2) for l, c in zip("ABC", D.FASE[k])])
def casillas(n, *ks, vert=False): f = np.vstack if vert else np.hstack; a = f([D.ve_casilla(k) for k in ks]); sale(Image.fromarray(a.astype(np.uint8)).resize((a.shape[1] * 8, a.shape[0] * 8), 0), n)
for n, k in (("llave", ["llave"]), ("puerta", ["puertaC"]), ("moneda", ["moneda0"]), ("cuerda", ["cuerda"] * 4), ("roca", ["roca"]), ("columna", ["col1"]), ("pinchos", ["pinchos"] * 3)): casillas(n, *k)
casillas("escalera", "escalera", "escalera", vert=True); shutil.rmtree(T)
