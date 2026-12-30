"""Datos del juego del Enterprise: dibujos sin compilar, baldosas, letras, tablas; y los segmentos FE (musica) y FF (pantallas, paisajes y niveles)."""
import os, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from graficos import *
import paisajes as P
CG = cpc("genera"); S = cpc("sonido")
NEGRO, LPTA, NLIN, HUD = 0, 128, 203, 30                      # en FE: 128 bytes de pantalla negra y dos tablas de 203 lineas
LPTB = LPTA + 16 * NLIN; MUS = 0xC000 + LPTB + 16 * NLIN; assert LPTB < 4096
def lz(d):
    b = os.path.join(tempfile.gettempdir(), "ronin_ep_lz")
    if not os.path.exists(b): subprocess.run(["gcc", "-O2", "-w", os.path.join(AQ, "../../c64/src/lz.c"), "-o", b], check=True)
    r = subprocess.run([b], input=bytes(d), capture_output=True, check=True).stdout; assert CG.deslz(r) == bytes(d); return r
def lpb(n, modo, lm, rm, dir1=0, pal=()): return bytes([(256 - n) & 255, modo, lm, rm, dir1 & 255, dir1 >> 8, 0, 0]) + bytes(pal).ljust(8, b"\0")
def cola(sobran):
    """lo que va detras de las lineas de dibujo: borde (la primera avisa al Z80), sincronismo y borde de arriba. 312 lineas en total"""
    ab = sobran // 2 - 5; return [lpb(1, 0x92, 63, 0), lpb(ab, 0x12, 63, 0), lpb(3, 0x10, 63, 0), lpb(4, 0x10, 6, 63), lpb(1, 0x10, 63, 32), lpb(sobran - 9 - ab, 0x13, 63, 0)]
def negro(): q = [lpb(100, 0x12, 63, 0), lpb(95, 0x12, 63, 0)] + cola(117); assert len(q) == 8; return b"".join(q)
def fina():
    """la letra de 5 x 7 del Oric, con el trazo doble"""
    s = importlib_oric().L57.replace("\n", "|").split("|"); o = bytearray()
    for g in s:
        c = [int(x, 16) for x in g.split()]
        for r in range(8): v = sum(64 >> i for i in range(5) if c[i] >> r & 1) if r < 7 else 0; o.append(v | v >> 1)
    return bytes(o)
