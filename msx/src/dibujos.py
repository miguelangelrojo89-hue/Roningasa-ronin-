"""Dibujos de El Roningasa Ronin para MSX. Lo que se mueve son sprites de 16 x 16 de un color, puestos unos sobre otros; las casillas (8 de ancho por 12
de alto, 8 los suelos) y el Shogun van en el fondo, con dos colores por cada linea de 8 puntos. Las siluetas salen de las del Spectrum."""
import importlib.util, os, sys
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def modulo(nom, ruta): s = importlib.util.spec_from_file_location(nom, os.path.join(AQ, ruta)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
Z = modulo("dibzx", "../../zx/src/dibujos.py"); boss_art = Z.boss_art
# la paleta del TMS9918
PAL = np.array([(0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252), (212, 82, 77), (66, 235, 245), (252, 85, 84), (255, 121, 120), (212, 193, 84), (230, 206, 128), (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)], float)
# letras: 0-15 colores fijos; de 16 en adelante, los que cambian (suelo claro, medio y oscuro; escalera; cuerda; y del Shogun: acento y armadura, claro y oscuro)
LET = dict(K=1, v=2, l=3, B=4, b=5, D=6, C=7, R=8, r=9, Y=10, y=11, V=12, M=13, G=14, W=15, L=16, m=17, d=18, E=19, e=20, U=21, u=22, X=23, x=24, A=25, a=26); LET["."] = 1
CAMBIAN = "LmdEeUuXxAa"
# ---------------------------------------------------------------- el ronin: H sombrero, S piel, B ropa, R faja
HAT = ["......HHH.......", "....HHHHHHH.....", "..HHHHHHHHHHHH.."]
P = {}
P["pie"] = HAT + ["....oSSSSoS.....", ".....SSSSSS.....", "...BBBoBBoBBB...", "..BBBBoBoBBBB...", "..SS.BBoBBB.SS..", ".....RRRRRR.....", "....BBBBBBBB....", "....BBBoBBBB....", "....BBB..BBB...."]
P["anda1"] = HAT + ["....oSSSSoS.....", ".....SSSSSS.....", "...BBBoBBoBB....", "..BBBBoBoBBBBB..", ".SS..BBoBBB.SS..", ".....RRRRRR.....", "...BBBBBBBBB....", "..BBBB.oBBBBB...", ".BBB......BBB..."]
P["anda2"] = HAT + ["....oSSSSoS.....", ".....SSSSSS.....", "....BBoBBoBB....", "...BBBoBoBBB....", "...BBBoBBB.S....", ".....RRRRRR.....", ".....BBBBBB.....", ".....BBBBoB.....", ".....BBBBB......"]
P["tira"] = HAT + ["....oSSSSoS.....", ".....SSSSSS.....", "...BBBoBBoBBBBSS", "..BBBBoBoBBBBBSS", "..SS.BBoBBB.....", ".....RRRRRR.....", "....BBBBBBBBB...", "...BBBB..BBBB...", "..BBB......BBB.."]
P["salta"] = HAT + ["SS..oSSSSoS...SS", ".BB..SSSSSS..BB.", "..BBBBoBBoBBBB..", "....BBoBoBBB....", "....BBBoBBBB....", ".....RRRRRR.....", "...BBBBBBBBB....", "..BBBB..BBBBB...", "..BB......BBB..."]
P["trepa1"] = ["......HHH..SS...", "....HHHHHHH.SS..", "..HHHHHHHHHHHH..", ".....SSSSSS.BB..", "..BBBBBBBBBB....", ".BBBBoBBoBBB....", ".SS..BBBBBB.....", ".....RRRRRR.....", "....BBBBBBBB....", "...BBBB.BBBB....", "...BBB...BBB....", "..........BBB..."]
P["cuerda1"] = ["..SS......SS....", "..SS..HH..SS....", "..SSHHHHHHSS....", "..HHHHHHHHHHHH..", "..BBoSSSSoS.....", "...BBSSSSSS.....", "....BBoBBoBB....", "....BBoBoBBB....", ".....RRRRRR.....", "....BBBBBBBB....", "...BBB..BBB.....", "..BBB..BBB......"]
P["cuerda2"] = ["....SS......SS..", "....SS.HH...SS..", "....SHHHHHHHSS..", "..HHHHHHHHHHHH..", "....oSSSSoBB....", ".....SSSSSSB....", "....BBoBBoBB....", "....BBoBoBBB....", ".....RRRRRR.....", "....BBBBBBBB....", ".....BBB.BBB....", "......BBB.BBB..."]
P["tumba"] = ["................"] * 7 + [".........HHHH...", ".......HHHHHHHH.", "BBBBBoBBoSSSSoS.", "BBBBBBBoBSSSSSS.", "BBB.BBBBBB..SSS."]
E, O = Z.E, Z.O
def bits(r, l): return int("".join("1" if c in l else "0" for c in r), 2)
def capa(s, l, f0, n):
    """n filas desde la f0: primero la mitad izquierda y luego la derecha, como las guarda el chip"""
    v = [bits(s[f], l) if 0 <= f < len(s) else 0 for f in range(f0, f0 + n)]; return bytes(x >> 8 for x in v) + bytes(x & 255 for x in v)
def poses():
    """por postura: sombrero (4 filas), piel (8), ropa (9) y faja (1), y la fila de la faja"""
    o = []
    for k, s in P.items():
        for t, n in ((s, k), (Z.gira(s), "trepa2" if k == "trepa1" else k + "_I")):
            q = 7 if k == "tumba" else 0; fa = next((i for i, r in enumerate(t) if "R" in r), 0); usa = sum(r.count(c) for r in t for c in "HSBR"); d = capa(t, "H", q, 4) + capa(t, "S", 4 if q else 0, 8) + capa(t, "B", 3, 9) + capa(t, "R", fa, 1)
            assert sum(bin(x).count("1") for x in d) == usa, (k, usa)
            o.append(("P_" + n, d + bytes([fa])))
    return o
def fijos():
    """los demas sprites, ya enteros: (nombre, 32 bytes)"""
    o = []; al = lambda s, w=16: [r.ljust(w, ".") for r in s] + ["." * w] * (16 - len(s))
    for s, n in ((E["n0"], "GORRO"), (Z.gira(E["n0"]), "GORRO_I")): o.append((n, capa(["." * 16] * 13 + s[:3], "#", 0, 16)))
    for k in E: o += [("E_" + k.upper(), capa(al(E[k][3:]), "#", 0, 16)), ("E_" + k.upper() + "_I", capa(al(Z.gira(E[k])[3:]), "#", 0, 16))]
    for k in ("est0", "est1", "humo0", "humo1", "ola", "bola"): o.append(("O_" + k.upper(), capa(al(O[k]), "#", 0, 16)))
    return o
# ---------------------------------------------------------------- casillas
V = "........"; B = {}
B["nada"] = [V] * 12
B["ladrillo"] = ["LLKLLLLL", "mmKmmmmm", "ddKddddd", "KKKKKKKK", "LLLLLLKL", "mmmmmmKm", "ddddddKd", "KKKKKKKK"]
B["escalera"] = [".E....E.", ".EEEEEE.", ".eeeeee.", ".E....E."] * 3
B["escaleras"] = B["escalera"][:8]
B["cuerda"] = [V] * 3 + ["UUKUUKUU", "uKuuKuuK"] + [V] * 7
mon = ["..yyyy..", ".yyyyyy.", "YYYKKYYY", "YYKYYKYY", "YYKYYKYY", "YYYKKYYY", ".YYYYYY.", "..YYYY.."]
B["moneda0"] = mon + [V] * 4; B["moneda1"] = [V] * 4 + mon
B["llave"] = [V] * 4 + ["..WWW...", ".W...W..", "..WWW...", "...y....", "...y....", "...yyy..", "...Y....", "...YYY.."]
B["puertaC"] = ["yyyyyyyy", "RRRRRRRR", "RKKKKKKR", "RKRRRRKR", "RKRRRRKR", "RKKKKKKR", "RRRRRyyR", "RRRRRYYR", "DKKKKKKD", "DKDDDDKD", "DKKKKKKD", "DDDDDDDD"]
B["puertaA"] = ["yyyyyyyy", "KKKKKKvv", "KKKKKvvv", "KKKKKvvv", "KKKKKvvv", "KKKKKvvv", "KKKKKvKv", "KKKKKvvv", "KKKKKVVV", "KKKKKVVV", "KKKKKKVV", "YYYYYYYY"]
car = [["l"] * 24] + [["v"] * 24 for _ in range(6)] + [["V"] * 24] + [["."] * 24 for _ in range(4)]
for x, l in ((3, "E"), (8, "X"), (13, "I"), (18, "T")):
    for j in range(5):
        for i in range(3):
            if Z.LEX[l][j][i] == "#": car[1 + j][x + i] = "W"
for y in range(8, 12): car[y][1] = car[y][2] = car[y][21] = car[y][22] = "G"
for k in range(3): B["cartel%d" % k] = ["".join(r[8 * k:8 * k + 8]) for r in car]
B["poste"] = [".GG....."] * 12
f = "..WWKW.."; cap = ["WWWWWWW.", "GGGGGGG.", "..GGKG.."]; pie = ["..GGKG..", "WWWWWWW.", "GGGGGGG."]
B["col1"] = cap + [f] * 6 + pie; B["colA"] = cap + [f] * 9; B["colM"] = [f] * 12; B["colB"] = [f] * 9 + pie
B["pinchos"] = [V] * 4 + ["...W...W", "...W...W", "..GG..GG", "..GG..GG", ".GGG.GGG", ".rrr.rrr", "RRRRRRRR", "DDDDDDDD"]
B["roca"] = ["..WWWW..", ".WWWWWW.", "WWWWGWWW", "WWWGGWWW", "WWGWWWWW", "GGGGGGG.", "GGGGKGG.", "GGGGGGKG", "GGKGGG.G", "GGGGKGG.", ".GGGKGG.", "..GGGG.."]
for k in ("roca", "col1", "colA", "colM", "colB"): B[k + "s"] = B[k][:4] + B[k][8:]
B["cana0"] = ["..VVVV..", ".llllll.", ".VVVVVV.", "..vvvv..", "..vvvv..", "..vvvv..", "..vvvv..", "..vvvv.."]; B["cana1"] = ["..vvvv.."] * 8
BALD = list(B)
for k, v in B.items(): assert len(v) in (8, 12) and all(len(r) == 8 for r in v), k
MAPA0 = dict(L=9, m=8, d=6, E=3, e=2, U=11, u=10, X=9, x=8, A=7, a=5)
def rgb(l): return PAL[MAPA0.get(l, LET[l])]
def pareja(r, solo2=True):
    """8 letras -> (puntos, tinta, papel) con las dos que mejor quedan"""
    r = ["K" if c == "." else c for c in r]; u = sorted(set(r))
    if solo2: assert len(u) < 3, r
    if len(u) > 2:
        import itertools; peso = lambda a, b: ((rgb(a) - rgb(b)) ** 2 * (.6, 1, .5)).sum()
        me = min(itertools.combinations(u, 2), key=lambda p: sum(min(peso(c, p[0]), peso(c, p[1])) for c in r)); r = [min(me, key=lambda q: peso(c, q)) for c in r]; u = sorted(set(r))
    if len(u) == 1: return (0, "K", "K") if u[0] == "K" else (255, u[0], "K")
    if "K" in u: t = u[0] if u[1] == "K" else u[1]; p = "K"
    else: t, p = u
    return int("".join("1" if c == t else "0" for c in r), 2), t, p
PARES = []
def par(t, p):
    if (t, p) not in PARES: PARES.append((t, p))
    return PARES.index((t, p))
def casillas():
    """12 bytes de puntos y 12 de numero de pareja por casilla"""
    o = b""
    for k in BALD:
        q = [pareja(r) for r in B[k]] + [(0, "K", "K")] * (12 - len(B[k])); o += bytes(a for a, _, _ in q) + bytes(par(t, p) for _, t, p in q)
    return o
def shogun(n):
    a = [list(r) for r in boss_art.pose(n)]; h, w = 36, 24; s = [["."] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            c = a[y][x]; q = {".": ".", "K": "K", "W": "W", "Y": "Y", "R": "R", "X": "X", "B": "A"}[c]
            if c == "X" and y % 6 == 5: q = "x"
            if c == "B" and (y % 4 == 3 or y > 32): q = "a"
            if c == "Y" and y < 6: q = "y"
            s[y][x] = q
    return ["".join(r) for r in s]
def jefe():
    """filas distintas (3 bytes de puntos y 3 de pareja) y, por postura, que fila va en cada linea"""
    fi = []; ta = []
    for n in range(4):
        for r in shogun(n):
            q = [pareja(r[i:i + 8], False) for i in (0, 8, 16)]; d = bytes(a for a, _, _ in q) + bytes(par(t, p) for _, t, p in q)
            if d not in fi: fi.append(d)
            ta.append(fi.index(d))
    return b"".join(fi), bytes(ta)
def hoja(nom, z=6):
    from PIL import Image
    im = Image.new("RGB", (230, 130), (0, 0, 0)); 
    def pone(d, x, y, c):
        for j in range(16):
            v = d[j] << 8 | d[16 + j]
            for i in range(16):
                if v >> 15 - i & 1: im.putpixel((x + i, y + j), tuple(int(q) for q in PAL[c]))
    x = 2
    for k, (n, d) in enumerate(poses()):
        q = 7 if "tumba" in n else 0; z0 = lambda b, a, c: (b"\0" * c + b[:a]).ljust(16, b"\0") + (b"\0" * c + b[a:]).ljust(16, b"\0"); X = 2 + k % 12 * 18; Y = 14 + k // 12 * 20
        pone(z0(d[42:44], 1, 0), X, Y + d[44], 8); pone(z0(d[24:42], 9, 0), X, Y + 3, 7); pone(z0(d[8:24], 8, 8), X, Y - 8 + (4 if q else 0), 11); pone(z0(d[:8], 4, 12), X, Y - 12 + q, 10)
    F = dict(fijos())
    for k in range(6): n = "N%d" % (k // 2) + ("_I" if k & 1 else ""); pone(F["GORRO" + ("_I" if k & 1 else "")], 110 + k * 18, 34 - 13, (8, 13, 3, 10, 5, 8)[k]); pone(F["E_" + n], 110 + k * 18, 37, 15)
    for k, n in enumerate(("O_EST0", "O_EST1", "O_HUMO0", "O_HUMO1", "O_OLA", "O_BOLA")): pone(F[n], 2 + k * 18, 52, 15)
    b = casillas()
    def filas(q, x, y):
        for j, (a, c) in enumerate(q):
            t, p = PARES[c]
            for i in range(8): im.putpixel((x + i, y + j), tuple(int(v) for v in rgb(t if a >> 7 - i & 1 else p)))
    for k in range(len(BALD)): filas(zip(b[24 * k:24 * k + 12], b[24 * k + 12:24 * k + 24]), 2 + k % 25 * 9, 70 + k // 25 * 14)
    fi, ta = jefe()
    for n in range(4):
        for c in range(3): filas([(fi[6 * t + c], fi[6 * t + 3 + c]) for t in ta[36 * n:36 * n + 36]], 110 + n * 28 + 8 * c, 88)
    print(len(PARES), "parejas; filas del Shogun", len(fi) // 6); im.resize((230 * z, 130 * z), 0).save(nom)
if __name__ == "__main__": hoja(sys.argv[1])
