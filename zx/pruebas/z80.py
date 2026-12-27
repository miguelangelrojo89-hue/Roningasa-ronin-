"""Ayudas para las pruebas: pasa el programa ya compilado por el simulador de Z80 (sz80, de sdcc-ucsim) y convierte su memoria en imagen."""
import os, pickle, re, subprocess, sys
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src")
w = lambda v: bytes([v & 255, v >> 8 & 255])
def carga(tap):
    S, im, ay, scr = pickle.load(open(tap + ".img", "rb")); return S, bytearray(im), ay, scr
def estaticas(tap): return {x[2]: int(x[1], 16) for x in re.finditer(r"^\s+([0-9A-F]{6,8})\s+\d+ (_\w+):", open(tap + ".rst").read(), re.M)}
def corre(m, ordenes, tmp):
    with open(tmp + ".ihx", "w") as f:
        for a in range(0, 65536, 32): d = bytes([32, a >> 8, a & 255, 0]) + bytes(m[a:a + 32]); f.write(":" + d.hex().upper() + "%02X\n" % (-sum(d) & 255))
        f.write(":00000001FF\n")
    return subprocess.run(["sz80", "-tZ80"], input='set error stack off\nfile "%s.ihx"\n' % tmp + ordenes + "quit\n", capture_output=True, text=True, timeout=300).stdout
def trozos(o, a, n):
    """todas las veces que se volco desde a, n bytes (lineas de 32)"""
    q = [re.findall(r"0x%04x ((?:[0-9a-f]{2} )+)" % x, o) for x in range(a, a + n, 32)]; return [b"".join(bytes.fromhex(l[k]) for l in q)[:n] for k in range(min(map(len, q)))]
def imagen(v, z=2):
    b = np.unpackbits(np.frombuffer(v[:6144], np.uint8)).reshape(192, 256); b = b[[(y & 7) << 3 | (y >> 3 & 7) | y & 192 for y in range(192)]] if 0 else np.stack([b[((y & 7) << 8 | (y >> 3 & 7) << 5 | (y >> 6) << 11) // 32] for y in range(192)])
    a = np.frombuffer(v[6144:6912], np.uint8).reshape(24, 32).repeat(8, 0).repeat(8, 1); import pantallas
    return Image.fromarray(pantallas.COL[np.where(b, a & 7, a >> 3 & 7) + 8 * (a >> 6 & 1)].astype(np.uint8)).resize((256 * z, 192 * z), 0)
VOLCADO = "dump /h rom 0x4000 0x5aff 32\n"
def arranque(S, pc): return "set reg 0\n" if 0 else ""
