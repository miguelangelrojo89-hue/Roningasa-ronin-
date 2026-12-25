"""Crea datos.h para el QL con los mismos dibujos del prototipo (../gen.py). Dos pixeles por byte; 8 = transparente."""
import math, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, ".."))
from gen import S, fuente, COL
o = ["/* generado por gen_datos.py */", "typedef struct{ const u8*d; u8 w,h; } Raw;"]
Q128 = "128" in sys.argv[1:]                        # version de 128 K: dibujos comprimidos en datos128.h
def comprime(b):
    """LZ con ventana de 256: n<128 -> n+1 bytes tal cual; n>=128 -> copia de (n-128)+3 desde (byte siguiente)+1 atras"""
    N = len(b); mejor = [(0, None)] * (N + 1)
    for i in range(N - 1, -1, -1):
        op = [(1 + l + mejor[i + l][0], (l, 0)) for l in range(1, min(128, N - i) + 1)]
        for d in range(1, min(256, i) + 1):
            l = 0
            while l < 130 and i + l < N and b[i + l] == b[i + l - d]: l += 1
            op += [(2 + mejor[i + k][0], (k, d)) for k in range(3, l + 1)]
        mejor[i] = min(op, key=lambda x: x[0])
    s, i = [], 0
    while i < N:
        l, d = mejor[i][1]; s += [l - 3 + 128, d - 1] if d else [l - 1] + list(b[i:i + l]); i += l
    r, i = [], 0                                     # se comprueba descomprimiendo
    while i < len(s):
        if s[i] < 128: r += s[i + 1:i + 2 + s[i]]; i += 2 + s[i]
        else:
            for _ in range(s[i] - 125): r.append(r[-s[i + 1] - 1])
            i += 2
    assert r == list(b); return s
def bruto(n, f):
    w = len(f[0])
    f = [r + "." * (-len(r) % 2) for r in f]
    b = [(8 if r[i] == "." else COL.index(r[i])) << 4 | (8 if r[i + 1] == "." else COL.index(r[i + 1])) for r in f for i in range(0, len(r), 2)]
    if Q128: b = comprime(b)
    o.append("static const u8 D_%s[]={%s};" % (n, ",".join(map(str, b))))
    return "{D_%s,%d,%d}" % (n, w, len(f))
def tabla(n, l): o.append("static const Raw %s[]={%s};" % (n, ",".join(l)))
tabla("R_NAVE", [bruto("nave%d" % i, S["nave%d" % i]) for i in range(3)])
tabla("R_FUEGO", [bruto("fuego%d" % i, [r[4:12] for r in S["fuego%d" % i]]) for i in range(3)])
tabla("R_ENE", [bruto("e%d%s" % (i, k), S["e%d%s" % (i, k)]) for i in range(6) for k in "ab"])
tabla("R_JEFE", [bruto("j%d" % i, S["j%d" % i]) for i in range(6)] + [bruto(k, S[k]) for k in ("casco", "shogun")])
tabla("R_PARTE", [bruto(k, S[k]) for k in ("torreta", "nucleo0", "nucleo1", "nucleo2")])
tabla("R_ASTRO", [bruto(k, S[k]) for k in ("p0", "p1", "p2", "p3", "p4", "nube", "nubeM")])
bala = lambda c: [r.replace("c", c) for r in [".ccc.", "ccWcc", "cWWWc", "ccWcc", ".ccc."]]
tabla("R_BALA", [bruto("balaY", bala("Y")), bruto("balaR", bala("R"))])
tabla("R_TIRO", [bruto("tiro", ["W.......W."] + ["YY......YY"] * 4 + ["RR......RR"] * 3)])
o.append("static const u8 LADRILLO[12][8]={%s};" % ",".join("{%s}" % ",".join("01"[c != "K"] for c in r) for r in S["ladrillo"]))
o.append("static const u16 FUENTE[59]={%s};" % ",".join(str(fuente.get(chr(c), 0)) for c in range(32, 91)))
o.append("static const s8 SEN[256]={%s};" % ",".join(str(round(math.sin(i * math.pi / 128) * 127)) for i in range(256)))
import runpy; o.append(runpy.run_path(os.path.join(AQ, "../sonidos/gen.py"))["cabecera"]().strip())
open(os.path.join(AQ, "datos128.h" if Q128 else "datos.h"), "w").write("\n".join(o) + "\n")
