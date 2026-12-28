"""Datos del juego para el Oric: dibujos, casillas, letras, niveles, menu y sonido -> datos.h (C), datos.inc, graficos.inc y sonido.inc (ensamblador)"""
import hashlib, os, pickle, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import dibujos as D
C = D.modulo("gencpc", "../../cpc/src/genera.py"); S = D.modulo("sonidocpc", "../../cpc/src/sonido.py"); lz = C.lz
def escribe(n, t):
    f = os.path.join(AQ, n)
    if not os.path.exists(f) or open(f).read() != t: open(f, "w").write(t)
def byt(b, n=24): return ["\t.byte " + ",".join(map(str, b[i:i + n])) for i in range(0, len(b), n)]
def recuerda(nom, f, *de):
    q = os.path.join(tempfile.gettempdir(), "roninoric_%s_%s" % (nom, hashlib.md5(b"".join(open(os.path.join(AQ, x), "rb").read() for x in de)).hexdigest()))
    if not os.path.exists(q): d = pickle.dumps(f()); open(q, "wb").write(d)
    return pickle.loads(open(q, "rb").read())
def menus(): import pantallas; return [lz(x) for x in pantallas.menu()]
def letras():
    f = bytearray(D.fuente()); f[63 * 8:] = bytes([0, 62, 62, 62, 62, 62, 0, 0]); f[62 * 8:63 * 8] = bytes([0, 0, 0, 8, 0, 0, 0, 0]); return bytes(f)      # _ y ^: la barra de vida del Shogun, llena y vacia
def bloques():
    """datos que van con su nombre; los dibujos, aparte"""
    b = {}; b["BALD"] = b"".join(D.bald(k) for k in D.B); car = [D.C[k] for k in D.B]; b["CARS"] = "".join(car).encode(); b["DURA"] = bytes((c in D.SOLIDAS) | (c in "H-") << 1 | (c == "H") << 2 for c in car)
    niv = [lz("".join(l).encode()) for l in C.niveles()]; b["NIVELES"] = b"".join(niv); b["LARGOS"] = bytes(x for n in niv for x in (len(n) & 255, len(n) >> 8)); f = C.fuente(); b["FUENTE"] = b"".join(bytes((v & 255, v >> 8)) for v in (f.get(chr(c), 0) for c in range(32, 91)))
    b["TITULO"], b["PAISAJE"] = recuerda("menu", menus, "pantallas.py")
    h = ["#define B_%s %d" % (n.upper(), i) for i, n in enumerate(D.BALD)] + ["#define S_%s %d" % (n, i) for i, (n, _) in enumerate(S.EFECTOS)]; spr = []
    for n, s, ds in D.dibujos():
        ds = (ds * 3)[:3] if len(ds) != 2 else (ds[0], ds[1], ds[1]); h.append("#define D_%s %d" % (n.upper(), len(spr)))
        for d in ds: w, x = D.columnas(s, d); spr.append((w, len(s), x))
    return b, h, spr
def sonido(tope):
    """los datos del AY del CPC, pegados al final de la memoria libre"""
    n = len(S.banco(0x4000)[0]); b, sim = S.banco(tope - n); escribe("sonido.inc", "; generado por genera.py\n" + "\n".join("%s = %d" % x for x in sim.items()) + '\n\t.segment "SONIDO"\n' + "\n".join(byt(b)) + "\n"); return tope - n, n
def todo(tope):
    b, h, spr = bloques(); escribe("datos.h", "/* generado por genera.py */\n" + "\n".join(h) + "\n"); escribe("datos.inc", "; generado por genera.py\nNBAL = %d\nFUERA = %d\n" % (len(D.BALD), D.BALD.index("col1")))
    o = ["; generado por genera.py", "\t.rodata", "\t.export SPRL, SPRH, SPRW, SPRA"]; ya = {}; q = []
    for w, a, x in spr:
        if x not in ya: ya[x] = "s%d" % len(ya); o += [ya[x] + ":"] + byt(x)
        q.append(ya[x])
    o += ["SPRL:"] + ["\t.byte <" + x for x in q] + ["SPRH:"] + ["\t.byte >" + x for x in q] + ["SPRW:"] + byt([x[0] for x in spr]) + ["SPRA:"] + byt([x[1] for x in spr])
    for k, v in b.items(): o += ["\t.export _%s" % k, "_%s:" % k] + byt(v)
    o += ['\t.segment "LETRAS"'] + byt(letras()); escribe("graficos.inc", "\n".join(o) + "\n"); t = {k: len(v) for k, v in b.items()}; t["dibujos"] = sum(map(len, ya)) + 4 * len(spr); ini, n = sonido(tope); t["sonido"] = n; return t, ini
if __name__ == "__main__": print(todo(0x9900))
