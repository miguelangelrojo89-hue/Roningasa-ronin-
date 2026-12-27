"""Ciclos por fotograma del juego en sim65 (sin la interrupcion). Uso: python3 -B tiempos.py CARPETA_DE_SIM (la que deja sim.py con DONDE=...)"""
import re, subprocess, sys
def c(*a): return int(re.search(r"(\d+) cycles", subprocess.run(["sim65", "-c", sys.argv[1] + "/sim", "m", *map(str, a)], capture_output=True, text=True).stdout)[1])
for l in (0, 3, 8, 14, 18, 19): z = c(l, 0, 3); print("nivel %2d: reglas %5d, todo %5d (de ello, repartir sprites %d) ciclos por fotograma; preparar la pantalla %.2f s" % (l + 1, (c(l, 600, 1) - z) / 600, (c(l, 600, 3) - z) / 600, (c(l, 600, 5) - c(l, 600, 3)) / 600, z / 985248))
