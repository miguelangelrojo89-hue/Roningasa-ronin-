"""Lee ronin_enterprise.wav como un casete: solo por los cruces por cero, y compara. Uso: cinta.py CARPETA [ruido velocidad inv]
Es el metodo de lectura de tapeio.cpp de ep128emu, escrito aparte de src/cinta.py."""
import sys, wave
import numpy as np
T = sys.argv[1]; w = wave.open(T + "/ronin_enterprise.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.uint8).astype(float) - 128
if len(sys.argv) > 2:       # como de una cinta de verdad: agudos perdidos, ruido, otra velocidad y polaridad al reves
    x = np.convolve(x, np.hanning(9) / 4, "same"); x = np.interp(np.arange(0, len(x) - 1, float(sys.argv[3])), np.arange(len(x)), x); x = -x if "inv" in sys.argv else x; x += np.random.default_rng(1).normal(0, float(sys.argv[2]), len(x))
niv = np.where(x > 16, 1, np.where(x < -16, -1, 0)); i = np.flatnonzero(niv); s = niv[i]; q = i[np.flatnonzero(np.diff(s)) + 1]; H = np.diff(q).tolist(); k = 0
def periodo():
    global k; k += 2; return H[k - 2] + H[k - 1]
def byte():
    global c; b = 0
    for i in range(8):
        v = int(periodo() < L); b |= v << i; c ^= v << 15
        if c & 0x8000: c ^= 0x0810
        c = (c << 1 | c >> 15) & 0xFFFF
    return b
def busca():
    """guia estable y luego una onda mas larga"""
    global k, L
    while k + 120 < len(H):
        g = H[k:k + 100]; m = sum(g) / 100
        if max(g) > 1.3 * m or min(g) < .7 * m: k += 1; continue
        L = 2 * m; k += 100
        while k + 20 < len(H) and H[k] + H[k + 1] < 1.4 * L: k += 1
        if k + 20 >= len(H): return False      # el tono del final
        k += 2
        if byte() == 0 and byte() == 0x6A: return True
    return False
def bloque():
    global c; n = byte() or 256; c = 0; d = bytes(byte() for _ in range(n)); v = c; assert byte() | byte() << 8 == v, "CRC"; return d
F = []; L = c = 0
while busca():
    n = byte()
    if n == 255: d = bloque(); F.append([d[2:2 + d[1]].decode(), b""])
    else: F[-1][1] += b"".join(bloque() for _ in range(n))
assert [f[0] for f in F] == ["RONIN.COM", "RONIN.DAT"], [f[0] for f in F]
for n, d in F: assert d == open(T + "/" + n, "rb").read(), n
print("cinta leida entera y sin fallos:", [(n, len(d)) for n, d in F], "%.0f segundos" % (len(x) / w.getframerate()), *sys.argv[2:])
