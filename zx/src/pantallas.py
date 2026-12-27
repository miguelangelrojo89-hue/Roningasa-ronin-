"""Pantallas del Spectrum: portada (la ilustracion original) y menu. Cada cuadro de 8 x 8 lleva dos colores: se eligen los que menos error dan y se trama entre ellos."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); FU = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
COL = np.array([[(255 if b else 205) * (c >> 1 & 1), (255 if b else 205) * (c >> 2 & 1), (255 if b else 205) * (c & 1)] for b in (0, 1) for c in range(8)], float)
PESO = np.array([.6, 1., .5]); BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
def convierte(a, trama=1.0):
    """(192, 256, 3) -> puntos (192, 256) y atributos (24, 32)"""
    H, W = a.shape[0] // 8, a.shape[1] // 8; bit = np.zeros((H * 8, W * 8), np.uint8); at = np.zeros((H, W), np.uint8); U = np.tile(BAY, (2, 2))
    par = [(p, t, b) for b in (0, 1) for p in range(8) for t in range(p + 1, 8)]
    for r in range(H):
        for c in range(W):
            q = a[r * 8:r * 8 + 8, c * 8:c * 8 + 8]; me = None
            for p, t, b in par:
                A, B = COL[p + 8 * b], COL[t + 8 * b]; d = B - A; k = np.clip(((q - A) * PESO * d).sum(2) / (PESO * d * d).sum(), 0, 1); k = np.clip((k - .5) / trama + .5, 0, 1) if trama else (k > .5).astype(float)
                m = A + k[..., None] * d; e = (((q - m) ** 2) * PESO).sum() + (k * (1 - k) * (PESO * d * d).sum() * .16).sum()       # la trama fuerte tambien molesta
                if me is None or e < me[0] - 1e-6: me = e, p, t, b, k
            _, p, t, b, k = me; z = k > U
            if z.mean() > .5 and t != 0: p, t, z = t, p, ~z
            if z.all(): p, t = t, p; z = ~z
            if not z.any(): t = 7 if p == 0 else 0
            bit[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = z; at[r, c] = b << 6 | p << 3 | t
    return bit, at
def ve(bit, at):
    b = at.repeat(8, 0).repeat(8, 1); return COL[np.where(bit, b & 7, b >> 3 & 7) + 8 * (b >> 6 & 1)].astype(np.uint8)
def lineal(bit): return np.packbits(bit, 1).tobytes()
def scr(bit, at):
    o = bytearray(6912); l = np.packbits(bit, 1)
    for y in range(192): p = (y & 7) << 8 | (y >> 3 & 7) << 5 | (y >> 6) << 11; o[p:p + 32] = l[y].tobytes()
    o[6144:] = at.tobytes(); return bytes(o)
def rotulo(bit, at, txt, x, r, w, filas, tintas):
    """letras con serifa en w puntos por filas*8 lineas, un color por fila de cuadros, sobre negro"""
    f = ImageFont.truetype(FU, 200); b = f.getbbox(txt); im = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(im).text((-b[0], -b[1]), txt, font=f, fill=255); h = filas * 8 - 2
    m = np.asarray(im.resize((w, h), Image.LANCZOS)) > 110; y = r * 8 + 1; c0, c1 = x // 8, (x + w + 7) // 8
    bit[r * 8:(r + filas) * 8, c0 * 8:c1 * 8] = 0; bit[y:y + h, x:x + w] = m
    for k in range(filas): at[r + k, c0:c1] = 64 | tintas[k]
# zonas de la ilustracion (en sus propios puntos): color, contorno, percentiles que pasan a negro y a lleno, curva. Manda la ultima
ZONAS = [
 (65, [(0, 0), (1376, 0), (1376, 768), (0, 768)], 45, 99.7, 1.5),                                                            # cielo
 (4, [(440, 240), (560, 225), (640, 235), (680, 300), (740, 330), (760, 400), (440, 400)], 35, 99, 1.1),                      # arboles
 (67, [(840, 45), (1000, 45), (1005, 130), (1030, 130), (1080, 190), (1060, 330), (930, 300), (840, 190)], 30, 98, 1.0),      # castillo
 (3, [(900, 300), (1140, 250), (1140, 480), (900, 480)], 45, 99.5, 1.2),                                                      # muralla
 (6, [(440, 400), (720, 400), (700, 480), (440, 480)], 45, 99.5, 1.2),                                                        # suelo
 (66, [(940, 395), (1050, 400), (1050, 500), (940, 480)], 45, 98, .9),                                                        # katanas
 (71, [(440, 150), (670, 165), (670, 225), (600, 235), (440, 235)], 72, 99.3, 1.0), (71, [(520, 270), (600, 290), (640, 340), (740, 335), (735, 400), (640, 400), (560, 350)], 62, 98.5, .9),   # estrellas y estelas
 (69, [(572, 232), (670, 250), (740, 225), (820, 215), (880, 203), (960, 260), (1030, 315), (1030, 345), (965, 325), (895, 310), (900, 385), (960, 480), (650, 480), (690, 440), (755, 420), (735, 335), (650, 310), (575, 275)], 22, 98.5, .75),  # ropa
 (71, [(495, 195), (555, 195), (585, 240), (570, 268), (500, 260)], 25, 97, .8), (71, [(1012, 318), (1085, 335), (1080, 375), (1020, 365)], 25, 97, .8),                                       # manos
 (71, [(728, 180), (822, 178), (822, 235), (795, 255), (735, 250)], 18, 92, .8),                                              # cara
 (70, [(664, 218), (668, 180), (700, 140), (745, 108), (800, 112), (884, 150), (884, 170), (822, 186), (735, 192), (700, 218)], 12, 95, .8)]                                                    # sombrero
def carga():
    y0, y1, cx, al = 100, 480, 776, 168; an = (y1 - y0) * 256 / al; x0 = cx - an / 2; e = al / (y1 - y0)
    im = Image.open(os.path.join(AQ, "../../src/graficos/original/presentacion_original.jpg")).convert("L"); g = np.asarray(im, float); g = g + 1.1 * (g - np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float))
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype("uint8")).crop((int(x0), y0, int(x0 + an), y1)).resize((256, al), Image.LANCZOS), float); v = np.zeros((al, 256)); qui = np.zeros((al, 256), int)
    for k, (c, pol, lo, hi, ga) in enumerate(ZONAS):
        m = Image.new("L", (256, al), 0); ImageDraw.Draw(m).polygon([((x - x0) * e, (y - y0) * e) for x, y in pol], fill=1); m = np.asarray(m) > 0
        if not m.any(): continue
        a, b = np.percentile(g[m], (lo, hi)); v[m] = np.clip((g[m] - a) / max(1, b - a), 0, 1) ** ga; qui[m] = k
    w = np.clip((v - .5) * 1.25 + .5, 0, 1); bit = np.zeros((192, 256), np.uint8); at = np.zeros((24, 32), np.uint8); r = w.copy()
    for y in range(al):                                                # difusion de error suave
        for x in range(256):
            o = r[y, x] > .5; q = (r[y, x] - o) * .8; bit[y + 24, x] = o
            if x < 255: r[y, x + 1] += q * 7 / 16
            if y + 1 < al:
                r[y + 1, x] += q * 5 / 16
                if x: r[y + 1, x - 1] += q * 3 / 16
                if x < 255: r[y + 1, x + 1] += q / 16
    for f in range(21):
        for c in range(32):                                            # el color de la zona que mas puntos encendidos tiene en el cuadro
            z = qui[f * 8:f * 8 + 8, c * 8:c * 8 + 8].ravel(); b = bit[24 + f * 8:32 + f * 8, c * 8:c * 8 + 8].ravel(); t = np.bincount(z, b * 1. + .1, len(ZONAS)); t[-4:] *= 1.5; at[3 + f, c] = ZONAS[int(t.argmax())][0]
    rotulo(bit, at, "RONINGASA RONIN", 4, 0, 248, 3, (7, 6, 2)); return bit, at
def pagoda(d, cx, base, k, c, luz):
    R = lambda x0, y0, x1, y1, q: d.rectangle([(cx + x0 * k) * 4, (base + y0 * k) * 4, (cx + x1 * k) * 4 - 1, (base + y1 * k) * 4 - 1], fill=q); y = 0; w = 20
    for n in range(4):
        h = 14 if not n else 9; R(-w + 7, y - h, w - 7, y, c)
        for v in ((-w * .3, 0, w * .3) if n < 2 else (0,)): R(v - 1.5, y - h + 3, v + 1.5, y - 2, luz)
        y -= h; t = [(-w - 5, y - 3), (-w, y + 1), (w, y + 1), (w + 5, y - 3), (w - 5, y - 3), (w - 9, y - 7), (-w + 9, y - 7), (-w + 5, y - 3)]
        d.polygon([((cx + a * k) * 4, (base + b * k) * 4) for a, b in t], fill=c); y -= 6; w -= 3.5
    R(-1, y - 14, 1, y, c); R(-3, y - 9, 3, y - 8, c)
def menu():
    """luna roja, montes y pagodas en silueta: dibujado aqui para que ocupe poco"""
    W, H = 256, 192; im = Image.new("RGB", (W * 4, H * 4), (0, 0, 0)); d = ImageDraw.Draw(im); random.seed(4); N = (0, 0, 0)
    d.ellipse([84 * 4, 56 * 4, 172 * 4, 144 * 4], fill=(255, 0, 0))
    for x, y, a in ((104, 92, 7), (138, 78, 9), (120, 112, 5), (150, 108, 6)): d.ellipse([(x - a) * 4, (y - a) * 4, (x + a) * 4, (y + a) * 4], fill=(205, 0, 0))
    M = lambda p, c: d.polygon([(x * 4, y * 4) for x, y in p], fill=c)
    M([(0, 128), (30, 112), (58, 122), (92, 100), (120, 120), (160, 106), (196, 124), (226, 108), (256, 118), (256, 144), (0, 144)], (0, 0, 205))
    M([(0, 138), (60, 130), (120, 137), (190, 130), (256, 138), (256, 144), (0, 144)], N)
    pagoda(d, 36, 144, 1, N, (255, 255, 0)); pagoda(d, 214, 144, .85, N, (255, 255, 0))
    a = np.asarray(im.resize((W, H), Image.BOX), float); bit, at = convierte(a, 0)
    for _ in range(34):                                                # estrellas
        x, y = random.randrange(W), random.randrange(56, 104)
        if not a[y // 8 * 8:y // 8 * 8 + 8, x // 8 * 8:x // 8 * 8 + 8].any(): bit[y, x] = 1; at[y // 8, x // 8] = random.choice((71, 70, 7))
    bit[144:] = 0; at[18:] = 7
    rotulo(bit, at, "RONINGASA", 8, 0, 240, 4, (7, 6, 6, 2)); rotulo(bit, at, "RONIN", 72, 4, 112, 3, (7, 6, 2)); return bit, at
if __name__ == "__main__":
    a, b = carga(), menu(); im = Image.new("RGB", (520, 192)); im.paste(Image.fromarray(ve(*a)), (0, 0)); im.paste(Image.fromarray(ve(*b)), (264, 0)); im.resize((1560, 576), 0).save(sys.argv[1])
    sys.path.insert(0, os.path.join(AQ, "../../cpc/src")); import genera; print("portada", len(genera.lz(scr(*a))), "menu", len(genera.lz(lineal(b[0][:144]) + b[1][:18].tobytes())))
