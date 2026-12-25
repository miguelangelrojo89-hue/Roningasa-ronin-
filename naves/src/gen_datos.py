"""Crea datos.h para el QL con los mismos dibujos del prototipo (../gen.py). Dos pixeles por byte; 8 = transparente."""
import math, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, ".."))
from gen import S, fuente, COL
o = ["/* generado por gen_datos.py */", "typedef struct{ const u8*d; u8 w,h; } Raw;"]
def bruto(n, f):
    w = len(f[0])
    f = [r + "." * (-len(r) % 2) for r in f]
    b = [(8 if r[i] == "." else COL.index(r[i])) << 4 | (8 if r[i + 1] == "." else COL.index(r[i + 1])) for r in f for i in range(0, len(r), 2)]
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
open(os.path.join(AQ, "datos.h"), "w").write("\n".join(o) + "\n")