def importlib_oric():
    import importlib.util; s = importlib.util.spec_from_file_location("oric_dib", os.path.join(AQ, "../../oric/src/dibujos.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def sonidos(base):
    """la musica y los efectos del Amstrad, con los periodos del Dave (el doble de finos)"""
    S.periodo = lambda m: min(4095, max(1, round(125000 / (440 * 2 ** ((m - 69) / 12)))))
    S.EFECTOS = [(n, [(c, p, [(v, r, *(lambda q: (q & 255, q >> 8))(min(4096, 2 * (a | b << 8)))) for v, r, a, b in f]) for c, p, f in l]) for n, l in S.EFECTOS]
    return S.banco(base)
def comunes(s, cla):
    """los dos bytes enteros mas repetidos del dibujo: a derecha en punto par e impar, y a izquierda"""
    o = []
    for inv in range(1 if cla == 3 else 2):
        for cor in range(2):
            n = {}
            for r in s:
                r = [max(0, int(v)) for v in (r[::-1] if inv else r)]; r = [0] * cor + r + [0] * (2 - cor)
                for a, b in zip(r[::2], r[1::2]):
                    if a and b and not (cla == 1 and 13 in (a, b)): v = dos(a, b); n[v] = n.get(v, 0) + 1
            q = sorted(n, key=lambda v: (-n[v], v)) + [0, 0]; o += q[:2]
    return (o + [0] * 4)[:8]
def suma(b):
    c = 0
    for x in b: q = (c & 255) + x; h = (c >> 8) + (q >> 8) & 255; c = ((h << 1 | h >> 7) & 255) << 8 | q & 255
    return c
def db(b, n=24): b = bytes(b); return "\n".join("\t.db " + ",".join(map(str, b[i:i + n])) for i in range(0, len(b), n))
def todo():
    ds = dibujos(); mus, sim = sonidos(MUS); assert MUS + len(mus) <= 0x10000, len(mus); cub = {255: bytearray(), 253: bytearray()}; TOPE = {255: 16384, 253: 16384 - 13860}; sit = {}
    def mete(k, d):                                      # al FF, y lo que no quepa, detras de la segunda pantalla, en el FD
        b = 253 if len(cub[253]) + len(d) <= TOPE[253] and k[0] in 'PC' and k != 'CMENU' else 255; sit[k] = (65536 - TOPE[b] + len(cub[b]), b); cub[b] += d; return len(d)
    t = {"menu": mete("MENU", lz(crudo(P.menu())))}; d, bias, pfin = P.victoria(); t["fin"] = mete("FIN", lz(crudo(d))); t["arena"] = mete("ARENA", lz(crudo(P.arena())))
    for i, (n, f, c) in enumerate(P.PAISAJES): t[n] = mete(("P", i), lz(crudo(f()))); mete(("C", i), c)
    for i, c in enumerate(P.CIELO_ARENA): mete(("CA", i), c)
    mete("CMENU", P.CIELO_MENU); mete("SOL", P.SOL_MENU)
    niv = [lz("".join(r.ljust(32) for r in l).encode()) for l in CG.niveles()]; t["niveles"] = sum(map(len, niv))
    print("segmento FE %d," % (MUS - 0xC000 + len(mus)), {k: "%d de %d" % (len(v), TOPE[k]) for k, v in cub.items()}, t, file=sys.stderr); assert all(len(v) <= TOPE[k] for k, v in cub.items())
    i, h = [], []
    for k, v in sim.items(): i.append("%s = 0x%04X" % (k, v))
    i.append("_fina::\n" + db(fina())); i.append("_TRUENO::\n" + db(P.TRUENO)); i.append("_BALD::")
    for k, s in zip(BALD, baldosas()): i.append(db(crudo(s), 33) + "\t; " + k); h.append("#define B_%s %d" % (k.upper(), BALD.index(k)))
    i.append("\t.area _ARR\n_DIB::"); n = 0                                   # ancho y alto en puntos, clase, y los puntos de dos en dos (0 = nada)
    for k, s, c in ds:
        i.append("\t.db %d,%d,%d,%s\n" % (len(s[0]), len(s), c, ",".join(map(str, comunes(s, c)))) + db([max(0, r[x]) << 4 | max(0, r[x + 1]) for r in s for x in range(0, len(r), 2)]) + "\t; " + k)
        if k[0] == "O": h.append("#define D_%s %d" % (k.upper(), n)); n += 1
        elif k == "P_trepa1": h.append("#define D_P_TREPA1 %d\n#define D_P_TREPA2 %d" % (n, n + 1)); n += 2
        else: h.append("#define D_%s %d" % (k.upper(), n)); n += 2
    i.append("\t.db 0\n\t.area _BAJO"); h.append("#define NDIB %d" % n); assert n <= 40, n
    h += ["#define S_%s %d" % (n, k) for k, (n, _) in enumerate(S.EFECTOS)]; q = lambda k: "{%d,%d}" % sit[k]; h.append("typedef struct{ u16 d; u8 s; } Sitio;"); i.append("_NIVEL::\n\t.dw " + ",".join("nv%d" % n for n in range(19))); i += ["nv%d:\n" % n + db(x) for n, x in enumerate(niv)]
    h.append("static const Sitio PAISAJE[%d]={%s},CIELO[%d]={%s},CIELOA[3]={%s};" % (len(P.PAISAJES), ",".join(q(("P", i)) for i in range(len(P.PAISAJES))), len(P.PAISAJES), ",".join(q(("C", i)) for i in range(len(P.PAISAJES))), ",".join(q(("CA", i)) for i in range(3))))
    h.append("static const Sitio " + ",".join("%s=%s" % (a, q(b)) for a, b in dict(DMENU="MENU", DFIN="FIN", DARENA="ARENA", DCMENU="CMENU", DSOL="SOL").items()) + ";")
    h.append("static const u8 SUELO[%d][3]={%s},FASE[3][3]={%s},PFIN[8]={%s};" % (len(SUELO), ",".join("{%d,%d,%d}" % x for x in SUELO), ",".join("{%d,%d,%d}" % x for x in FASES), ",".join(map(str, pfin))))
    h.append("#define YTRUENO %d\n#define NTRUENO %d" % (P.YTRUENO, len(P.TRUENO))); h.append("#define BIASFIN %d\n#define BIAS %d\n#define NPAIS %d\n#define NSUELO %d\n#define ALMENU %d\n#define ALFIN %d\n#define LPTA %d\n#define LPTB %d\n#define NLIN %d" % (bias, BIAS, len(P.PAISAJES), len(SUELO), P.ALMENU, P.ALFIN, LPTA, LPTB, NLIN))
    for n, c in dict(BLANCO=(7, 7, 3), AMARI=(7, 7, 1), NARAN=(7, 4, 0), PIEL=(7, 5, 2), VERDE=(2, 7, 1), ROJO=(7, 1, 0), CELES=(2, 7, 3), CLARO=(6, 6, 3), GRIS=(4, 5, 2), CREMA=(7, 7, 2), ORO=(7, 6, 0), VERDE2=(1, 5, 1), SANGRE=(3, 0, 0), AZUL=(1, 4, 3), NAVY=(0, 0, 1), NAVY2=(0, 1, 1)).items(): h.append("#define C_%s %d" % (n, color(*c)))
    h.append("static const u8 COLA[96]={%s};" % ",".join(map(str, b"".join(cola(312 - NLIN + 6)))))
    for f, x in (("datos.inc", i), ("datos.h", h), ("negro.inc", [db(negro(), 16)])):
        x = "\n".join(x) + "\n"; f = os.path.join(AQ, f)
        if not os.path.exists(f) or open(f).read() != x: open(f, "w").write(x)
    return bytes(mus), bytes(cub[255]), bytes(cub[253])
if __name__ == "__main__": todo()
