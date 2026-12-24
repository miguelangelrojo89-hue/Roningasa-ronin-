"""Pantallas de ALAS DE RONIN (MODE 8): naves_scr (fondo del menu) y naves_pre_scr (presentacion)."""
import math, os, random, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(AQ, ".."), os.path.join(AQ, "../../src/graficos")]
from gen import S, COL, BAY
from qlscr import a_scr, vista_previa
def lienzo(n):
    random.seed(n); f = [[0] * 256 for _ in range(256)]
    for _ in range(90): f[random.randrange(256)][random.randrange(256)] = random.choice([1, 1, 5, 7])
    return f
def pon(f, s, x, y, e=1, ex=None):
    ex = ex or e
    for j, r in enumerate(s):
        for i, c in enumerate(r):
            if c != ".":
                for a in range(e):
                    for b in range(ex):
                        X, Y = x + i * ex + b, y + j * e + a
                        if 0 <= X < 256 and 0 <= Y < 256: f[Y][X] = COL.index(c)
def caja(f, x, y, w, h, c):
    for j in range(max(y, 0), min(y + h, 256)):
        for i in range(max(x, 0), min(x + w, 256)): f[j][i] = c
def planeta(f, cx, cy, ry, col):
    rx = ry * .75
    for y in range(256):
        for x in range(256):
            u, v = (x - cx) / rx, (y - cy) / ry; q = u * u + v * v
            if q > 1.06: continue
            if q > 1:
                if (x + y) & 1: f[y][x] = 1
                continue
            luz = (-u * .5 - v * .6 + math.sqrt(max(0, 1 - q)) * .7) * 16; b = BAY[y & 3][x & 3] * .85
            f[y][x] = 0 if luz <= b else col(u, v, luz, b)
def guarda(f, n):
    for i in range(256):
        for k in (0, 1, 254, 255): f[k][i] = f[i][k] = 7
    d = a_scr(f); open(os.path.join(AQ, "../ql", n), "wb").write(d); vista_previa(d).resize((768, 576), 0).save(os.path.join(AQ, "../docs", n + ".png"))
os.makedirs(os.path.join(AQ, "../docs"), exist_ok=True)
f = lienzo(4)
pon(f, S["p0"], 200, 100); pon(f, S["p2"], 10, 126); pon(f, S["titulo"], 0, 8)
pon(f, S["nave1"], 22, 186, 2); pon(f, S["fuego2"], 22, 218, 2); pon(f, S["e0a"], 204, 178); pon(f, S["e2a"], 220, 200); pon(f, S["e1a"], 200, 222)
caja(f, 72, 158, 112, 92, 0); guarda(f, "naves_scr")
f = lienzo(9)
tierra = lambda u, v, l, b: (4 if l > b + 5 or (int(u * 99) + int(v * 99)) & 1 else 1) if math.sin(u * 5 + 1) + math.sin(v * 6 + u * 3) + math.sin(u * 9 - v * 4) * .6 > .5 else 7 if math.sin(v * 14 + math.sin(u * 5) * 2) > .86 and l > b + 3 else 5 if l > b + 7 else 1
planeta(f, 40, 262, 120, tierra); pon(f, S["p0"], 208, 118)
pon(f, S["titulo"][:42], 0, 0); pon(f, [r[44:212] for r in S["titulo"][42:]], 44, 38)
pon(f, S["nodriza"], 16, 118, 1); pon(f, S["torreta"], 26, 146); pon(f, S["torreta"], 102, 146); pon(f, S["nucleo1"], 64, 144)
for k, (x, y) in {"e0a": (150, 128), "e2a": (176, 146), "e1a": (118, 184), "e3a": (222, 182), "e5a": (222, 206)}.items(): pon(f, S[k], x, y)
for x, y in ((152, 180), (188, 180), (152, 160), (188, 160)): caja(f, x, y, 3, 9, 6); caja(f, x, y, 3, 2, 7); caja(f, x, y + 9, 3, 3, 2)
pon(f, S["nave1"], 148, 196, 3); pon(f, S["fuego2"], 148, 244, 2, 3)
guarda(f, "naves_pre_scr")
