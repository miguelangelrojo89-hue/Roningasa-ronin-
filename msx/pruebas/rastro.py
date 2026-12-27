"""El Shogun, foto a foto: busca restos suyos fuera de sus tres columnas. Uso: rastro.py CARTUCHO MAQUINA"""
from omsx import *
import sys, tempfile
import numpy as np
rom, maq = sys.argv[1:3]; S = simbolos(rom); po = lambda n, v, m=0: "poke %d %d;" % (S["_" + n] + m, v); d = tempfile.mkdtemp(); Z = 0 if "MSX1" in maq else 6; g = [(14 + Z, "baja 8 1"), (14.2 + Z, "sube 8 1"), (16.5 + Z, po("lvl", 18) + po("state", 1) + po("wc", 74))]; f = []
for k in range(120):
    t = 23 + Z + k * .1711
    if k % 40 == 0: g.append((t - .05, po("bphase", k // 40 + 1) + po("bhp", (10, 5, 2)[k // 40]) + po("bst", 0)))
    g.append((t - .02, po("lives", 9) + "".join(po("bp", 0, 3 + 5 * j) for j in range(4)))); f.append("%s/%03d.png" % (d, k)); g.append((t, "foto %s" % f[-1]))
g.append((t + .2, "exit")); corre(rom, g, maq); mal = []
for x in f:
    a = np.asarray(Image.open(x).convert("RGB")).astype(int).sum(2)[24 + 96:24 + 130, 32 + 40:32 + 240] > 60; c = np.where(a.any(0))[0]          # por encima del ronin
    if len(c) and c[-1] - c[0] > 24: mal.append(x)
print(maq, len(f), "fotos, con restos", len(mal)); mal and hoja(sys.argv[1] + ".rastro.png", mal[:6])
