"""Pantallas del C64 en multicolor (160 x 200): portada (la ilustracion original) y menu (dibujado aqui). En cada cuadro caben el negro y tres colores."""
import itertools, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import dibujos as D
PAL = D.PAL; PESO = np.array([.6, 1., .5]); FU = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
def cuadros(a, tr=0., malos=()):
    """(H, W, 3) -> colores (H, W) con el negro y como mucho tres mas por cuadro de 4 x 8; tr = fuerza de la trama"""
    H, W, _ = a.shape; o = np.zeros((H, W), np.uint8); b = a + (np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W, None] * tr); d = ((b[:, :, None] - PAL[None, None]) ** 2 * PESO).sum(-1)
    for m in malos: d[:, :, m] += 1e6
    for y in range(0, H, 8):
        for x in range(0, W, 4):
            q = d[y:y + 8, x:x + 4].reshape(-1, 16); el = [0]
            for _ in range(3): el.append(min(range(1, 16), key=lambda c: np.minimum(q[:, el].min(1), q[:, c]).sum()))
            for _ in range(2):
                for i in (1, 2, 3): r = [e for j, e in enumerate(el) if j != i]; el[i] = min(range(1, 16), key=lambda c: np.minimum(q[:, r].min(1), q[:, c]).sum())
            o[y:y + 8, x:x + 4] = np.array(el)[q[:, el].argmin(1)].reshape(-1, 4)
    return o
def empaqueta(o):
    """-> puntos, matriz (dos colores) y RAM de color. Se procura que cada color caiga siempre en el mismo sitio, para que se comprima"""
    H, W = o.shape; p = bytearray(); m = bytearray(); r = bytearray(); ult = [0, 0, 0]
    for y in range(0, H, 8):
        for x in range(0, W, 4):
            t = o[y:y + 8, x:x + 4]; u = [int(c) for c in np.unique(t) if c]; assert len(u) < 4; s = [None] * 3
            for c in u:
                if c in ult: s[ult.index(c)] = c
            for c in u:
                if c not in s: s[s.index(None)] = c
            s = [ult[i] if c is None else c for i, c in enumerate(s)]; ult = s; q = {0: 0}
            for i in (2, 1, 0): q[s[i]] = i + 1
            q[0] = 0
            for f in t: p.append(sum(q[int(c)] << 6 - 2 * i for i, c in enumerate(f)))
            m.append(s[0] << 4 | s[1]); r.append(s[2])
    return bytes(p), bytes(m), bytes(r)
def rotulo(o, txt, x, y, w, h, tintas, borde=None):
    """letras con serifa, cada franja de un color, con sombra"""
    f = ImageFont.truetype(FU, 200); b = f.getbbox(txt); m = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).text((-b[0], -b[1]), txt, font=f, fill=255); m = np.asarray(m.resize((w, h), Image.LANCZOS)) > 112
    if borde is not None:
        for dy, dx in ((2, 1), (1, 1), (2, 0)):
            z = o[y + dy:y + dy + h, x + dx:x + dx + w]; z[m[:z.shape[0], :z.shape[1]]] = borde
    for j in range(h): o[y + j, x:x + w][m[j]] = tintas[j * len(tintas) // h]
def limita(o):
    """tras pintar encima, vuelve a dejar tres colores por cuadro: quita los que menos se usan"""
    for y in range(0, o.shape[0], 8):
        for x in range(0, o.shape[1], 4):
            t = o[y:y + 8, x:x + 4]; n = np.bincount(t.ravel(), minlength=16); u = [c for c in np.argsort(-n, kind="stable") if n[c] and c]
            for c in u[3:]: t[t == c] = min([0] + u[:3], key=lambda z: ((PAL[z] - PAL[c]) ** 2 * PESO).sum())
    return o
def carga():
    W, H, cielo = 160, 200, 32; im = Image.open(os.path.join(AQ, "../../src/graficos/original/presentacion_original.jpg")).convert("RGB"); y0, y1 = 88, 470; an = (y1 - y0) * 320 / (H - cielo); x0 = 748 - an * .5
    im = im.crop((int(x0) - 40, y0, int(x0 + an) + 40, y1)); f = np.asarray(im, float); l = f.max(2) / 255; g = np.asarray(Image.fromarray((l * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(45)), float) / 255
    q = np.clip(l, .004, 1) ** (.46 + .5 * g) * (.62 + .5 * g); b = np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(6)), float) / 255; q = np.clip(b + (q - b) * 1.9, 0, 1)      # levanta las sombras y marca los bordes
    f = f / np.maximum(1, f.max(2, keepdims=True)) * q[..., None] * 255
    a = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype("uint8")).crop((40, 0, im.width - 40, im.height)).resize((W, H - cielo), Image.LANCZOS), float); m = a.mean(2, keepdims=True); a = np.clip(m + (a - m) * 1.45, 0, 255); a = np.clip((a - 100) * 1.35 + 92, 0, 255)
    o = np.zeros((H, W), np.uint8); o[cielo:] = cuadros(a, 34); rotulo(o, "RONINGASA RONIN", 3, 2, 154, 25, (1, 1, 7, 7, 7, 10, 10, 8, 2), 9); return limita(o)
