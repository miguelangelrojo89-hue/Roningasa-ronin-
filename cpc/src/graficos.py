"""Dibujos de El Roningasa Ronin para el Amstrad CPC: modo 0, 16 tintas. Casilla de 6 x 11 puntos; los personajes miden 10 x 11 y sobresalen
dos puntos por cada lado."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); JU = os.path.join(AQ, "../../src/juego"); sys.path.insert(0, JU)
import boss_art
NIV = (0, 128, 255); T = -1
def rgb27(n): return NIV[n // 3 % 3], NIV[n // 9], NIV[n % 3]          # rojo, verde, azul
# tintas: 0-10 fijas; 11-13 suelo (medio, oscuro, claro), 14 escalera, 15 cuerda y sombra de las columnas
NEG, BLA, AMA, NAR, ROJ, AZU, CEL, MAG, VER, PIE, GRI, LAM, LAO, LAC, ESC, CUE = range(16)
FIJAS = [0, 26, 24, 15, 6, 2, 11, 8, 18, 16, 13]
LET = dict(K=NEG, W=BLA, H=AMA, h=NAR, R=ROJ, B=AZU, C=CEL, M=MAG, V=VER, S=PIE, G=GRI, L=LAC, m=LAM, D=LAO, E=ESC, U=CUE); LET["."] = T
def lee(f, **k): q = dict(LET, **k); return [[q[c] for c in r] for r in f]
def gira(s): return [r[::-1] for r in s]
# ---------------------------------------------------------------- el ronin
GORRO = ["....HH....", "..HHHHHh..", ".HHHHHHHh."]
cara = ["...SSKS..."]
torso = ["..CCWWCB..", ".CCCWCCBB.", ".S.CCCB.S.", "...RRRR...", "...CCBB..."]
P = {}
P["pie"] = GORRO + cara + torso + ["...CB.CB..", "..hh..hh.."]
P["anda1"] = GORRO + cara + ["..CCWWCB..", "SCCCWCCBB.", "...CCCB.S.", "...RRRR...", "...CCBB...", "..CCB.BB..", ".hh....hh."]
P["anda2"] = GORRO + cara + ["..CCWWCB..", "..CCWCCB..", "..SCCCBS..", "...RRRR...", "...CCBB...", "....CBB...", "....hhh..."]
P["tira"] = GORRO + cara + ["..CCWWCB..", ".CCCWCCCCS", ".S.CCCBBB.", "...RRRR...", "...CCBB...", "..CCB.BB..", ".hh...hh.."]
P["salta"] = GORRO + ["S..SSKS..S", "CC.CWWB.BB", ".CCCWCCBB.", "...CCCB...", "...RRRR...", "..CCCBBB..", ".hhC..Bhh.", ".........."]
P["trepa1"] = GORRO + ["S..hhhh...", "CC.CCCB...", ".CCCCCCBB.", "...CCCB.BS", "...RRRR...", "..CCCBB...", "..hh..BB..", "......hh.."]
P["cuerda1"] = GORRO + ["S..SSKS..S", "CC.CWWB.BB", ".CCCWCCBB.", "...CCCB...", "...RRRR...", "...CCBB...", "..CC.BB...", "..hh.hh..."]
P["cuerda2"] = GORRO + ["..SSSKSS..", "..CCWWBB..", "..CCWCBB..", "...CCCB...", "...RRRR...", "...CCBB...", "...CC.BB..", "...hh.hh.."]
P["tumba"] = ["..........", "..........", "..........", "..........", "..........", "..........", "..........", "......HHh.", "..CCRHHHHh", "hBBCRCCSKS", "hBBBRCCCSS"]
# ---------------------------------------------------------------- los ninjas: X es su color
nin = ["....XX....", "..XXXXXX..", ".XXXXXXXX.", "...WRWRG.."]
E = {}
E["n0"] = nin + ["..WWXXWG..", ".WWXXXXGG.", ".W.WXXG.G.", "...XXXX...", "...WWGG...", "...WG.WG..", "..XX..XX.."]
E["n1"] = nin + ["..WWXXWG..", "WWWXXXXGG.", "...WXXG.GG", "...XXXX...", "...WWGG...", "..WWG.GG..", ".XX....XX."]
E["n2"] = nin + ["..WWXXWG..", "..WXXXXG..", "..WWXXGG..", "...XXXX...", "...WWGG...", "....WGG...", "....XXX..."]
CINTA = [ROJ, MAG, VER, AZU]
# ---------------------------------------------------------------- proyectiles
O = {
 "est0": [".W..", ".W..", "WGW.", ".W..", ".W.."], "est1": ["W.W.", "W.W.", ".G..", "W.W.", "W.W."],
 "mal0": [".M..", ".M..", "MWM.", ".M..", ".M.."], "mal1": ["M.M.", "M.M.", ".W..", "M.M.", "M.M."],
 "ola": ["..CCCC..", "CCWWWWC.", "CWWWWWWC", "..CCCC.."], "bola": [".RR.", "RHHR", "RHWR", "RHHR", ".RR."],
 "humo0": ["..........", "..........", "....HH....", "..H.HH.H..", "...HWWH...", ".HHWWWWHH.", "...HWWH...", "..H.HH.H..", "....HH....", "..........", ".........."],
 "humo1": ["..h....h..", "....hh....", ".h......h.", "...G..G...", "h...GG...h", "..G....G..", "h...GG...h", "...G..G...", ".h......h.", "....hh....", "..h....h.."],
}
# ---------------------------------------------------------------- el Shogun: el del QL, a 18 x 33, con sus tres tintas propias (acento 15, armadura 7, detalle 8)
def shogun(n):
    a = boss_art.pose(n); q = dict(X=CUE, B=MAG, R=VER, W=BLA, Y=AMA, K=NEG); q["."] = T; w, h = 18, 33; s = []
    for y in range(h):
        f = a[min(35, int((y + .5) * 36 / h))]; r = []
        for x in range(w):
            v = {}; x0, x1 = x * 24 / w, (x + 1) * 24 / w; i = int(x0)
            while i < x1 - 1e-6: v[f[i]] = v.get(f[i], 0) + (min(x1, i + 1) - max(x0, i)) * (1.2 if f[i] in "YKR" else .9 if f[i] == "." else 1); i += 1
            r.append(q[max(v, key=v.get)])
        if f == f[::-1]:
            for x in range(w // 2): r[w - 1 - x] = r[x]
        s.append(r)
    for y in range(h):                                   # oro con canto naranja y contorno negro por abajo
        for x in range(w):
            if s[y][x] == AMA and (y + 1 == h or s[y + 1][x] in (T, NEG)) and y and s[y - 1][x] == AMA: s[y][x] = NAR
            if s[y][x] == BLA and x and s[y][x - 1] == BLA and (x + 1 == w or s[y][x + 1] in (T, NEG, CUE)) and 12 < y < 18: s[y][x] = GRI
    return s
# ---------------------------------------------------------------- baldosas de 6 x 11 (el punto transparente es negro)
B = {}
B["nada"] = ["......"] * 11
B["ladrillo"] = ["LLKLLL", "mmKmmm", "mmKmmm", "DDKDDD", "KKKKKK", "LLLLLK", "mmmmmK", "mmmmmK", "mmmmmK", "DDDDDK", "KKKKKK"]
B["escalera"] = ["E....E", "EEEEEE", "E....E", "E....E", "EEEEEE", "E....E", "E....E", "EEEEEE", "E....E", "E....E", "EEEEEE"]
B["cuerda"] = ["......"] * 3 + ["UUUUUU", "KUKUKU"] + ["......"] * 6
B["moneda"] = ["......", "......", "..HH..", ".HHHh.", "HHRRHh", "HRHHHh", "HHRRHh", "HHHHRh", "HHRRhh", ".HHhh.", "..hh.."]
B["llave"] = ["......", "..WW..", ".W..H.", ".H..H.", "..HH..", "...H..", "...HH.", "...h..", "...hh.", "......", "......"]
B["puertaC"] = ["HHHHHh", "HBBBBh", "HBCCBh", "HBCCBh", "HBBBBh", "HBBBHh", "HBBBBh", "HBCCBh", "HBCCBh", "HBBBBh", "HHHHHh"]
B["puertaA"] = ["HHHHHh", "HKKKVh", "HKKVVh", "HKKVVh", "HKKVVh", "HKKVHh", "HKKVVh", "HKKVVh", "HKKVVh", "HKKKVh", "HHHHHh"]
LEX = dict(E=["WWW", "W..", "WW.", "W..", "WWW"], X=["W.W", "W.W", ".W.", "W.W", "W.W"], I=["WWW", ".W.", ".W.", ".W.", "WWW"], T=["WWW", ".W.", ".W.", ".W.", ".W."])
car = [["."] * 18 for _ in range(11)]
for x in range(18):
    for y in range(1, 9): car[y][x] = "W" if y in (1, 8) or x in (0, 17) else "V"
for x, l in ((2, "E"), (6, "X"), (10, "I"), (14, "T")):
    for j in range(5):
        for i in range(3):
            if LEX[l][j][i] == "W" and x + i < 17: car[2 + j][x + i] = "W"
for y in (9, 10): car[y][0] = car[y][17] = "W"
for k in range(3): B["cartel%d" % k] = ["".join(r[6 * k:6 * k + 6]) for r in car]
B["poste"] = ["WG...."] * 11
f = ".WWGU."; cap = ["WWWWGU", "WWWWGU", ".WWGU."]; pie = [".WWGU.", "WWWWGU", "WWWWGU"]
B["col1"] = cap + [f] * 5 + pie; B["colA"] = cap + [f] * 8; B["colM"] = [f] * 11; B["colB"] = [f] * 8 + pie
B["pinchos"] = ["......"] * 4 + ["..W..W", "..W..W", ".WG.WG", ".WG.WG", ".WG.WG", "WWGWWG", "GGGGGG"]
B["roca"] = ["KWWWWK", "WWGGGG", "WGGGGU", "WGKGGU", "WGGKGU", "WGGGGU", "GGGGUU", "GKGGGU", "GGGUGU", "GGUUUU", "KUUUUK"]
for k, v in B.items(): assert len(v) == 11 and all(len(r) == 6 for r in v), k
for k, v in list(P.items()) + list(E.items()): assert len(v) == 11 and all(len(r) == 10 for r in v), (k, len(v), [r for r in v if len(r) != 10])
BALD = list(B)
def dibujos():
    """(nombre, puntos) de todo lo que se mueve"""
    o = []
    for k, s in P.items(): s = lee(s); o += [("P_" + k, s), ("P_" + k + "_I", gira(s))]
    s = lee(P["trepa1"]); i = [n for n, _ in o].index("P_trepa1"); o[i + 1] = ("P_trepa2", gira(s))
    for h in range(4):
        for k, s in E.items(): s = lee(s, X=CINTA[h]); o += [("E%d_%s" % (h, k), s), ("E%d_%s_I" % (h, k), gira(s))]
    for k, s in O.items(): o.append(("O_" + k, lee(s)))
    for n in range(4): s = shogun(n); o += [("S%d" % n, s), ("S%d_I" % n, gira(s))]
    return o
def baldosas(): return [[max(0, c) for c in r] for k in BALD for r in lee(B[k])]
# colores del suelo por color del QL: medio, oscuro, claro; y color suelto de escaleras y cuerdas
SUE = {1: (2, 1, 11), 2: (6, 3, 15), 3: (8, 4, 17), 4: (18, 9, 22), 5: (20, 10, 23), 6: (24, 12, 25), 7: (13, 4, 26)}
SOL = {1: 2, 2: 6, 3: 8, 4: 18, 5: 20, 6: 24, 7: 26}
TEMA = [(0,1,2,3,4,5,6,7),(0,1,5,3,7,3,6,7),(0,1,4,3,6,7,6,7),(0,1,3,3,5,7,6,2),(0,1,1,3,5,7,6,7),(0,1,7,3,2,6,6,5),(0,1,6,3,2,3,6,7),(0,1,4,3,7,5,6,2),(0,1,3,3,6,7,6,5),(0,1,2,3,5,6,6,3),(0,1,5,3,2,7,6,4),(0,1,3,3,7,5,6,5)]
def paletas(): return [FIJAS + list(SUE[t[2]]) + [SOL[t[4]], SOL[t[5]]] for t in TEMA]
def png(nombre, lista, pal, z=6, ancho=130):
    from PIL import Image
    im = Image.new("RGB", (ancho, 400), (50, 50, 60)); x = y = h = 0
    for s in lista:
        if x + len(s[0]) > ancho: x = 0; y += h + 2; h = 0
        for j, r in enumerate(s):
            for i, c in enumerate(r): im.putpixel((x + i, y + j), rgb27(pal[c]) if c != T else (24, 24, 30))
        x += len(s[0]) + 2; h = max(h, len(s))
    im = im.crop((0, 0, ancho, y + h)); im.resize((ancho * z * 2, (y + h) * z), 0).save(nombre)
if __name__ == "__main__": p = paletas()[0]; p[15] = 20; png(sys.argv[1], [s for _, s in dibujos()] + [lee(B[k]) for k in BALD], p)
