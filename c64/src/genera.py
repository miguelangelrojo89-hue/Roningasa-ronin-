"""Datos del juego para el C64: casillas, letras, niveles, pantallas y sprites -> datos.h (C), datos.inc y datosb.inc (ensamblador). Los sprites y la portada van aparte, a su sitio de la memoria."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import dibujos as D, pantallas as P, sonido
C = D.modulo("gencpc", "../../cpc/src/genera.py")
FINAS = dict(M="##...## ###.### ####### ##.#.## ##...## ##...## ##...##", N="##...## ###..## ####.## ##.#### ##..### ##...## ##...##", V="##...## ##...## ##...## ##...## .##.## ..###.. ...#...", W="##...## ##...## ##...## ##.#.## ####### ###.### ##...##")
def escribe(n, t):
    f = os.path.join(AQ, n)
    if not os.path.exists(f) or open(f).read() != t: open(f, "w").write(t)
def letras():
    """las de 3 x 5 del QL, a doble ancho y 7 lineas; M, N, V y W llevan dibujo propio"""
    f = C.fuente(); o = bytearray()
    for c in range(32, 96):
        c = chr(c)
        if c in FINAS: o += bytes([0] + [int(x.replace(".", "0").replace("#", "1").ljust(8, "0"), 2) for x in FINAS[c].split()]); continue
        v = f.get(c, 0) if c != "/" else int("001001010100100", 2); r = [v >> 12 - 3 * i & 7 for i in range(5)]; b = [sum((3 << 5 - 2 * i if x >> 2 - i & 1 else 0) for i in range(3)) << 1 for x in r]; o += bytes([0] + [b[i] for i in ((0, 1, 1, 2, 3, 3, 4) if c not in ".,:-+'" else (0, 1, 1, 2, 3, 4, 4))])
    return bytes(o)
def recuerda(nom, f, *de):
    """guarda lo que tarda en hacerse (pantallas) mientras no cambien los ficheros de los que sale"""
    import hashlib, pickle, tempfile
    q = os.path.join(tempfile.gettempdir(), "ronin64_%s_%s" % (nom, hashlib.md5(b"".join(open(os.path.join(AQ, x), "rb").read() for x in de)).hexdigest()))
    if not os.path.exists(q): d = pickle.dumps(f()); open(q, "wb").write(d)
    return pickle.loads(open(q, "rb").read())
SPR0 = 16                                              # bloque del primer sprite (C400)
def menus(): m = P.menu(); return dict(zip(("ARENP", "ARENM", "ARENK", "MENUP", "MENUM", "MENUK"), map(C.lz, P.empaqueta(m.copy()) + P.empaqueta(P.titulo(m.copy())))))
def bloques():
    bl, t = D.sprites(); b = {}; b["BALD"] = D.casillas(); b["LETRAS"] = letras(); f = C.fuente(); b["FUENTE"] = b"".join(bytes((v & 255, v >> 8)) for v in (f.get(chr(c), 0) for c in range(32, 91)))
    b["NIVELES"] = C.lz("".join("".join(l) for l in C.niveles()).encode()); b.update(recuerda("menu", menus, "pantallas.py", "dibujos.py"))
    b["TEMAL"] = bytes(x for t_ in D.TEMAL for x in t_); b["FASE"] = bytes(x for f_ in D.FASE for x in f_); q = lambda n: SPR0 + t[n]
    po = [n for k in D.P for n in ((k, "trepa2") if k == "trepa1" else (k, k + "_I"))]; [b.__setitem__("POSE" + a, bytes(q("P%s_%s" % (a, n)) for n in po)) for a in "BFH"]; [b.__setitem__("GUARD" + a, bytes(q("E%s_%s" % (a, k + i)) for k in D.E for i in ("", "_I"))) for a in "BH"]; b["JEFE"] = bytes(0 if not any(bl[t["J%d%d%s" % (n, j, l)]]) else q("J%d%d%s" % (n, j, l)) for n in range(4) for j in range(2) for l in "ABC")
    h = ["#define D_P_%s %d" % (n.upper(), i) for i, n in enumerate(po)] + ["#define B_%s %d" % (n.upper(), i) for i, n in enumerate(D.BALD)] + ["#define S_%s %d" % (n, i) for i, (n, _) in enumerate(sonido.EFECTOS)] + ["#define SP_%s %d" % (n[2:].upper(), q(n)) for n in t if n.startswith("O_")] + ["extern const unsigned char POSEB[],POSEF[],POSEH[],GUARDB[],GUARDH[],JEFE[];"]
    for a in ("COL1", "COL1S", "COL1M"): x = [D.BALD.index(a.replace("1", c, 1).replace("COL", "col").replace("S", "s")) for c in "1AMB"]; assert x == list(range(x[0], x[0] + 4)), (a, x)
    return b, h, b"".join(bl)
def todo():
    b, h, spr = bloques(); escribe("datos.h", "/* generado por genera.py */\n" + "\n".join(h) + "\n"); escribe("datos.inc", "; generado por genera.py\nSPIEL = %d\nSSOMBRA = %d\n" % (D.PIEL, D.SOMBRA)); o = []
    for k, v in b.items(): o += ["\t.export _%s" % k, "_%s:" % k] + ["\t.byte " + ",".join(map(str, v[i:i + 24])) for i in range(0, len(v), 24)]
    n = len(D.BALD); o += ["baldl:\t.repeat %d,I\n\t.byte <(_BALD+I*18)\n\t.endrepeat" % n, "baldh:\t.repeat %d,I\n\t.byte >(_BALD+I*18)\n\t.endrepeat" % n]; p, m, c = recuerda("portada", lambda: P.empaqueta(P.carga()), "pantallas.py", "dibujos.py"); o += ['\t.segment "COLP"', "COLP:"] + ["\t.byte " + ",".join(map(str, c[i:i + 40])) for i in range(0, 1000, 40)]
    escribe("datosb.inc", "; generado por genera.py\n" + "\n".join(o) + "\n"); s = sonido.escribe(); t = {k: len(v) for k, v in b.items()}; t["sonido"] = sum(s.values()); return t, spr, p, m
if __name__ == "__main__": print(todo()[0])
