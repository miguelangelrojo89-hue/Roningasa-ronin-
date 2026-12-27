"""Dibujos de El Roningasa Ronin para el Commodore 64. El fondo es un mapa de puntos multicolor (casillas de 4 puntos anchos por 12 lineas, 8 los suelos);
los personajes son sprites superpuestos: uno multicolor para el cuerpo y otros de un color para sombrero y faja. En los dibujos cada letra es un color."""
import importlib.util, os, sys
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def modulo(nom, ruta): s = importlib.util.spec_from_file_location(nom, os.path.join(AQ, ruta)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
Z = modulo("dibzx", "../../zx/src/dibujos.py"); boss_art = Z.boss_art
PAL = np.array([(0, 0, 0), (255, 255, 255), (129, 51, 56), (117, 206, 200), (142, 60, 151), (86, 172, 77), (46, 44, 155), (237, 241, 113), (142, 80, 41), (85, 56, 0), (196, 108, 113), (74, 74, 74), (123, 123, 123), (169, 255, 159), (112, 109, 235), (178, 178, 178)], float)
PIEL, SOMBRA = 10, 11                                  # los dos colores que comparten todos los sprites multicolores
# ---------------------------------------------------------------- casillas. Los numeros desde 16 cambian con el nivel
LET = dict(W=1, r=2, C=3, M=4, V=5, B=6, Y=7, o=8, b=9, R=10, g=11, G=12, v=13, A=14, w=15, L=16, m=17, d=18, E=19, e=20, U=21, u=22)
N = "...."; B = {}
B["nada"] = [N] * 12
B["ladrillo"] = ["LLL.", "mmm.", "mdd.", "....", "L.LL", "m.mm", "d.md", "...."]
B["escalera"] = ["E..e", "EEEe", "E..e", "E..e"] * 3
B["escaleras"] = B["escalera"][:8]
B["cuerda"] = [N] * 2 + ["U.UU", "UuUu", "u.uu"] + [N] * 7
mon = [".YY.", "YWYo", "YooY", "YoYY", "YoYY", "YooY", "oYYo", ".oo."]
B["moneda0"] = mon + [N] * 4; B["moneda1"] = [N] * 4 + mon
B["llave"] = [N] * 2 + [".WW.", "W..Y", "W..Y", ".YY.", "..Y.", "..Y.", ".oY.", "..Y.", ".oY.", ".oY."]
B["puertaC"] = ["oooo", "RRRR", "RrrR", "RrrR", "RrrR", "RRRR", "RRoo", "RRoo", "RRRR", "RrrR", "RrrR", "RRRR"]
B["puertaA"] = ["oooo", "ovvo", "o.vv", "o..v", "o..v", "o..v", "o..v", "o..v", "o..v", "o.vv", "ovvo", "oooo"]
car = ["V" * 12] + ["V" * 12 for _ in range(6)] + ["V" * 12] + ["." * 12] * 4
car = [list(r) for r in car]
for x, l in ((0, "E"), (3, "X"), (6, "I"), (9, "T")):
    for j in range(5):
        for i in range(3):
            if Z.LEX[l][j][i] == "#": car[1 + j + (j > 2)][x + i] = "W"
CART = [int("".join(q), 2) for q in ()]
B["poste"] = [".w.."] * 12
cap = ["wwww", "WWWW", "GwwG"]; f = ".Ww."; pie = ["GwwG", "WWWW", "GGGG"]
B["col1"] = cap + [f] * 6 + pie; B["colA"] = cap + [f] * 9; B["colM"] = [f] * 12; B["colB"] = [f] * 9 + pie
B["pinchos"] = [N] * 4 + ["W...", "W.W.", "w.W.", "w.w.", "wGw.", "wGwG", "wGwG", "GGGG"]
B["roca"] = [".ww.", "wWWw", "wWww", "wwwG", "wGww", "wwGw", "GwwG", "wwGw", "GwwG", "GGwG", "GGGG", ".GG."]
for k in ("roca", "col1", "colA", "colM", "colB"): B[k + "s"] = B[k][:4] + B[k][8:]
B["cana0"] = [".vv.", "vVVV", "gVVg", "vVVg", "vVVg", "vVVg", "vVVg", "vVVg"]; B["cana1"] = ["vVVg"] * 8
# farolillo de papel: 3 cuadros de ancho por 4 de alto
FA = ["....ggggg...", "...ggggggg..", "..rRRRRRRRr.", ".rRRYYYRRRr.", ".rrrrrrrrrr.", "rRRYYWYYRRRr", "rRRYWWWYYRRr", "rrrrrrrrrrrr", "rRYYWWWWYRRr", "rRYYWWWWYRRr", "rrrrrrrrrrrr", "rRYYWWWWYRRr", "rRYYWWWWYRRr", "rrrrrrrrrrrr", "rRRYWWWYYRRr", "rRRYYWYYRRRr",
      ".rrrrrrrrrr.", ".rRRYYYYRRr.", "..rRRRRRRr..", "...rrrrrrr..", "....ggggg...", ".....YYY....", ".....Y.Y....", ".....Y.Y....", ".....o.o....", ".....o.o....", "............", "............"]
FA = [r.replace("g", "r").replace("W", "Y").replace("o", "r") for r in FA]; FA = FA + ["." * 12] * (32 - len(FA))
for y in range(4):
    for x in range(3): B["farol%d%d" % (y, x)] = [r[4 * x:4 * x + 4] for r in FA[8 * y:8 * y + 8]]
# el rotulo EXIT va con puntos finos: tres cuadros de dos colores
ex = [["1"] * 24 for _ in range(8)]
for x, l in ((2, "E"), (8, "X"), (14, "I"), (18, "T")):
    for j in range(5):
        for i in range(3):
            if Z.LEX[l][j][i] == "#": ex[1 + j][x + i] = "0"
for k in range(3): B["cartel%d" % k] = ["VVVV", "WVVV", "WVVV", "WVVV", "WVVV", "WVVV", "VVVV", "VVVV"] + [N] * 4
EXI = ["VVVVVVVVVVVV", "WWWVWVWVWVWW", "WVVVWVWVWVVW", "WWVVVWVVWVVW", "WVVVWVWVWVVW", "WWWVWVWVWVVW", "VVVVVVVVVVVV", "gggggggggggg"]
for k in range(3): B["cartel%d" % k] = [r[4 * k:4 * k + 4] for r in EXI] + ([".w.."] * 4 if k == 0 else [N] * 4)
BALD = list(B)
def cuadro(f):
    """hasta 8 lineas de 4 letras -> (colores, codigos)"""
    u = sorted({c for r in f for c in r if c != "."}, key=lambda c: LET[c]); assert len(u) <= 3, (f, u); return u
def casilla(k):
    """12 bytes de puntos, 3 colores del cuadro de arriba y 3 del de abajo (255 en el primero: no hay nada que colorear). La fila del medio parte la casilla en 4 + 8 lineas"""
    s = B[k]; corta = len(s) == 8; med = k in MEDIO
    a, b = (s[:8], s[8:]) if not med else (s[:4], s[4:]); o = []; cs = []
    for t in (a, b):
        u = cuadro(t) if t else []; q = {c: i + 1 for i, c in enumerate(u)}; q["."] = 0
        for r in t: o.append(sum(q[c] << 6 - 2 * i for i, c in enumerate(r)))
        cs += ([LET[c] for c in u] + [0, 0, 0])[:3] if u else [255, 0, 0]
    return bytes(o + [0] * (12 - len(o)) + cs)
# casillas que van en la fila del medio de cada piso (lineas 12 a 23): su primer cuadro son 4 lineas
MEDIO = {"moneda1", "llave", "puertaC", "puertaA", "poste", "pinchos", "escaleraM", "rocaM", "col1M", "colAM", "colMM", "colBM", "nadaM"}
for k in ("escalera", "roca", "col1", "colA", "colM", "colB", "nada"): B[k + "M"] = B[k]
B["posteA"] = [N] * 12
BALD = [k for k in B if k != "posteA"]
def casillas(): return b"".join(casilla(k) for k in BALD)
# ---------------------------------------------------------------- personajes: 12 puntos anchos x 21 lineas. H sombrero, S piel, B ropa, K sombra, F faja
HAT = ["............", ".....HH.....", "....HHHH....", "..HHHHHHHH..", ".HHHHHHHHHH."]
CARA = ["...KSSSSK...", "...KSKSKS...", "....SSSSS..."]; CI = CARA
P = {}
P["pie"] = HAT + CARA + ["...BBSSBB...", "..BBBKBBBB..", ".BBKBBKBBBB.", ".BBKBKBBKBB.", ".SS.BKBBK.SS", "....FFFFF...", "....FFFFFF..", "...BBBBBBB..", "...BBBKBBB..", "...BBBKBBB..", "...BBK.KBB..", "...SS...SS..", "..KKK...KKK."]
P["anda1"] = HAT + CARA + ["...BBSSBB...", "..BBBKBBBB..", ".BBKBBKBBBBS", "SBBKBKBBKBSS", "SS..BKBBK...", "....FFFFF...", "...FFFFFFF..", "...BBBBBBB..", "..BBBKKBBBB.", ".BBBK...BBB.", ".SBB.....BBS", "KS........SK", "K..........K"]
P["anda2"] = HAT + CARA + ["...BBSSBB...", "...BBKBBB...", "..BBKBKBBB..", "..BBKKBBKB..", "...SSBBKSS..", "....FFFFF...", "....FFFFFF..", "....BBBBBB..", "....BBBKBB..", "....BBBKB...", ".....BBKB...", ".....SSKS...", "....KKKKK..."]
P["tira"] = HAT + CARA + ["...BBSSBB...", "..BBBKBBBBBB", ".BBKBBKBBBBS", ".BBKBKBBK.SS", ".SS.BKBBK...", "....FFFFF...", "..FFFFFFFF..", "...BBBBBBB..", "..BBBBKBBBB.", "..BBBK.KBBB.", ".BBB.....BB.", ".SS......SS.", "KKK......KKK"]
P["salta"] = HAT + ["S..KSSSSK..S", "SB.KSKSKS.BS", ".BB.SSSSS.BB", ".BBBBSSBBBB.", "...BBKBBB...", "...BBBKBB...", "....KBKBB...", "....BKBBK...", "....FFFFF...", "..FFFFFFF...", "..BBBBBBBB..", ".BBBKKBBBB..", ".SBB...BBB..", ".KK....BSS..", ".......KK...", "............"]
P["trepa1"] = [".....HH...SS", "....HHHH..SS", "..HHHHHHHHB.", ".HHHHHHHHHB.", "...KKKKKKBB.", "....SSSS.BB.", "..BBBBBBBBB.", ".BBBBBBBBB..", ".BBKBBBBK...", "SBBKBBBBK...", "SS..BBBBB...", "....FFFFF...", "....FFFFF...", "...BBBBBBB..", "...BBBKBBB..", "...BBK.BBB..", "...BBK..BBB.", "...SS....SS.", "...KK....KK.", "............", "............"]
P["cuerda1"] = [".SS.....SS..", ".SS.HHH.SS..", ".BBHHHHHBB..", ".HHHHHHHHHH.", ".BBKSSSSKB..", ".BBKSKSKSB..", "..BBSSSSBB..", "...BBSSBB...", "...BBKBBB...", "...BBBKBB...", "....BKBBK...", "....FFFFF...", "....FFFFF...", "...BBBBBB...", "..BBBKBBB...", "..BBK.BBB...", ".BBK..BBK...", ".SS..BBK....", "KK...SS.....", "....KK......", "............"]
P["cuerda2"] = ["..SS.....SS.", "..SS.HHH.SS.", "..BBHHHHHBB.", ".HHHHHHHHHH.", "..BKSSSSKBB.", "..BKSKSKSBB.", "..BBSSSSBB..", "...BBSSBB...", "...BBKBBB...", "...BBBKBB...", "....BKBBK...", "....FFFFF...", "....FFFFF...", "...BBBBBB...", "...BBBKBBB..", "...BBB.KBB..", "...KBB..KBB.", "....KBB..SS.", ".....SS...KK", "......KK....", "............"]
P["tumba"] = ["............"] * 12 + ["......HHHH..", ".....HHHHHH.", "....HHHHHHHH", "BBB.FBKSSSSK", "BBBBFBBSKSKS", "SBBBFBBKSSSS", "KBBBFBBBBSS.", "KSBB.KKBBBSS", "............"]
for k, s in P.items(): assert len(s) == 21 and all(len(r) == 12 for r in s), (k, len(s), [r for r in s if len(r) != 12])
def gira(s): return [r[::-1] for r in s]
# guardias: B ropa blanca, H pañuelo y faja de su color, S piel, K sombra
NC = ["............", "............", "....HHHHH...", "...HHHHHHHH.", "...HHHHHHHH.", "...BKKKKKB..", "...KSKSKSK..", "...BBKKKBB.."]
E = {}
E["n0"] = NC + ["....BBBBB...", "..BBBKBBBBB.", ".BBKBBKBBKBB", ".BBKBKBBBKBB", ".SS.BBBBB.SS", "....HHHHH...", "....HHHHHH..", "...BBBBBBB..", "...BBBKBBB..", "...BBK.KBB..", "...BBK.KBB..", "...BB...BB..", "..KKK..KKK.."]
E["n1"] = NC + ["....BBBBB...", "..BBBKBBBB..", ".BBKBBKBBBBS", "SBBKBKBBK.SS", "SS..BBBBB...", "....HHHHH...", "...HHHHHH...", "...BBBBBBB..", "..BBBKKBBB..", ".BBBK..KBBB.", ".BBK....KBB.", "KBB......BBK", "KK........KK"]
E["n2"] = NC + ["....BBBBB...", "...BBKBBB...", "..BBKBKBBB..", "..BBKKBBKB..", "...SSBBKSS..", "....HHHHH...", "....HHHHHH..", "....BBBBB...", "....BBBKB...", ".....BBKB...", ".....BBKB...", ".....BBKB...", "....KKKKK..."]
O = Z.O
def capa(s, q):
    """sprite multicolor: q dice a que codigo va cada letra (1 = piel comun, 2 = color propio, 3 = sombra comun)"""
    o = bytearray()
    for r in s:
        v = 0
        for c in r: v = v << 2 | q.get(c, 0)
        o += v.to_bytes(3, "big")
    return bytes(o + b"\0")
def fino(s, l, y0=0):
    """sprite de un color a partir de puntos finos (24 de ancho)"""
    s = ["." * 24] * y0 + [r.ljust(24, ".") for r in s]; s = (s + ["." * 24] * 21)[:21]; return b"".join(int("".join("1" if c in l else "0" for c in r), 2).to_bytes(3, "big") for r in s) + b"\0"
CUERPO = dict(S=1, B=2, K=3)
def ancho(s): return ["".join(c * 2 for c in r) for r in s]
def redondea(s, l):
    """pasa las letras l de puntos anchos a finos, suavizando las esquinas"""
    a = ancho(s); h = len(a); o = [list(r) for r in a]
    for y in range(h):
        for x in range(0, 24, 2):
            if s[y][x // 2] != l: continue
            up = y > 0 and s[y - 1][x // 2] == l; iz = x > 0 and s[y][x // 2 - 1] == l; de = x < 22 and s[y][x // 2 + 1] == l
            if not up and not iz and de: o[y][x] = "."
            if not up and not de and iz: o[y][x + 1] = "."
    return ["".join(r) for r in o]
def shogun(n):
    a = boss_art.pose(n); return a
def sprites():
    """(lista de bloques de 64 bytes sin repetir, tablas: nombre -> numero de bloque)"""
    bl = []; t = {}
    def pon(nom, d):
        if d not in bl: bl.append(d)
        t[nom] = bl.index(d)
    for k, s in P.items():
        for q, n in ((s, k), (gira(s), "trepa2" if k == "trepa1" else k + "_I")): pon("PB_" + n, capa(q, CUERPO)); pon("PH_" + n, fino(redondea(q, "H"), "H")); pon("PF_" + n, fino(ancho(q), "F"))
    for k, s in E.items():
        for q, n in ((s, k), (gira(s), k + "_I")): pon("EB_" + n, capa(q, CUERPO)); pon("EH_" + n, fino(redondea(q, "H"), "H"))
    for k in ("est0", "est1"): pon("O_" + k, fino([r.ljust(8, ".") for r in O[k]], "#"))
    for k in ("humo0", "humo1"): pon("O_" + k, fino([r for r in O[k]], "#", 4))
    pon("O_ola", fino(["......####......", "...##########...", ".######oo######.", "####o##oo##o####", "###############."], "#")); pon("O_bola", fino(["..#####...", ".###o####.", "##o#######", "#o##o#####", "##########", "#####o###.", ".#######..", "..####...."], "#"))
    for n in range(4):
        a = shogun(n); h = a + ["." * 24] * 6
        for j in range(2):
            z = h[21 * j:21 * j + 21]; m = []; sube = n == 2      # arriba, acento y dorado; abajo, acento y armadura: asi quedan sprites libres para los disparos
            q0 = dict(X="B", W="S", R="K", K="K", **({} if sube or j else dict(B="K")), **(dict(Y="S") if j else {}))
            for r in z:
                f = ""
                for x in range(0, 24, 2):
                    p = [c for c in r[x:x + 2] if c in q0]; f += "." if not p else q0[p[0] if len(set(p)) == 1 else next((c for c in p if c != "K"), "K")]
                m.append(f)
            pon("J%d%dA" % (n, j), capa(m, CUERPO)); pon("J%d%dB" % (n, j), fino(z, "B") if j or sube else bytes(64)); pon("J%d%dC" % (n, j), bytes(64) if j else fino(z, "Y"))
    return bl, t
# ---------------------------------------------------------------- colores de cada nivel: suelo (claro, medio, oscuro), escalera (clara, oscura) y cuerda (clara, oscura)
TEMAL = [(10, 2, 9, 13, 5, 7, 8), (14, 6, 11, 7, 8, 3, 14), (10, 4, 6, 3, 14, 13, 5), (13, 5, 9, 7, 8, 10, 2), (3, 14, 6, 10, 4, 7, 8), (7, 8, 9, 3, 14, 13, 5), (15, 12, 11, 13, 5, 10, 2), (10, 8, 9, 14, 6, 3, 14), (1, 14, 6, 10, 2, 7, 8), (3, 14, 6, 10, 2, 7, 8)]
FASE = [(2, 3, 7), (5, 15, 7), (4, 2, 7)]               # del Shogun: acento, armadura y adornos
PAL0 = list(range(16)) + list(TEMAL[0])
def ve_casilla(k, pal=PAL0):
    d = casilla(k); n = len(B[k]); im = np.zeros((n, 8, 3)); c = 4 if k in MEDIO else 8
    for y in range(n):
        q = d[12:15] if y < c else d[15:18]
        for x in range(4): v = d[y] >> 6 - 2 * x & 3; im[y, 2 * x:2 * x + 2] = PAL[0] if not v else PAL[pal[q[v - 1]]]
    return im
def ve_sprite(im, d, x, y, c, multi):
    for j in range(21):
        v = int.from_bytes(d[3 * j:3 * j + 3], "big")
        for i in range(12 if multi else 24):
            q = v >> 22 - 2 * i & 3 if multi else v >> 23 - i & 1
            if not q or not 0 <= y + j < im.shape[0]: continue
            z = PAL[(0, PIEL, c, SOMBRA)[q] if multi else c]; a = x + (2 * i if multi else i); im[y + j, max(0, a):max(0, a + (2 if multi else 1))] = z
def hoja(sal, z=5):
    from PIL import Image
    im = np.zeros((190, 300, 3)); bl, t = sprites(); x = y = 2; im[:, :] = (20, 20, 20)
    for k in P:
        for n in ((k, "trepa2") if k == "trepa1" else (k, k + "_I")):
            ve_sprite(im, bl[t["PB_" + n]], x, y, 3, 1); ve_sprite(im, bl[t["PF_" + n]], x, y, 2, 0); ve_sprite(im, bl[t["PH_" + n]], x, y, 7, 0); x += 27
            if x > 270: x = 2; y += 24
    x = 2; y = 50
    for i, k in enumerate(E):
        for n in (k, k + "_I"): ve_sprite(im, bl[t["EB_" + n]], x, y, 1, 1); ve_sprite(im, bl[t["EH_" + n]], x, y, (2, 4, 5, 7)[i], 0); x += 27
    for n in ("est0", "est1", "humo0", "humo1", "ola", "bola"): ve_sprite(im, bl[t["O_" + n]], x, y, 15, 0); x += 18
    x = 2; y = 76
    for n in range(4):
        for j in range(2):
            for l, c in zip("ABC", FASE[n % 3]): ve_sprite(im, bl[t["J%d%d%s" % (n, j, l)]], x, y + 21 * j, c, l == "A")
        x += 27
    x = 120; y = 76
    for k in BALD:
        if k.startswith("farol") or k in ("nada", "nadaM"): continue
        a = ve_casilla(k); im[y:y + a.shape[0], x:x + 8] = a; x += 10
        if x > 288: x = 120; y += 14
    for i in range(4):
        for j in range(3): im[120 + 8 * i:128 + 8 * i, 2 + 8 * j:10 + 8 * j] = ve_casilla("farol%d%d" % (i, j))
    Image.fromarray(im.astype("uint8")).resize((300 * z, 190 * z), 0).save(sal); print(len(bl), "sprites;", len(BALD), "casillas")
if __name__ == "__main__": hoja(sys.argv[1])
