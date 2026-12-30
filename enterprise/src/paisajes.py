"""Cielos, paisajes de fondo y pantallas grandes (168 puntos de ancho, 84 bytes por linea). Todo dibujado aqui salvo la victoria, que sale de la ilustracion original."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from graficos import *
AN, AL = 168, 165
def cielo(*claves, al=AL):
    """claves: (linea, (r, g, b) de 0 a 1). Un color por linea, repartiendo el error hacia abajo"""
    o = []; e = np.zeros(3)
    for y in range(al):
        for (a, p), (b, q) in zip(claves, claves[1:]):
            if a <= y <= b: k = (y - a) / max(1, b - a); v = np.array(p) * (1 - k) + np.array(q) * k; break
        else: v = np.array(claves[-1][1] if y > claves[-1][0] else claves[0][1], float)
        v = v * 255; w = np.clip(v + e, 0, 255); c = min({color(r, g, b) for r in ap(w[0], 7) for g in ap(w[1], 7) for b in ap(w[2], 3)}, key=lambda c: sum(k * (a - b) ** 2 for k, a, b in zip((.6, 1, .5), w, TODOS[c])))
        e = np.clip((w - np.array(TODOS[c])) * .8, -40, 40); o.append(c)
    return bytes(o)
def cielo_liso(*claves):
    """el mismo degradado, a franjas lisas: sin lineas sueltas que hagan rayas"""
    o = []
    for y in range(AL):
        for (a, p), (b, q) in zip(claves, claves[1:]):
            if a <= y <= b: k = (y - a) / max(1, b - a); v = (np.array(p) * (1 - k) + np.array(q) * k) * 255; break
        o.append(min(range(256), key=lambda c: sum(k * (i - j) ** 2 for k, i, j in zip((.6, 1, .5), v, TODOS[c]))))
    for alto in range(1, 5):                              # las franjas de menos de cinco lineas se juntan con la de arriba
        i = 0
        while i < AL:
            j = i
            while j < AL and o[j] == o[i]: j += 1
            if j - i <= alto and i and j < AL: o[i:j] = [o[i - 1]] * (j - i)
            i = j
    return bytes(o)
def ap(v, n): x = v * n / 255; return {max(0, min(n, int(x))), max(0, min(n, int(x) + 1))}
def lienzo(al=AL): im = Image.new("L", (AN * 6, al * 3), 0); return im, ImageDraw.Draw(im)
def baja(im): return np.asarray(im)[1::3, 3::6].astype(int).copy()
def poli(d, pts, c): d.polygon([(x * 6, y * 3) for x, y in pts], fill=c)
def luna(d, x, y, r, c, muerde=0): d.ellipse([(x - r) * 6, (y - 2 * r) * 3, (x + r) * 6, (y + 2 * r) * 3], fill=c); muerde and d.ellipse([(x - r + muerde) * 6, (y - 2 * r - 3) * 3, (x + r + muerde) * 6, (y + 2 * r - 3) * 3], fill=0)
def sierra(d, sem, base, alto, paso, c, pie=AL):
    q = random.Random(sem); x = -10; p = [(-10, pie)]
    while x < AN + 20: p.append((x, base - q.uniform(.1, .35) * alto)); x += q.uniform(.6, 1.2) * paso; p.append((x, base - q.uniform(.6, 1) * alto)); x += q.uniform(.6, 1.2) * paso
    poli(d, p + [(x, pie)], c)
def pagoda(d, cx, base, k, c, luz, pisos=4):
    R = lambda x0, y0, x1, y1, v: d.rectangle([(cx + x0 * k) * 6, (base + y0 * k) * 3, (cx + x1 * k) * 6 - 1, (base + y1 * k) * 3 - 1], fill=v); y = 0; w = 13
    for n in range(pisos):
        h = 17 if not n else 11; R(-w + 4, y - h, w - 4, y, c)
        for v in ((-w * .42, 0, w * .42) if n < 2 else (0,)): R(v - 1, y - h + 4, v + 1, y - 4, luz)
        y -= h; poli(d, [(cx + a * k, base + b * k) for a, b in ((-w - 4, y - 2), (-w - 1, y + 1), (w + 1, y + 1), (w + 4, y - 2), (w - 3, y - 2), (w - 6, y - 7), (-w + 6, y - 7), (-w + 3, y - 2))], c); y -= 6; w -= 2.2
    R(-.5, y - 14, .5, y, c); R(-1.5, y - 10, 1.5, y - 9, c)
def torii(d, x, base, k, c):
    R = lambda x0, y0, x1, y1: d.rectangle([(x + x0 * k) * 6, (base + y0 * k) * 3, (x + x1 * k) * 6 - 1, (base + y1 * k) * 3 - 1], fill=c)
    R(-13, -44, -10, 0); R(10, -44, 13, 0); R(-15, -36, 15, -32); R(-1, -44, 1, -36); poli(d, [(x + a * k, base + b * k) for a, b in ((-21, -54), (-17, -45), (17, -45), (21, -54), (14, -51), (-14, -51))], c)
def estrellas(r, sem, n, hasta, cc):
    q = random.Random(sem)
    for _ in range(n):
        x, y = q.randrange(AN), q.randrange(2, hasta)
        if r[y, x] == 0: r[y, x] = q.choice(cc)
def p_noche():
    im, d = lienzo(); luna(d, 134, 36, 13, GRI, 6); sierra(d, 3, 128, 60, 26, AZU); sierra(d, 8, 150, 44, 17, NEG); pagoda(d, 34, 152, .9, NEG, PAJ); r = baja(im); estrellas(r, 1, 46, 90, (GRI, BLA, AZU)); return r
def p_alba():
    im, d = lienzo(); luna(d, 44, 112, 17, PAJ); sierra(d, 21, 150, 52, 30, MAL); sierra(d, 5, 160, 38, 20, NEG); torii(d, 126, 160, 1, NEG); return baja(im)
def p_tormenta():
    im, d = lienzo(); q = random.Random(7)
    for x, y, a, c in ((20, 16, 34, AZU), (80, 10, 44, NEG), (140, 20, 36, AZU), (52, 26, 30, NEG), (112, 30, 30, NEG), (6, 34, 24, NEG), (164, 36, 24, NEG)): d.ellipse([(x - a) * 6, (y - 13) * 3, (x + a) * 6, (y + 13) * 3], fill=c)
    sierra(d, 12, 152, 66, 22, NEG); r = baja(im)
    for _ in range(90):
        x, y = q.randrange(8, AN), q.randrange(40, 140)
        for i in range(3):
            if r[y + 2 * i, x - i] == 0: r[y + 2 * i, x - i] = AZU
    return r
def p_bambu():
    im, d = lienzo(); q = random.Random(4); luna(d, 90, 44, 12, GRI)
    for c, n, a in ((VER, 5, 1.2), (NEG, 7, 2.2)):
        for i in range(n):
            x = (i + q.uniform(.15, .85)) * AN / n; k = q.choice((-2, 0, 2))
            for y in range(0, AL, 17): x1 = x + k * y / AL; d.rectangle([(x1 - a / 2) * 6, y * 3, (x1 + a / 2) * 6, (y + 15) * 3], fill=c); d.rectangle([(x1 - a / 2 - .5) * 6, (y + 15) * 3, (x1 + a / 2 + .5) * 6, (y + 16) * 3], fill=c)
            for _ in range(2):
                y = q.uniform(4, 100); s = q.choice((-1, 1))
                for j in range(3): poli(d, [(x, y + 5 * j), (x + s * 5, y + 5 * j + 3), (x + s * q.uniform(9, 14), y + 5 * j + 10), (x + s * 4, y + 5 * j + 6)], c)
    return baja(im)
def p_ocaso():
    im, d = lienzo(); luna(d, 84, 96, 24, NAR); sierra(d, 33, 152, 40, 28, ROJ)
    for y in (84, 93, 101, 108, 114): d.rectangle([56 * 6, y * 3, 112 * 6, (y + 2) * 3 - 1], fill=0)
    sierra(d, 14, 162, 30, 15, NEG); pagoda(d, 138, 158, 1.1, NEG, 0); pagoda(d, 18, 160, .7, NEG, 0, 3); return baja(im)
def p_nieve():
    im, d = lienzo(); luna(d, 30, 34, 9, CEL); poli(d, [(20, AL), (92, 44), (100, 44), (AN, 142), (AN, AL)], AZU); poli(d, [(66, 88), (92, 44), (100, 44), (128, 84), (116, 80), (108, 92), (98, 78), (88, 94), (78, 80)], GRI)
    sierra(d, 9, 158, 34, 18, NEG); r = baja(im); estrellas(r, 6, 70, 120, (GRI, CEL)); return r
PAISAJES = [
 ("noche", p_noche, cielo_liso((0, (.0, .0, .12)), (70, (.05, .08, .38)), (164, (.26, .2, .55)))),
 ("alba", p_alba, cielo_liso((0, (.04, .03, .25)), (60, (.3, .1, .4)), (110, (.62, .24, .34)), (164, (.8, .45, .2)))),
 ("tormenta", p_tormenta, cielo_liso((0, (.02, .06, .1)), (80, (.1, .2, .28)), (164, (.24, .34, .34)))),
 ("bambu", p_bambu, cielo_liso((0, (.0, .08, .08)), (90, (.02, .24, .18)), (164, (.12, .4, .16)))),
 ("ocaso", p_ocaso, cielo_liso((0, (.16, .0, .16)), (70, (.46, .05, .12)), (120, (.72, .24, .02)), (164, (.8, .42, .05)))),
 ("nieve", p_nieve, cielo_liso((0, (.0, .06, .22)), (80, (.06, .22, .46)), (164, (.3, .48, .62)))),
]
# en la arena los tonos del suelo son del Shogun hasta el piso (linea 154)
def arena():
    im, d = lienzo(); luna(d, 119, 66, 27, ROJ)
    for x, y, a in ((104, 42, 5), (122, 60, 7), (112, 84, 4), (130, 34, 3)): d.ellipse([x * 6, y * 3, (x + a) * 6, (y + 2 * a) * 3], fill=0)
    for y, x0, x1 in ((40, 84, 122), (44, 78, 116), (70, 116, 164), (74, 124, 156)): d.rectangle([x0 * 6, y * 3, x1 * 6, (y + 2) * 3 - 1], fill=0)
    sierra(d, 2, 138, 40, 24, NEG); pagoda(d, 56, 154, 1.25, NEG, PAJ); pagoda(d, 142, 154, .8, NEG, PAJ); r = baja(im); r[:, :18] = NEG; r[:, 17] = GRI; r[:, 16] = AZU
    P = cpc("pantalla")
    for n in range(5): P.pon_kanji(r, n, 1, 1 + n * 31, 15, 27, ROJ, ROJ, AZU)
    return r
CIELO_ARENA = [cielo_liso((0, (.0, .0, .14)), (90, (.1, .06, .4)), (154, (.34, .12, .4)), (164, (0, 0, 0))), cielo_liso((0, (.12, .0, .16)), (90, (.36, .06, .24)), (154, (.6, .24, .1)), (164, (0, 0, 0))), cielo_liso((0, (.2, .0, .0)), (90, (.5, .03, .0)), (154, (.8, .3, .0)), (164, (0, 0, 0)))]
ALMENU = 138
def menu():
    """el sol va con la tinta 3, que cambia en cada linea"""
    im, d = lienzo(ALMENU); luna(d, 128, 92, 23, NAR)
    sierra(d, 41, 112, 40, 26, MAL, 122); sierra(d, 5, 122, 24, 17, NEG, 122); d.rectangle([0, 121 * 3, AN * 6, ALMENU * 3], fill=AZU); pagoda(d, 27, 122, 1, NEG, PAJ); torii(d, 72, 126, .62, ROJ); r = baja(im); estrellas(r, 4, 40, 62, (BLA, GRI, AZU)); q = random.Random(9)
    for y in range(122, ALMENU):
        k = (y - 120) / 18; an = 21 - 5 * k
        for x in range(AN):
            if abs(x - 128) < an and (x * 7 + y * 5) % 11 > 3 and y % 2: r[y, x] = NAR
            elif q.random() < .05 and x > 2: r[y, x - 3:x + 1] = CEL
    P = cpc("pantalla"); con = {1: BLA, 2: AMA, 3: PIE, 4: ROJ}
    P.pon(r, P.rotulo("RONINGASA", 160, 37), 4, 4, con.get); P.pon(r, P.rotulo("RONIN", 72, 23), 48, 41, con.get); return r
CIELO_MENU = cielo((0, (.0, .0, .16)), (50, (.2, .04, .42)), (90, (.62, .16, .36)), (121, (.95, .5, .2)), (122, (.1, .1, .4)), (137, (.0, .0, .1)), al=ALMENU)
SOL_MENU = cielo((0, (1, 1, .5)), (46, (1, 1, .4)), (80, (1, .75, .1)), (122, (1, .25, .1)), (137, (.8, .2, .2)), al=ALMENU)
ALFIN = 106
def victoria():
    """la ilustracion original, con 8 colores a medida y los 8 de un grupo del chip"""
    im = Image.open(os.path.join(AQ, "../../src/graficos/original/presentacion_original.jpg")).convert("RGB"); y0, y1 = 84, 400; an = (y1 - y0) * 4 / 3 * 192 / ALFIN * .96; x0 = max(0, min(im.width - an, 738 - an * .53))
    im = im.crop((int(x0), y0, int(x0 + an), y1)); f = np.asarray(im, float); l = f.max(2) / 255; g = np.asarray(Image.fromarray((l * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(45)), float) / 255
    q = np.clip(l, .004, 1) ** (.42 + .5 * g) * (.62 + .5 * g); f = f / np.maximum(1, f.max(2, keepdims=True)) * q[..., None] * 255
    a = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype("uint8")).resize((AN, ALFIN), Image.LANCZOS), float); m = a.mean(2, keepdims=True); a = np.clip(m + (a - m) * 1.6, 0, 255); a = np.clip((a - 112) * 1.25 + 112, 0, 255)
    P = np.array(TODOS, float); w = np.array([.6, 1, .5]); D = ((a[:, :, None, :] - P) ** 2 * w).sum(-1).reshape(-1, 256); mejor = None
    for bias in range(32):
        gr = [bias << 3 | i for i in range(8)]; m = D[:, gr].min(1); el = [0]; m = np.minimum(m, D[:, 0])
        while len(el) < 8: c = int(np.minimum(m[:, None], D).sum(0).argmin()); el.append(c); m = np.minimum(m, D[:, c])
        if mejor is None or m.sum() < mejor[0]: mejor = m.sum(), bias, el + gr
    _, bias, pal = mejor; B = np.array([[0, 2], [3, 1]]) / 4 - .375; t = np.tile(B, (ALFIN // 2 + 1, AN // 2 + 1))[:ALFIN, :AN, None] * 9
    d = (((a + t)[:, :, None, :] - P[pal]) ** 2 * w).sum(-1).argmin(2)
    for _ in range(3):
        q = d.copy()
        for y in range(1, ALFIN - 1):
            for x in range(1, AN - 1):
                n = (d[y, x - 1], d[y, x + 1], d[y - 1, x], d[y + 1, x])
                if (n[0] == n[1] and n[0] in n[2:] or n[2] == n[3] and n[2] in n[:2]) and d[y, x] not in n: q[y, x] = n[0] if n[0] == n[1] else n[2]
        d = q
    return d, bias, pal[:8]
def pinta(r, pal, z=4):
    """pal(y) -> 16 colores"""
    h, w = len(r), len(r[0]); o = np.zeros((h, w, 3), "uint8")
    for y in range(h): p = [TODOS[c] for c in pal(y)]; o[y] = [p[c] for c in r[y]]
    return Image.fromarray(o).resize((w * 2 * z // 2, h * z // 2), 0)
FIJ = [BIAS << 3 | i for i in range(8)]
if __name__ == "__main__":
    W = [0, color(7, 7, 3), color(7, 7, 1), color(7, 4, 0), color(7, 5, 2)]; S = lambda c, s: (lambda y: [c[y]] + W[1:] + list(s) + FIJ); f = []
    for i, (n, p, c) in enumerate(PAISAJES): f.append(pinta(p(), S(c, SUELO[i])))
    f.append(pinta(arena(), S(CIELO_ARENA[0], FASES[0]))); r = menu(); f.append(pinta(r, lambda y: [CIELO_MENU[y], W[1], W[2], SOL_MENU[y], W[3], 0, 0, 0] + FIJ)); d, b, p = victoria(); f.append(pinta(d, lambda y: p + [b << 3 | i for i in range(8)]))
    o = Image.new("RGB", (3 * 680, 3 * 340), (60, 60, 60)); [o.paste(x, (i % 3 * 680, i // 3 * 340)) for i, x in enumerate(f)]; o.save(sys.argv[1])
