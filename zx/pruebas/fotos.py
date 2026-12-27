"""Fotos de una partida automatica en el simulador. Uso: fotos.py CINTA(-DSIMULA -DAUTO=n -DNIVEL0=n) SALIDA.png FOTOGRAMA..."""
import sys
from z80 import *
tap, sal, f = sys.argv[1], sys.argv[2], sorted(map(int, sys.argv[3:])); S, m, _, _ = carga(tap)
m[S["_leetec"]] = 0xC9; m[0x100:0x106] = b"\x31\x00\x5d\xc3" + w(S["_main"])
o = "break 0x%x\npc 0x100\nrun\n" % S["_repon"]; k = 0
for x in f: o += "run\n" * (x - k) + VOLCADO; k = x
r = corre(m, o, sal); v = trozos(r, 0x4000, 6912); W = 3; im = Image.new("RGB", (W * 520, -(-len(v) // W) * 392), (70, 70, 70)); print(len(v), "fotos")
for i, x in enumerate(v): im.paste(imagen(x), (i % W * 520, i // W * 392))
im.save(sal)
