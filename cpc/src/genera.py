"""Datos del juego: dibujos compilados a Z80, pantallas y niveles comprimidos, musica; tablas para el ensamblador (datos.inc) y el C (datos.h)."""
import collections, os, re, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import graficos as G, pantalla, sonido
from graficos import T
def pix(c, der): v = (c & 1) << 7 | (c >> 2 & 1) << 5 | (c >> 1 & 1) << 3 | (c >> 3 & 1) << 1; return v >> der      # modo 0
def dos(a, b): return pix(a, 0) | pix(b, 1)
def filas(s):                                        # -> por fila, lista de (mascara, byte); mascara 255 = nada, 0 = macizo
    return [[((170 if r[i] == T else 0) | (85 if r[i + 1] == T else 0), (0 if r[i] == T else pix(r[i], 0)) | (0 if r[i + 1] == T else pix(r[i + 1], 1))) for i in range(0, len(r), 2)] for r in s]
def compila(fs, fin):
    """BC = columna, SP = tabla de lineas. Devuelve el codigo; acaba saltando a fin"""
    cu = collections.Counter(v for f in fs for m, v in f if m == 0).most_common(2); e = cu[0][0] if cu else 0; d = cu[1][0] if len(cu) > 1 else 0
    o = bytearray([0x11, e, d])
    for f in fs:
        o += b"\xe1"; n = len(f)
        while n and f[n - 1][0] == 255: n -= 1
        if not n: continue
        o += b"\x09"; salta = 0
        for m, v in f[:n]:
            if m == 255: salta += 1; continue
            if salta: o += b"\x23" * salta if salta < 4 else bytes([0x3E, salta, 0x85, 0x6F, 0x8C, 0x95, 0x67]); salta = 0
            if m == 0: o += bytes([0x73]) if v == e else bytes([0x72]) if v == d else bytes([0x36, v])
            else: o += bytes([0x7E, 0xE6, m, 0xF6, v, 0x77])
            salta = 1
    return bytes(o + bytes([0xC3, fin & 255, fin >> 8]))
def crudo(s): return b"".join(bytes(dos(max(int(r[i]), 0), max(int(r[i + 1]), 0)) for i in range(0, len(r), 2)) for r in s)
def lz(d):
    """el formato de _deslz, con el reparto mas corto"""
    n = len(d); sitios = {}; mej = []
    for p in range(n):
        c = {}
        for q in reversed(sitios.get(d[p:p + 2], ())):
            o = p - q; k = 0 if o < 256 else 1
            if k and len(c.get("v", ())) > 400: break
            if k: c.setdefault("v", []).append(q)
            l = 2; a = c.get(k, (0, 0))[0]
            if a and d[p + a:p + a + 1] != d[q + a:q + a + 1]: continue
            while p + l < n and l < 320 and d[p + l] == d[q + l]: l += 1
            if l > a: c[k] = (l, o)
        mej.append([(k, *c[k]) for k in (0, 1) if k in c]); sitios.setdefault(d[p:p + 2], []).append(p)
    co = [0] * (n + 1); el = [None] * n; lit = [0] * (n + 1)
    for p in range(n - 1, -1, -1):
        r = lit[p + 1]; b = (co[p + 1] + (1 if 0 < r < 127 else 2), None)          # suelto: alarga la tira que venga
        for k, L, o in mej[p]:
            for l in {L, *range(2, min(L, 40))} | ({64, 65} if L > 65 else set()):
                v = 2 + k + (1 if l - 2 >= 63 else 0) + co[p + l]
                if v < b[0]: b = (v, (k, l, o))
        co[p], el[p] = b; lit[p] = (r % 127) + 1 if b[1] is None else 0
    o = bytearray(); p = 0
    while p < n:
        if el[p] is None:
            q = p
            while q < n and el[q] is None and q - p < 127: q += 1
            o.append(q - p - 1); o += d[p:q]; p = q
        else:
            k, l, of = el[p]; x = l - 2; o.append(128 | 64 * k | min(x, 63))
            if x >= 63: o.append(x - 63)
            o.append(of & 255)
            if k: o.append(of >> 8)
            p += l
    o.append(127); assert deslz(o) == bytes(d); return bytes(o)
def deslz(s):
    d = bytearray(); p = 0
    while True:
        t = s[p]; p += 1
        if t == 127: return bytes(d)
        if t < 127: d += s[p:p + t + 1]; p += t + 1; continue
        l = t & 63
        if l == 63: l += s[p]; p += 1
        o = s[p]; p += 1
        if t & 64: o |= s[p] << 8; p += 1
        for _ in range(l + 2): d.append(d[-o])
def niveles():
    t = open(os.path.join(G.JU, "data.h")).read(); t = t[t.index("LEVELS[19]"):t.index("static const char SP0")]; f = re.findall(r'"([^"]*)"', t); assert len(f) == 19 * 15 and all(len(x) == 28 for x in f)
    return [f[15 * n:15 * n + 15] for n in range(19)]
def fuente():
    t = open(os.path.join(G.JU, "data.h")).read(); c = re.search(r'FONT_CH\[\]="([^"]*)"', t)[1]; b = [int(x) for x in re.search(r"FONT_BITS\[\]=\{([^}]*)\}", t)[1].split(",")]
    f = dict(zip(c, b)); q = lambda s: int(s.replace(".", "0").replace("#", "1").replace(" ", ""), 2)
    f.update({",": q("... ... ... .#. #.."), ".": q("... ... ... ... .#."), ":": q("... .#. ... .#. ..."), "-": q("... ... ### ... ..."), "Q": q("### #.# #.# ### ..#"), "K": q("#.# #.# ##. #.# #.#"), "W": q("#.# #.# ### ### #.#"), "=": q("... ### ... ### ..."), "+": q("... .#. ### .#. ..."), "'": q(".#. .#. ... ... ...")})
    return f