def pagoda(d, cx, base, k, c, teja, luz):
    R = lambda x0, y0, x1, y1, q: d.rectangle([(cx + x0 * k) * 4, (base + y0 * k) * 4, (cx + x1 * k) * 4 - 1, (base + y1 * k) * 4 - 1], fill=q); y = 0; w = 24
    for n in range(4):
        h = 14 if not n else 10; R(-w + 8, y - h, w - 8, y, c)
        for v in ((-w * .36, 0, w * .36) if n < 2 else (0,)): R(v - 2, y - h + 3, v + 2, y - 2, luz)
        y -= h; t = [(-w - 6, y - 3), (-w, y + 1), (w, y + 1), (w + 6, y - 3), (w - 5, y - 4), (w - 10, y - 8), (-w + 10, y - 8), (-w + 5, y - 4)]
        d.polygon([((cx + a * k) * 4, (base + b * k) * 4) for a, b in t], fill=teja); y -= 7; w -= 4
    R(-1, y - 14, 1, y, teja); R(-4, y - 9, 4, y - 8, teja)
def menu():
    """144 lineas: la luna roja tras los montes, dos pagodas con luces y el mar"""
    W, H = 320, 144; im = Image.new("P", (W * 4, H * 4), 0); d = ImageDraw.Draw(im); random.seed(4); E = lambda x, y, a, c, b=None: d.ellipse([(x - a) * 4, (y - (b or a)) * 4, (x + a) * 4, (y + (b or a)) * 4], fill=c); M = lambda p, c: d.polygon([(x * 4, y * 4) for x, y in p], fill=c)
    for _ in range(46): x, y = random.randrange(0, W, 2), random.randrange(52, 100); d.rectangle([x * 4, y * 4, x * 4 + 7, y * 4 + 3], fill=random.choice((1, 15, 12, 14)))
    E(160, 98, 47, 2); E(158, 96, 43, 10)
    for x, y, a in ((134, 88, 8), (172, 74, 10), (150, 108, 6), (186, 104, 7), (150, 66, 4)): E(x, y, a, 8)
    a = [(0, 122), (36, 108), (70, 118), (112, 98), (146, 118), (196, 102), (240, 120), (282, 106), (320, 116), (320, 144), (0, 144)]
    M(a, 14); M([(x, y + 6 + (3 if i % 2 else 0)) for i, (x, y) in enumerate(a[:-2])] + a[-2:], 6)
    b = [(0, 134), (60, 127), (130, 134), (210, 128), (270, 133), (320, 128), (320, 144), (0, 144)]; M(b, 11); M([(x, y + 4) for x, y in b[:-2]] + b[-2:], 0)
    pagoda(d, 44, 143, 1.05, 9, 2, 7); pagoda(d, 276, 143, .9, 9, 2, 7)
    q = np.asarray(im).reshape(H, 4, W // 2, 8).transpose(0, 2, 1, 3).reshape(H, W // 2, 32); o = np.zeros((H, W // 2), np.uint8)
    for y in range(H):
        for x in range(W // 2): o[y, x] = np.bincount(q[y, x], minlength=16).argmax()
    return limita(o)
def titulo(o): rotulo(o, "RONINGASA", 6, 2, 148, 30, (1, 1, 7, 7, 7, 7, 10, 10, 8, 2), 9); rotulo(o, "RONIN", 46, 35, 68, 19, (1, 7, 7, 7, 10, 8, 2), 9); return limita(o)
def ve(o): return np.repeat(PAL[o].astype(np.uint8), 2, 1)
if __name__ == "__main__":
    a = ve(carga()); m = ve(titulo(menu())); im = Image.new("RGB", (656, 200)); im.paste(Image.fromarray(a), (0, 0)); im.paste(Image.fromarray(m), (336, 0)); im.resize((1968, 600), 0).save(sys.argv[1])
    C = D.modulo("gencpc", "../../cpc/src/genera.py"); print([len(C.lz(x)) for x in empaqueta(carga())], [len(C.lz(x)) for x in empaqueta(titulo(menu()))], [len(C.lz(x)) for x in empaqueta(menu())])
