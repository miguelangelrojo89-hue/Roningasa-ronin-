"""Datos del juego para el Spectrum: dibujos con mascara y desplazados, casillas, letras, niveles y menu comprimidos, sonido -> datos.inc, datos.h y aydatos.inc"""
import importlib.util, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ); sys.path.insert(1, os.path.join(AQ, "../../cpc/src"))
import dibujos as D, pantallas, pitidos
_s = importlib.util.spec_from_file_location("gencpc", os.path.join(AQ, "../../cpc/src/genera.py")); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
# letras que en 3 x 5 se confunden: aqui a 7 x 7
FINAS = dict(M="##...## ###.### ####### ##.#.## ##...## ##...## ##...##", N="##...## ###..## ####.## ##.#### ##..### ##...## ##...##", V="##...## ##...## ##...## ##...## .##.## ..###.. ...#...", W="##...## ##...## ##...## ##.#.## ####### ###.### ##...##")
def escribe(n, t):
    f = os.path.join(AQ, n)
    if not os.path.exists(f) or open(f).read() != t: open(f + ".%d" % os.getpid(), "w").write(t); os.replace(f + ".%d" % os.getpid(), f)
def db(b, n=24): return ["\t.db " + ",".join(map(str, b[i:i + n])) for i in range(0, len(b), n)]
def todo():
    i, h, tam = [], [], {}; ds = D.dibujos(); tab = ["_SPR::"]; hechos = {}; t = 0
    for j, (n, s, des) in enumerate(ds):
        r = {}
        for d in des:
            b, w = D.datos(s, d)
            if b not in hechos: hechos[b] = "d%d_%d" % (j, d); i += [hechos[b] + ":"] + db(b); t += len(b)
            r[d] = hechos[b], w
        for d in (0, 2, 4, 6): e = min(r, key=lambda x: (abs(x - d), x)); tab.append("\t.dw %s\n\t.db %d,%d" % (*r[e], len(s)))
        h.append("#define D_%s %d" % (n.upper(), j))
    i += tab; tam["dibujos"] = t + 16 * len(ds); i.append("_BALD::")
    for k, n in enumerate(D.BALD): b = b"".join(D.bits(r) for r in D.B[n]).ljust(12, b"\0"); i += db(b); h.append("#define B_%s %d" % (n.upper(), k))
    tam["casillas"] = 12 * len(D.BALD); f = C.fuente(); i.append("_FUENTE::\n\t.dw " + ",".join(str(f.get(chr(c), 0)) for c in range(32, 91))); i += ["CUALES:\t.ascii '%s'" % "".join(FINAS), "FINAS:"] + db(bytes(int(x.ljust(8, "0"), 2) for v in FINAS.values() for x in v.replace(".", "0").replace("#", "1").split()))
    niv = C.lz("".join("".join(l) for l in C.niveles()).encode()); i += ["_NIVELES::"] + db(niv); tam["niveles"] = len(niv)
    bit, at = pantallas.menu(); me = C.lz(pantallas.lineal(bit[:144]) + at[:18].tobytes()); i += ["_MENU::"] + db(me); tam["menu"] = len(me)
    o, n = pitidos.altavoz(); i += o; tam["altavoz"] = n
    h += ["#define S_%s %d" % (n, k) for k, (n, _) in enumerate(pitidos.S.EFECTOS)]
    for n, l in (("datos.inc", i), ("datos.h", h)): escribe(n, "%s generado por genera.py%s\n" % ((";", "") if n[-1] == "c" else ("/*", " */")) + "\n".join(l) + "\n")
    return tam
def ay(base):
    b, sim = pitidos.ay(base); escribe("aydatos.inc", "; generado por genera.py\n" + "\n".join("%s = 0x%04X" % x for x in sim.items()) + "\n" + "\n".join(db(b)) + "\n"); return len(b)
if __name__ == "__main__": print(todo(), "AY", ay(0xC300))
