"""Junta pantallas .scr en una imagen. Uso: hoja.py SALIDA.png COLUMNAS ESCALA archivo.scr..."""
from z80 import *
sal, W, z, f = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; im = Image.new("RGB", (W * (256 * z + 8) - 8, -(-len(f) // W) * (192 * z + 8) - 8), (60, 60, 70))
for i, x in enumerate(f): im.paste(imagen(open(x, "rb").read(), z), (i % W * (256 * z + 8), i // W * (192 * z + 8)))
im.save(sal)
