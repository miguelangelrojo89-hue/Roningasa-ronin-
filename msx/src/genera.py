"""Datos del juego para el MSX: dibujos, casillas, letras, niveles, pantallas y musica, comprimidos -> datos.inc, datos.h y aydatos.inc"""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); sys.path.insert(1, os.path.join(AQ, "../../cpc/src"))
import numpy as np
import dibujos as D, pantallas
C = D.modulo("gencpc", "../../cpc/src/genera.py"); Q = D.modulo("pitzx", "../../zx/src/pitidos.py"); Q.RELOJ = 1789772
FINAS = dict(M="##...## ###.### ####### ##.#.## ##...## ##...## ##...##", N="##...## ###..## ####.## ##.#### ##..### ##...## ##...##", V="##...## ##...## ##...## ##...## .##.## ..###.. ...#...", W="##...## ##...## ##...## ##.#.## ####### ###.### ##...##")
def escribe(n, t):
    f = os.path.join(AQ, n)
    if not os.path.exists(f) or open(f).read() != t: open(f + ".%d" % os.getpid(), "w").write(t); os.replace(f + ".%d" % os.getpid(), f)
def db(b, n=24): return ["\t.db " + ",".join(map(str, b[i:i + n])) for i in range(0, len(b), n)]
def bloques():
    """todo lo que va al cartucho menos la musica: nombre -> bytes"""
    b = {}; po, fi = D.poses(), D.fijos(); b["POSES"] = b"".join(d for _, d in po); b["SPRI"] = C.lz(b"".join(d for _, d in fi)); b["BALD"] = D.casillas(); b["SHOF"], b["SHOT"] = D.jefe()
    b["PAR"] = bytes(D.LET[c] for p in D.PARES for c in p); f = C.fuente(); b["FUENTE"] = b"".join(bytes((v & 255, v >> 8)) for v in (f.get(chr(c), 0) for c in range(32, 91)))
    b["FINAS"] = bytes(int(x.ljust(8, "0"), 2) for v in FINAS.values() for x in v.replace(".", "0").replace("#", "1").split()); b["NIVELES"] = C.lz("".join("".join(l) for l in C.niveles()).encode())
    b["MENUP"], b["MENUC"] = map(C.lz, pantallas.empaqueta(pantallas.menu())); b["PORP"], b["PORC"] = map(C.lz, pantallas.empaqueta(pantallas.carga()))
    h = ["#define D_%s %d" % (n.upper(), k) for k, (n, _) in enumerate(po)] + ["#define B_%s %d" % (n.upper(), k) for k, n in enumerate(D.BALD)] + ["#define S_%s %d" % (n, k) for k, (n, _) in enumerate(Q.S.EFECTOS)] + ["#define NPAR %d" % len(D.PARES), "extern const unsigned char FINAS[];"]
    assert len(D.PARES) <= 48; return b, h
def ay(base):
    b, sim = Q.ay(base); escribe("aydatos.inc", "; generado por genera.py\n" + "\n".join("%s = 0x%04X" % x for x in sim.items()) + "\n" + "\n".join(db(b)) + "\n"); return len(b)
def todo(musica):
    """musica: el reproductor con sus datos, ya montado para la RAM; detras van las posturas y las casillas"""
    b, h = bloques(); ram = musica + b["POSES"] + b["BALD"]; n = len(musica); en = "_POSES == 0x%04X\n_BALD == 0x%04X\nLARGO = %d\n" % (0xC002 + n, 0xC002 + n + len(b.pop("POSES")), len(ram)); b.pop("BALD"); b["RAMLZ"] = C.lz(ram); escribe("datos.inc", "; generado por genera.py\n" + en + "\n".join("\n".join(["_%s::" % k] + db(v)) for k, v in b.items()) + "\n"); escribe("datos.h", "/* generado por genera.py */\n" + "\n".join(h) + "\n"); return {k: len(v) for k, v in b.items()}, len(ram)
