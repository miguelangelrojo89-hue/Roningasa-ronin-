"""Cuanto tarda cada cosa en openMSX: la carga de cada nivel y los fotogramas de juego (cincuentavos perdidos por nivel, con teclas al azar). Uso: tiempos.py CARTUCHO [MAQUINA]"""
from omsx import *
import random, sys
rom = sys.argv[1]; S = simbolos(rom); po = lambda n, v, m=0: "poke %d %d;" % (S["_" + n] + m, v); random.seed(3)
g = [(.1, "".join("debug set_bp 0x%X {} {di \"%s [machine_info time]\"};" % (S[n], n[1:]) for n in ("_load", "_negro", "_vdp", "_marcador", "_enciende", "_pinta") if n in S)), (14, "baja 8 1"), (14.2, "sube 8 1")]; t = 16
for n in range(20):
    g.append((t, 'di "nivel %d 0";' % n + po("lives", 90) + po("lvl", n - 1 & 255) + po("state", 1) + po("wc", 74)))
    if n == 19: g.append((t + 5, 'di "fase 3 0";' + po("bphase", 2) + po("bhp", 5)))
    u = t + 1.6
    while u < t + (9 if n == 19 else 5): b = random.choice((16, 128, 32, 64, 1, 33, 129, 17)); g += [(u, "baja 8 %d" % b), (u + .3, "sube 8 %d" % b)]; u += .32
    t += 9.5 if n == 19 else 5.5
g.append((t, "exit")); r = [x.split() for x in corre(rom, g, *sys.argv[2:3], fotos=False)]; niv = None; d = {}
for q in r:
    if q[0] in ("nivel", "fase"): niv = int(q[1]) + (100 if q[0] == "fase" else 0); d[niv] = []
    elif niv is not None: d[niv].append((q[0], float(q[1])))
for n, l in d.items():
    p = [x for k, x in l if k == "pinta"]; e = [round((b - a) * 50) for a, b in zip(p, p[1:]) if b - a < .4]; c = [(k, x) for k, x in l if k != "pinta"][:6]
    print("nivel %3d  carga: %s | fotogramas %d, de mas de 1/50: %d" % (n + 1, " ".join("%s %.2f" % (k, x - c[0][1]) for k, x in c), len(e), sum(x > 1 for x in e)))