_memo = {}
def todo(fin):
    if fin in _memo: return _memo[fin]
    ds = G.dibujos(); b7, sim = sonido.banco(0x4000); ban = {4: bytearray(), 5: bytearray(), 7: b7}; sitio = {}
    cosas = [(("s", i), compila(filas(s), fin)) for i, (_, s) in enumerate(ds)]; tam = sum(len(d) for _, d in cosas)
    pan = {"MENU": pantalla.menu(), "FIN": pantalla.victoria(), "ARENA": (pantalla.arena(), None)}
    for k, (d, _) in pan.items(): cosas.append((k, lz(crudo(d))))
    niv = niveles()
    for n, l in enumerate(niv): cosas.append((("n", n), lz("".join(r.ljust(32) for r in l).encode())))
    print("dibujos", tam, "sonido", len(b7), {k: len(d) for k, d in cosas if isinstance(k, str)}, "niveles", sum(len(d) for k, d in cosas if k[0] == "n"), file=sys.stderr)
    for k, d in sorted(cosas, key=lambda x: -len(x[1])):
        b = next(b for b in ((4, 5, 7) if k[0] == "s" and len(k) == 2 else (5, 7, 4)) if len(ban[b]) + len(d) <= 16384); sitio[k] = (0x4000 + len(ban[b]), 0xC0 + b); ban[b] += d
    i, h = [], []
    for k, v in sim.items(): i.append("%s = 0x%04X" % (k, v))
    i.append("_SPR::")
    for j, (n, s) in enumerate(ds): i.append("\t.dw 0x%04X\n\t.db 0x%02X,%d,%d,0,0,0\t; %d %s" % (*sitio["s", j], len(s[0]) // 2, len(s), j, n)); h.append("#define D_%s %d" % (n.upper(), j))
    i.append("_BALD::"); bal = G.baldosas()
    bal = [bal[11 * k:11 * k + 11] for k in range(len(G.BALD))]
    for k, s in zip(G.BALD, bal): i.append("\t.db " + ",".join(map(str, crudo(s))) + "\t; " + k); h.append("#define B_%s %d" % (k.upper(), G.BALD.index(k)))
    f = fuente(); i.append("_FUENTE::\nfuente:\n\t.dw " + ",".join(str(f.get(chr(c), 0)) for c in range(32, 91)))
    i.append("mascl:\n\t.db " + ",".join("%d,%d" % ((170 if k & 4 else 0) | (85 if k & 2 else 0), 170 if k & 1 else 0) for k in range(8)))
    h += ["#define T_%s 0x%02X" % (n, dos(c, c)) for n, c in dict(NEG=0, BLA=1, AMA=2, NAR=3, ROJ=4, AZU=5, CEL=6, MAG=7, VER=8, GRI=10).items()]
    h += ["#define S_%s %d" % (n, k) for k, (n, _) in enumerate(sonido.EFECTOS)]
    h.append("typedef struct{ u16 d; u8 b; } Sitio;"); q = lambda k: "{0x%04X,0x%02X}" % sitio[k]
    h.append("static const Sitio P_MENU=%s,P_FIN=%s,P_ARENA=%s,NIVEL[19]={%s};" % (q("MENU"), q("FIN"), q("ARENA"), ",".join(q(("n", n)) for n in range(19))))
    hw = [0x14, 0x04, 0x15, 0x1C, 0x18, 0x1D, 0x0C, 0x05, 0x0D, 0x16, 0x06, 0x17, 0x1E, 0x00, 0x1F, 0x0E, 0x07, 0x0F, 0x12, 0x02, 0x13, 0x1A, 0x19, 0x1B, 0x0A, 0x03, 0x0B]
    col = lambda p: "{%s}" % ",".join(str(hw[c]) for c in p); pal = G.paletas(); F = G.FIJAS
    # arena: suelo 11-13, fondo 12 y 14; el Shogun 15 (acento), 7 (armadura), 8 (detalle), por fase
    def fase(a, ar, de, mo, luna, m, l): p = F + [m, mo, l, luna, a]; p[7] = ar; p[8] = de; return p
    fas = [fase(20, 2, 6, 1, 4, 13, 26), fase(6, 8, 24, 3, 4, 15, 24), fase(24, 6, 8, 4, 3, 7, 16)]
    h.append("static const u8 TINTAS[%d][16]={%s};" % (len(pal), ",".join(map(col, pal)))); h.append("static const u8 TFASE[3][16]={%s};" % ",".join(map(col, fas))); h.append("static const u8 TMENU[16]=%s,TFIN[16]=%s;" % (col(pan["MENU"][1]), col(pan["FIN"][1])))
    h.append("#define NEGRO 0x14\n#define TBLANCO 0x0B")
    open(os.path.join(AQ, "datos.inc"), "w").write("; generado por genera.py\n" + "\n".join(i) + "\n"); open(os.path.join(AQ, "datos.h"), "w").write("/* generado por genera.py */\n" + "\n".join(h) + "\n")
    _memo[fin] = ban, ds, bal, f; return _memo[fin]
if __name__ == "__main__": b, *_ = todo(0x0103); print({k: len(v) for k, v in b.items()})
