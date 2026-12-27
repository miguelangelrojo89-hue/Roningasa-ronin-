"""Arranque en un 48 K, la espera con el altavoz y la cinta bloque a bloque. Uso: arranque.py CINTA"""
from z80 import *
import build
tap = sys.argv[1]; S, m0, (ay, sy), scr = carga(tap)
m = bytearray(m0); m[0xFFFF] = 0x5B; m[0x5D00:0x8B8E] = b"\x77" * (0x8B8E - 0x5D00)
r = corre(m, "break 0x%x\npc 0x8b8e\nrun\ndump /h rom 0x8a00 0x8bff 32\ndump /h rom 0xffe0 0xffff 32\n" % S["_main"], tap + ".r"); a = trozos(r, 0x8A00, 512)[0]; b = trozos(r, 0xFFE0, 32)[0]
assert a[:257] == b"\x8b" * 257, "tabla de IM 2"; assert a[0x18B] == 0xC3 and a[0x18C] | a[0x18D] << 8 == S["_isr"]; assert b[31] in (0x5B, 0); assert a[S["_ay"] - 0x8A00] == 0 and a[S["_tics"] - 0x8A00] == 0; print("arranque bien")
m = bytearray(m0); m[0x100:0x110] = (b"\x31\x00\x5d\x3e\x02\xcd" + w(S["_espera"]) + b"\x18\xfe").ljust(16, b"\0"); m[S["_ult"]] = 7; T = S["_tics"]; m[T] = 7; ia = T + 2; m[ia:ia + 4] = w(1000) + w(500)
r = corre(m, "break 0x108\npc 0x100\nstep 4000\nset memory rom 0x%x 8\nstep 4000\nset memory rom 0x%x 9\nrun\nstate\n" % (T, T), tap + ".e"); assert re.search(r"Breakpoint|breakpoint", r) and "0x0108" in r, r[-600:]; print("la espera acaba cuando toca")
d = open(tap, "rb").read(); p = 0; q = []
while p < len(d):
    n = d[p] | d[p + 1] << 8; b = d[p + 2:p + 2 + n]; x = 0
    for c in b: x ^= c
    assert len(b) == n and x == 0; q.append(b[:-1]); p += 2 + n
assert [b[0] for b in q] == [0, 255, 0, 255, 0, 255, 255]
for h, c in ((0, 1), (2, 3), (4, 5)): assert q[h][12] | q[h][13] << 8 == len(q[c]) - 1 and len(q[h]) == 18
assert q[4][14] | q[4][15] << 8 == build.INI and q[5][1:] == m0[build.INI:build.INI + len(q[5]) - 1] and q[6][1:] == ay and q[3][1:] == scr
largo = m0[build.INI:build.INI + 200]; assert w(len(ay)) in largo; t = sum((8063 if b[0] == 0 else 3223) * 2168 + 8 * (len(b) + 1) * 2565 for b in q); print("cinta bien:", len(q), "bloques; carga en %d s en un 48 K" % ((t - (3223 * 2168 + 8 * len(q[6]) * 2565)) / 3.5e6 + 4), "y %d s en un 128" % (t / 3.5e6 + 4))
