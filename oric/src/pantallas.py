"""Pantallas del Oric: el menu (rotulo y paisaje). En cada linea se busca el mejor reparto de colores: una columna cambia la tinta o el papel, o lleva 6 puntos (que pueden ir invertidos)."""
import os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
PAL = np.array([[i & 1, i >> 1 & 1, i >> 2 & 1] for i in range(8)], float) * 255; PESO = np.array([.35, .5, .3]); FU = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
NEG, ROJ, VER, AMA, AZU, MAG, CIA, BLA = range(8); DIST = ((PAL[:, None] - PAL[None]) ** 2 * PESO).sum(-1) / 255 ** 2
def linea(q):
    """240 colores -> 40 bytes, por programacion dinamica: el estado es (tinta, papel)"""
    INF = 1e9; co = np.full(64, INF); co[7 * 8] = 0; vol = []; E = DIST[:, q].reshape(8, 40, 6); suma = E.sum(2)      # E[color, columna, punto]
    for x in range(40):
        n = np.full(64, INF); de = np.zeros(64, int); by = np.zeros(64, int); e = E[:, x]
        for s in np.nonzero(co < INF)[0]:
            t, p = s >> 3, s & 7; b = co[s]
            for inv in (0, 1):
                T, P = (7 - t, 7 - p) if inv else (t, p); v = b + np.minimum(e[T], e[P]).sum() + .002 * inv
                if v < n[s]: n[s] = v; de[s] = s; by[s] = (0xC0 if inv else 0x40) | int(sum(32 >> i for i in range(6) if e[T, i] < e[P, i]))
                for c in range(8):
                    v = b + suma[P, x] + .06; z = c << 3 | p
                    if c != t and v < n[z]: n[z] = v; de[z] = s; by[z] = c | (0x80 if inv else 0)
                    R = 7 - c if inv else c; v = b + suma[R, x] + .06; z = t << 3 | c
                    if c != p and v < n[z]: n[z] = v; de[z] = s; by[z] = 16 | c | (0x80 if inv else 0)
        vol.append((de, by)); co = n
    s = int(co.argmin()); r = []
    for de, by in reversed(vol): r.append(int(by[s])); s = int(de[s])
    return bytes(r[::-1])
def convierte(o): return b"".join(linea(f) for f in o)
def ve(b):
    """bytes de la pantalla -> colores, como los pinta el Oric"""
    b = np.frombuffer(bytes(b), np.uint8).reshape(-1, 40); o = np.zeros((len(b), 240), np.uint8)
    for y, f in enumerate(b):
        t, p = 7, 0
        for x, c in enumerate(f):
            c = int(c); q = 0
            if not c & 0x60:
                if c & 0x18 == 0: t = c & 7
                elif c & 0x18 == 16: p = c & 7
            else: q = c & 63
            T, P = (7 - t, 7 - p) if c & 128 else (t, p)
            o[y, 6 * x:6 * x + 6] = [T if q >> 5 - i & 1 else P for i in range(6)]
    return o
def rotulo(o, txt, x, y, w, h, tintas, borde=None):
    f = ImageFont.truetype(FU, 200); b = f.getbbox(txt); m = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), txt, font=f, fill=255); m = np.asarray(m.resize((w, h), Image.LANCZOS)) > 112
    if borde is not None:
        for dy, dx in ((2, 2), (1, 1)): o[y + dy:y + dy + h, x + dx:x + dx + w][m] = borde
    for j in range(h): o[y + j, x:x + w][m[j]] = tintas[j * len(tintas) // h]
def titulo():
    """48 lineas"""
    o = np.zeros((48, 240), np.uint8); rotulo(o, "RONINGASA", 12, 1, 216, 27, (BLA, BLA, AMA, AMA, AMA, AMA, ROJ, ROJ), None); rotulo(o, "RONIN", 66, 31, 108, 16, (BLA, AMA, AMA, AMA, ROJ, ROJ), None); return o
def pagoda(d, cx, base, k, c, teja, luz):
    R = lambda x0, y0, x1, y1, q: d.rectangle([(cx + x0 * k) * 4, (base + y0 * k) * 4, (cx + x1 * k) * 4 - 1, (base + y1 * k) * 4 - 1], fill=q); y = 0; w = 20
    for n in range(4):
        h = 14 if not n else 10; R(-w + 7, y - h, w - 7, y, c)
        for v in ((-w * .36, 0, w * .36) if n < 2 else (0,)): R(v - 1.6, y - h + 3, v + 1.6, y - 2, luz)
        y -= h; t = [(-w - 5, y - 3), (-w, y + 1), (w, y + 1), (w + 5, y - 3), (w - 4, y - 4), (w - 8, y - 8), (-w + 8, y - 8), (-w + 4, y - 4)]; d.polygon([((cx + a * k) * 4, (base + b * k) * 4) for a, b in t], fill=teja); y -= 7; w -= 3.4
    R(-1, y - 12, 1, y, teja); R(-3, y - 8, 3, y - 7, teja)
def paisaje():
    """92 lineas: la luna, los montes y dos pagodas"""
    W, H = 240, 92; im = Image.new("P", (W * 4, H * 4), 0); d = ImageDraw.Draw(im); random.seed(4); E = lambda x, y, a, c, b: d.ellipse([(x - a) * 4, (y - b) * 4, (x + a) * 4, (y + b) * 4], fill=c); M = lambda p, c: d.polygon([(x * 4, y * 4) for x, y in p], fill=c)
    for _ in range(26): x, y = random.randrange(0, W), random.randrange(2, 44); d.rectangle([x * 4, y * 4, x * 4 + 3, y * 4 + 3], fill=random.choice((BLA, CIA, BLA)))
    E(120, 46, 36, AMA, 42)
    for x, y, a in ((101, 36, 6), (129, 22, 8), (113, 56, 5), (139, 52, 6), (112, 14, 3)): E(x, y, a, ROJ, a * 1.15)
    a = [(0, 70), (27, 56), (52, 66), (84, 46), (110, 66), (147, 50), (180, 68), (212, 54), (240, 64), (240, 92), (0, 92)]
    M(a, CIA); M([(x, y + 5 + (4 if i % 2 else 0)) for i, (x, y) in enumerate(a[:-2])] + a[-2:], AZU)
    b = [(0, 84), (45, 77), (98, 84), (158, 78), (202, 83), (240, 78), (240, 92), (0, 92)]; M(b, NEG)
    pagoda(d, 32, 91, .95, ROJ, ROJ, AMA); pagoda(d, 208, 91, .82, ROJ, ROJ, AMA)
    q = np.asarray(im).reshape(H, 4, W, 4).transpose(0, 2, 1, 3).reshape(H, W, 16); o = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W): o[y, x] = np.bincount(q[y, x], minlength=8).argmax()
    return o
def menu(): return convierte(titulo()), convierte(paisaje())
if __name__ == "__main__":
    import dibujos as D
    C = D.modulo("gencpc", "../../cpc/src/genera.py"); t, p = menu(); print(len(C.lz(t)), len(C.lz(p)), len(C.lz(b"".join(t[i::40] for i in range(40)))), len(C.lz(b"".join(p[i::40] for i in range(40)))))
    a = np.vstack([PAL[titulo()], PAL[paisaje()]]); b = PAL[ve(t + p)]; Image.fromarray(np.hstack([a, b]).astype(np.uint8)).resize((480 * 3 + 480, 152 * 4), 0).save(sys.argv[1])
