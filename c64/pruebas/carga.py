"""Prueba la cabecera del .prg en sim65: arranca, descomprime y se compara la memoria entera con la imagen original. Tambien relee el .d64 siguiendo sus sectores. Uso: python3 -B carga.py CARPETA (la de build.py)"""
import os, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src")
import build as B
C = sys.argv[1] + "/" + B.NOM; im = bytearray(open(C + ".img", "rb").read()); prg = open(C + ".prg", "rb").read(); assert prg[:2] == b"\x01\x08"
# el mismo programa, pero al llegar a ARRANQUE salta a una rutina que vuelca la memoria: se pone en 0200, fuera de la imagen
n = len(im); saca = bytes([0xA9, n & 255, 0xA2, n >> 8, 0x20, 0xF7, 0xFF, 0xA9, 0, 0x20, 0xF9, 0xFF]); pila = bytes([0x00, 0x09, 1, 0]); b = bytearray(0x801 - 0x200) + prg[2:]; b[:len(saca)] = saca; b[0x80:0x84] = pila
p = prg.index(bytes([0xA9, 0x35, 0x85, 0x01, 0x4C, 0x00, 0x09])) + 4; q = p - 2 + 0x801 - 0x200; b[q:q + 3] = bytes([0x4C, 0x00, 0x02]); ini = 0x80D
t = tempfile.mkdtemp() + "/c"; pre = bytes([0xA9, 0x80, 0x85, 0x02, 0xA9, 0x02, 0x85, 0x03, 0x4C, ini & 255, ini >> 8]); b[0x90:0x90 + len(pre)] = pre
open(t, "wb").write(b"sim65" + bytes([2, 0, 2, 0x00, 0x02, 0x90, 0x02]) + b); r = subprocess.run(["sim65", "-c", t], capture_output=True); s = r.stdout; assert s[:n] == bytes(im), (len(s), n, r.stderr[:200], next((hex(i + 0x900) for i in range(min(n, len(s))) if s[i] != im[i]), None))
print("descomprime bien: %d bytes" % n)
d = open(C + ".d64", "rb").read(); sec = lambda t: 21 if t < 18 else 19 if t < 25 else 18 if t < 31 else 17; pos = lambda t, s: 256 * (sum(sec(i) for i in range(1, t)) + s); e = pos(18, 1); o = b""; a, z = d[e + 3], d[e + 4]; v = set()
while a: assert (a, z) not in v and z < sec(a); v.add((a, z)); q = pos(a, z); o += d[q + 2:q + 256 if d[q] else q + d[q + 1] + 1]; a, z = d[q], d[q + 1]
assert len(d) == 174848 and o == prg and d[e + 30] + 256 * d[e + 31] == len(v); print("disco bien: %d bloques, %s" % (len(v), d[e + 5:e + 21].replace(b"\xa0", b"").decode()))
