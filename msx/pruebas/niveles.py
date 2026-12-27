"""Recorre el juego entero en openMSX, saltando de nivel en nivel: foto de cada uno, del Shogun en sus tres fases y de la victoria.
Uso: niveles.py CARTUCHO CARPETA [MAQUINA]"""
from omsx import *
import sys
rom, d = sys.argv[1], sys.argv[2]; S = simbolos(rom); os.makedirs(d, exist_ok=True); P = S["_p"]; po = lambda n, v, m=0: "poke %d %d;" % (S["_" + n] + m, v)
T0 = 14 if "MSX1" in (sys.argv[3:4] or ["MSX1"])[0] else 20; g = [(T0, "baja 8 1"), (T0 + .2, "sube 8 1")]; t = T0 + 2.5; f = []
nom = lambda n: f.append("%s/%s.png" % (d, n)) or "foto %s;" % f[-1]
ve = lambda n: po("lives", 9) + po("lvl", n - 1) + po("state", 1) + po("wc", 74)
for n in range(20):
    if n: g.append((t, ve(n)))
    g.append((t + 1.4, nom("nivel%02d" % (n + 1)) + "di [peek %d],[peek %d]" % (S["_lvl"], S["_state"]))); t += 1.6
t += 3
for k in range(3):
    g.append((t, po("lives", 9) + po("bhp", (10, 5, 2)[k]) + po("bphase", k + 1) + po("bst", 0) + po("batk", 20) + po("hud", 1))); g += [(t + .8 + .5 * j, nom("jefe%d%d" % (k + 1, j))) for j in range(4)]; t += 3
g += [(t, po("bhp", 1) + po("state", 0) + po("bst", 3) + po("bt1", 200) + po("bflash", 0) + po("bx0", 15) + po("p", 5) + po("p", 13, 1) + po("p", 1, 4)), (t + .1, "baja 8 1"), (t + .2, "sube 8 1"), (t + 4, nom("victoria") + "di [peek %d],[peek %d]" % (S["_lvl"], S["_state"])), (t + 5, "baja 8 1"), (t + 5.2, "sube 8 1"), (t + 7, nom("menu") + "di [peek %d]" % S["_enMenu"]), (t + 7.2, "exit")]
print(corre(rom, g, *sys.argv[3:4])); hoja(d + "/hoja.png", f[19:], 4, 1)
