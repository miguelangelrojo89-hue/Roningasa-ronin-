"""Pantallas del MSX: portada (la ilustracion original) y menu. En la pantalla 2 cada linea de 8 puntos lleva sus dos colores: se eligen los que menos error dan."""
import itertools, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import dibujos as D
Z = D.modulo("panzx", "../../zx/src/pantallas.py"); PAL = D.PAL; PESO = np.array([.6, 1., .5]); FU = Z.FU
def rotulo(im, txt, x, y, w, h, tintas):
    """letras con serifa sobre negro, cada linea de un color"""
    f = ImageFont.truetype(FU, 200); b = f.getbbox(txt); m = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), txt, font=f, fill=255)
    m = np.asarray(m.resize((w, h), Image.LANCZOS)) > 110
    for j in range(h): im[y + j, x:x + w][m[j]] = tintas[j * len(tintas) // h]
def empaqueta(im):
    """(H, 256) numeros de color, con dos por cada 8 puntos -> puntos y colores en el orden de la VRAM (cuadro a cuadro)"""
    H = im.shape[0]; p = np.zeros((H, 32), np.uint8); c = np.zeros((H, 32), np.uint8); ult = 0xF1
    for r in range(0, H, 8):
        for x in range(32):
            for y in range(r, r + 8):
                q = im[y, 8 * x:8 * x + 8]; u = sorted(set(q.tolist())); assert len(u) < 3
                if len(u) == 1:                                   # si sirve el color de la linea anterior, se repite: ocupa menos
                    if ult & 15 == u[0]: p[y, x] = 0
                    elif ult >> 4 == u[0]: p[y, x] = 255
                    elif u[0] == 1: p[y, x] = 0; ult = 0xF1
                    else: p[y, x] = 255; ult = u[0] << 4 | 1
                else:
                    a, b = max(u), min(u)
                    p[y, x] = int("".join("1" if v == a else "0" for v in q.tolist()), 2); ult = a << 4 | b
                c[y, x] = ult
    f = lambda m: m.reshape(H // 8, 8, 32).transpose(0, 2, 1).tobytes(); return f(p), f(c)
def ve(im): return PAL[im].astype(np.uint8)
def menu():
    """la luna roja, los montes y las pagodas del Spectrum, con mas color; 144 lineas"""
    import random
    W, H = 256, 144; im = Image.new("P", (W * 4, H * 4), 1); d = ImageDraw.Draw(im); random.seed(4); E = lambda x, y, a, c: d.ellipse([(x - a) * 4, (y - a) * 4, (x + a) * 4, (y + a) * 4], fill=c)
    for _ in range(34): x, y = random.randrange(W), random.randrange(56, 104); d.rectangle([x * 4, y * 4, x * 4 + 3, y * 4 + 3], fill=random.choice((15, 14, 11)))
    E(128, 100, 45, 1); E(128, 100, 44, 8)
    for x, y, a in ((104, 92, 7), (138, 78, 9), (120, 112, 5), (150, 108, 6)): E(x, y, a, 6)
    M = lambda p, c: d.polygon([(x * 4, y * 4) for x, y in p], fill=c); a = [(0, 128), (30, 112), (58, 122), (92, 100), (120, 120), (160, 106), (196, 124), (226, 108), (256, 118), (256, 144), (0, 144)]
    M(a, 5); M([(x, y + 7) for x, y in a[:-2]] + a[-2:], 4); M([(0, 138), (60, 130), (120, 137), (190, 130), (256, 138), (256, 144), (0, 144)], 1)
    Z.pagoda(d, 36, 144, 1, 1, 11); Z.pagoda(d, 214, 144, .85, 1, 11)
    q = np.asarray(im).reshape(H, 4, W, 4).transpose(0, 2, 1, 3).reshape(H, W, 16); o = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W): o[y, x] = np.bincount(q[y, x], minlength=16).argmax()
    rotulo(o, "RONINGASA", 8, 1, 240, 30, (15, 15, 11, 11, 11, 10, 10, 9, 8, 6)); rotulo(o, "RONIN", 72, 34, 112, 21, (15, 11, 11, 10, 9, 8))
    for y in range(H):                                             # como mucho dos colores por cada 8 puntos
        for c in range(0, W, 8):
            r = o[y, c:c + 8]; n = np.bincount(r, minlength=16); k = np.argsort(-n, kind="stable")[:2]
            for i in range(8):
                if r[i] not in k: r[i] = min(k, key=lambda z: ((PAL[z] - PAL[r[i]]) ** 2 * PESO).sum())
    return o
# colores de cada zona de la ilustracion (las zonas y sus limites son los del Spectrum), del mas oscuro al mas claro
RAMPA = {65: (4, 5), 4: (12, 2), 67: (13, 14), 3: (4, 14), 6: (6, 10), 66: (8, 15), 71: (14, 15), 69: (5, 7), 70: (10, 11)}; CARA = (9, 11)
def carga(alto=152, paso=4, trama=1.2, corte=.62):
    y0, y1, cx = 100, 480, 776; an = (y1 - y0) * 256 / alto; x0 = cx - an / 2; e = alto / (y1 - y0)
    im = Image.open(os.path.join(AQ, "../../src/graficos/original/presentacion_original.jpg")).convert("L"); g = np.asarray(im, float); g = g + 1.1 * (g - np.asarray(im.filter(ImageFilter.GaussianBlur(5)), float))
    g = np.asarray(Image.fromarray(np.clip(g, 0, 255).astype("uint8")).crop((int(x0), y0, int(x0 + an), y1)).resize((256, alto), Image.LANCZOS), float); v = np.zeros((alto, 256)); qui = np.zeros((alto, 256), int)
    for k, (c, pol, lo, hi, ga) in enumerate(Z.ZONAS):
        m = Image.new("L", (256, alto), 0); ImageDraw.Draw(m).polygon([((x - x0) * e, (y - y0) * e) for x, y in pol], fill=1); m = np.asarray(m) > 0
        if not m.any(): continue
        a, b = np.percentile(g[m], (lo, hi)); v[m] = np.clip((g[m] - a) / max(1, b - a), 0, 1) ** ga; qui[m] = k
    ramp = [CARA if k >= len(Z.ZONAS) - 4 and c == 71 else RAMPA[c] for k, (c, *_) in enumerate(Z.ZONAS)]; o = np.ones((alto, 256), np.uint8); r = np.clip((v - .5) * trama + .5, 0, 1)
    par = np.zeros((alto, 32, 2), int)
    for y in range(0, alto, paso):
        for c in range(32):                                            # manda la zona con mas luz; si hay mucha, el claro sobre el oscuro en vez de sobre negro
            z = qui[y:y + paso, 8 * c:8 * c + 8].ravel(); w = v[y:y + paso, 8 * c:8 * c + 8].ravel(); t = np.bincount(z, w + .1, len(ramp)); t[-4:] *= 1.5; os_, cl = ramp[int(t.argmax())]; m = w.mean(); par[y:y + paso, c] = (os_, cl) if m > corte else (1, cl if m > corte * .55 else os_)
    for y in range(alto):
        for x in range(256):
            a, b = par[y, x // 8]; lb = 1. if a != 1 else .8; la = .5 if a != 1 else 0.; on = r[y, x] > (la + lb) / 2; o[y, x] = b if on else a; q = np.clip(r[y, x] - (lb if on else la), -.6, .6) * .7
            if x < 255: r[y, x + 1] += q * 7 / 16
            if y + 1 < alto:
                r[y + 1, x] += q * 5 / 16
                if x: r[y + 1, x - 1] += q * 3 / 16
                if x < 255: r[y + 1, x + 1] += q / 16
    t = np.ones((192, 256), np.uint8); t[36:36 + alto] = o; rotulo(t, "RONINGASA RONIN", 4, 4, 248, 26, (15, 15, 11, 11, 10, 10, 9, 8, 6)); return t
if __name__ == "__main__":
    a = carga(int(sys.argv[2]), int(sys.argv[3])); m = np.ones((192, 256), np.uint8); m[:144] = menu(); im = Image.new("RGB", (520, 192)); im.paste(Image.fromarray(ve(a)), (0, 0)); im.paste(Image.fromarray(ve(m)), (264, 0)); im.resize((1560, 576), 0).save(sys.argv[1])
    C = D.modulo("gencpc", "../../cpc/src/genera.py"); print("portada", [len(C.lz(x)) for x in empaqueta(a)], "menu", [len(C.lz(x)) for x in empaqueta(m[:144])])
