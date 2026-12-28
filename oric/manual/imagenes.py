"""Fotos de img/ para el manual: las pantallas las dibuja la version de PC del juego (../pruebas/pc.c), con los mismos datos que el Oric, y los dibujos sueltos salen de dibujos.py. Uso: python3 -B imagenes.py"""
import os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import dibujos as D
T = tempfile.mkdtemp(); os.makedirs(AQ + "/img", exist_ok=True); NEG, ROJ, VER, AMA, AZU, MAG, CIA, BLA = range(8)
subprocess.run([sys.executable, "-B", AQ + "/../pruebas/pc.py", T + "/pc"], check=True); subprocess.run([T + "/pc", "manual", T], check=True, stdout=subprocess.DEVNULL)
def sale(im, n): im.convert("RGB").quantize(16, dither=0).save("%s/img/%s.png" % (AQ, n), optimize=True)
def foto(n, c=(-6, -6, 246, 230)): return Image.open("%s/%s.ppm" % (T, n)).crop((12 + c[0], 8 + c[1], 12 + c[2], 8 + c[3])).resize((4 * (c[2] - c[0]), 4 * (c[3] - c[1])), 0)
for i in range(1, 20): sale(foto("nivel%d" % i, (0, 0, 240, 200)), "nivel%d" % i)
for n in ("menu1", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla"); sale(foto("menu1", (0, 0, 240, 138)), "carga"); sale(foto("menu1", (0, 52, 240, 138)), "paisaje")
for n, x, y in (("escalera", 4, 6), ("cuerda", 16, 9), ("salto", 21, 13), ("agacha", 13, 13), ("disparo", 12, 13), ("rocas", 5, 9)):          # casilla del ronin
    x0 = max(28, min(212 - 108, 36 + 6 * x - 48)); y0 = min(190 - 72, 10 + 12 * y - 36); sale(foto(n, (x0, y0, x0 + 108, y0 + 72)), "m_" + n)
# ---------- dibujos sueltos, con la tinta que lleva cada linea
def pinta(s, n, tinta):
    a = np.zeros((len(s), len(s[0].lstrip("!")), 3), np.uint8)
    for j, r in enumerate(s):
        for i, c in enumerate(r.lstrip("!")):
            v = tinta(j) if c == "#" else 0
            if r[0] == "!": v = 7 - v
            a[j, i] = [255 * (v >> k & 1) for k in range(3)]
    sale(Image.fromarray(a).resize((a.shape[1] * 8, a.shape[0] * 8), 0), n)
for n, k in (("r_anda", "anda1"), ("r_pie", "pie"), ("r_trepa", "trepa1")): pinta(D.P[k], n, lambda j: AMA if j < 3 else CIA)
for n, k, c in (("aka", D.E["n0"], CIA), ("murasaki", D.E["n1"], BLA), ("midori", D.E["n2"], VER), ("ki", D.gira(D.E["n1"]), CIA)): pinta(k, n, lambda j: AMA if j < 3 else c)
for k, c in enumerate((CIA, VER, ROJ)):          # casco y remates, siempre amarillos
    pinta(D.shogun((0, 2, 3)[k]), "s%d" % (k + 1), lambda j: AMA if j < 12 or 24 <= j < 27 else c)
for n, f, c in (("llave", ["llave"], CIA), ("puerta", ["puertaC"], CIA), ("moneda", ["moneda"], CIA), ("cuerda", ["cuerda"] * 4, CIA), ("roca", ["roca"], CIA), ("columna", ["col1"], CIA), ("pinchos", ["pinchos"] * 3, CIA)):
    pinta(["".join(r) for r in zip(*(D.B[k] for k in f))], n, lambda j: AMA if j < 3 else c)
pinta(D.B["escalera"] * 2, "escalera", lambda j: AMA if j % 12 < 3 else CIA); shutil.rmtree(T)
