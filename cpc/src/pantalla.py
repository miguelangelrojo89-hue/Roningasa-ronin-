"""Pantallas grandes. carga(): la ilustracion original a 160x200. victoria(): la misma a 168x192. menu() y arena(): dibujadas aqui, a 168x192."""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__))
from graficos import rgb27
FU = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
P27 = np.array([rgb27(n) for n in range(27)], float)
def rotulo(txt, w, h):
    """letras blancas y amarillas con borde rojo -> (h, w): 0 nada, 1 blanco, 2 amarillo, 3 naranja, 4 rojo"""
    f = ImageFont.truetype(FU, 200); b = f.getbbox(txt); im = Image.new("L", (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(im).text((-b[0], -b[1]), txt, font=f, fill=255)
    a = np.asarray(im.resize((w - 2, h - 3), Image.LANCZOS)) > 118; o = np.zeros((h, w), int)
    for dy in range(4):
        for dx in range(3): o[dy:dy + h - 3, dx:dx + w - 2][a] = 4
    H = h - 3
    for y in range(H): o[y + 1, 1:w - 1][a[y]] = 1 if y < H * .42 else 2 if y < H * .82 else 3
    return o
def pon(d, s, x, y, q=lambda v: v):
    for j in range(s.shape[0]):
        for i in range(s.shape[1]):
            if s[j, i]: d[y + j, x + i] = q(s[j, i])
def foto(W, H, titulo, fijas):
    im = Image.open(os.path.join(AQ, "../../src/graficos/original/presentacion_original.jpg")).convert("RGB")
    cielo = 20 if titulo else 0; y0, y1 = (92, 448) if titulo else (84, 470); an = (y1 - y0) * 4 / 3 * H / (H - cielo); x0 = 738 - an * .53
    im = im.crop((int(x0) - 40, y0, int(x0 + an) + 40, y1)); f = np.asarray(im, float)
    l = f.max(2) / 255; g = np.asarray(Image.fromarray((l * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(45)), float) / 255
    q = np.clip(l, .004, 1) ** (.42 + .5 * g) * (.62 + .5 * g)                    # levanta las sombras y respeta las luces
    b = np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(7)), float) / 255; q = np.clip(b + (q - b) * 1.7, 0, 1)
    f = f / np.maximum(1, f.max(2, keepdims=True)) * q[..., None] * 255
    a = np.asarray(Image.fromarray(np.clip(f, 0, 255).astype("uint8")).crop((40, 0, im.width - 40, im.height)).resize((W, H - cielo), Image.LANCZOS), float)
    if cielo:                                                          # cielo de mas por arriba, para el titulo
        r = a[:3].mean(0, keepdims=True); r = np.repeat(r, cielo, 0) * np.linspace(.3, 1, cielo)[:, None, None]; a = np.vstack([r, a])
    m = a.mean(2, keepdims=True); a = np.clip(m + (a - m) * 1.7, 0, 255); a = np.clip((a - 112) * 1.3 + 116, 0, 255)
    peso = np.array([.55, 1., .5]); todo = ((a[:, :, None, :] - P27[None, None]) ** 2 * peso).sum(-1); el = list(fijas)
    while len(el) < 16: el.append(min((n for n in range(27) if n not in el), key=lambda n: np.sqrt(todo[:, :, el + [n]].min(2)).sum()))
    for _ in range(3):
        for i in range(len(fijas), 16): el[i] = min((n for n in range(27) if n not in el[:i] + el[i + 1:]), key=lambda n: np.sqrt(todo[:, :, el[:i] + [n] + el[i + 1:]].min(2)).sum())
    B = np.array([[0, 2], [3, 1]]) / 4 - .375; b = a + np.tile(B, (H // 2 + 1, W // 2 + 1))[:H, :W, None] * 46
    d = ((b[:, :, None, :] - P27[el][None, None]) ** 2 * peso).sum(-1).argmin(2)
    for _ in range(2):                                                 # quita puntos sueltos en las zonas oscuras
        q = d.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                v = d[y, x]; n = (d[y, x - 1], d[y, x + 1], d[y - 1, x], d[y + 1, x])
                if n[0] == n[1] == n[2] == n[3] != v: q[y, x] = n[0]
        d = q
    return d, el
def carga():
    d, el = foto(160, 200, True, [0, 26, 24, 15, 6]); pon(d, rotulo("RONINGASA RONIN", 156, 27), 2, 3); return d, el
def victoria(): return foto(168, 192, False, [0, 26, 24, 15, 6])
# ---------------------------------------------------------------- dibujo a gran tamano (6x3 por punto) y reduccion
MENU = [0, 26, 24, 15, 6, 1, 11, 4, 18, 5, 13, 3, 2, 16, 12, 20]
def monte(d, pts, c): d.polygon([(x * 6, y * 3) for x, y in pts], fill=c)
def pagoda(d, cx, base, k, cuerpo, teja, luz):
    """cx en puntos, base en lineas, k = tamano"""
    R = lambda x0, y0, x1, y1, c: d.rectangle([(cx + x0 * k) * 6, (base + y0 * k) * 3, (cx + x1 * k) * 6 - 1, (base + y1 * k) * 3 - 1], fill=c)
    y = 0; w = 13
    for n in range(4):
        h = 17 if not n else 11; R(-w + 4, y - h, w - 4, y, cuerpo)
        for v in ((-w * .42, 0, w * .42) if n < 2 else (0,)): R(v - 1, y - h + 4, v + 1, y - 4, luz)
        y -= h; t = [(-w - 4, y - 2), (-w - 1, y + 1), (w + 1, y + 1), (w + 4, y - 2), (w - 3, y - 2), (w - 6, y - 7), (-w + 6, y - 7), (-w + 3, y - 2)]
        d.polygon([((cx + a * k) * 6, (base + b * k) * 3) for a, b in t], fill=teja); y -= 6; w -= 2.2
    R(-.5, y - 14, .5, y, teja); R(-1.5, y - 10, 1.5, y - 9, teja); R(-1.5, y - 7, 1.5, y - 6, teja)
def baja(im): return np.asarray(im)[1::3, 3::6].astype(int).copy()
def kanji(c, w, h):                                                    # los mismos del QL (24x24, de data.h)
    import re
    t = open(os.path.join(AQ, "../../src/juego/data.h")).read(); t = t[t.index("CJK[7][72]="):]; v = [int(x) for x in re.findall(r"\d+", t[t.index("{"):])][72 * c:72 * c + 72]
    a = np.array([[255 * (v[r * 3 + x // 8] >> (7 - x % 8) & 1) for x in range(24)] for r in range(24)], "uint8"); q = np.nonzero(a); a = a[q[0].min():q[0].max() + 1, q[1].min():q[1].max() + 1]
    return np.asarray(Image.fromarray(a).resize((w * 4, h * 4), Image.BICUBIC).resize((w, h), Image.BOX))
def pon_kanji(d, c, x, y, w, h, claro, medio, sombra):
    a = kanji(c, w, h)
    for j in range(h):
        for i in range(w):
            if a[j, i] > 120 and x + i + 1 < d.shape[1]: d[y + j + 1, x + i + 1] = sombra
    for j in range(h):
        for i in range(w):
            if a[j, i] > 100: d[y + j, x + i] = claro if a[j, i] > 165 else medio
def menu():
    W, H = 168, 192; im = Image.new("L", (W * 6, H * 3), 0); d = ImageDraw.Draw(im); random.seed(4)
    for y0, y1, c in ((62, 74, 5), (74, 88, 12), (88, 100, 9), (100, 120, 7)): d.rectangle([0, y0 * 3, W * 6, y1 * 3], fill=c)
    for y0, a, b in ((62, 0, 5), (74, 5, 12), (88, 12, 9), (100, 9, 7)):                    # franjas entrelazadas en los cambios
        for k, o in ((-4, b), (-2, b), (1, a), (3, a)): d.rectangle([0, (y0 + k) * 3, W * 6, (y0 + k + 1) * 3 - 1], fill=o)
    d.ellipse([(108) * 6, 53 * 3, 150 * 6, (53 + 84) * 3], fill=4)                             # el sol
    d.ellipse([(111) * 6, 57 * 3, 147 * 6, (57 + 72) * 3], fill=3); d.ellipse([115 * 6, 61 * 3, 141 * 6, (61 + 52) * 3], fill=2)
    for y in (92, 98, 103, 108): d.rectangle([100 * 6, y * 3, 156 * 6, (y + 1) * 3 - 1], fill=7 if y > 99 else 9)
    monte(d, [(0, 104), (22, 92), (40, 99), (62, 82), (84, 101), (104, 95), (124, 108), (146, 97), (168, 103), (168, 122), (0, 122)], 5)
    monte(d, [(52, 90), (62, 82), (70, 89), (66, 91), (62, 88), (58, 92)], 10); monte(d, [(57, 86), (62, 82), (66, 86), (62, 85)], 1)
    monte(d, [(0, 114), (30, 106), (60, 116), (100, 109), (140, 117), (168, 110), (168, 124), (0, 124)], 0)
    d.rectangle([0, 121 * 3, W * 6, H * 3], fill=5)
    pagoda(d, 27, 122, 1, 11, 4, 2); r = baja(im)
    for _ in range(46):
        x, y = random.randrange(W), random.randrange(2, 60)
        if r[y, x] == 0: r[y, x] = random.choice((1, 10, 6, 12))
    for y in range(122, 192, 2):                                                            # reflejos en el agua
        k = (y - 120) / 72; an = 20 - 9 * k + 4 * math.sin(y * 1.7)
        for x in range(W):
            if abs(x - 129) < an and (x * 7 + y * 5) % 11 > 2 + 3 * k: r[y, x] = 2 if abs(x - 129) < an * .35 and k < .5 else 3 if abs(x - 129) < an * .7 else 4
            elif random.random() < .10 + .1 * k: r[y, max(0, x - 3):x + 1] = 12
            elif random.random() < .015: r[y, x:x + 3] = 9
    for y in range(123, 176, 3):
        for x in range(27 - 9 + (y % 2), 27 + 9): r[y, x] = 11 if (x + y) % 5 else 4
    pon(r, rotulo("RONINGASA", 160, 37), 4, 4); pon(r, rotulo("RONIN", 72, 23), 48, 41)
    for c, x, y in ((0, 148, 130), (1, 148, 160)): pon_kanji(r, c, x, y, 17, 27, 4, 4, 7)
    return r, MENU
def arena():
    """fondo del combate: tintas del juego, solo 11-14 (cambian con la fase) y negro; suelo y marco aparte"""
    W, H = 168, 165; im = Image.new("L", (W * 6, H * 3), 0); d = ImageDraw.Draw(im); O, C = 14, 12
    d.ellipse([92 * 6, 14 * 3, 146 * 6, (14 + 108) * 3], fill=O)                                # la luna
    for x, y, a in ((104, 42, 5), (122, 60, 7), (112, 84, 4), (130, 34, 3)): d.ellipse([x * 6, y * 3, (x + a) * 6, (y + 2 * a) * 3], fill=0)
    for y, x0, x1 in ((40, 84, 118), (44, 78, 112), (70, 118, 160), (74, 124, 152)): d.rectangle([x0 * 6, y * 3, x1 * 6, (y + 2) * 3 - 1], fill=0)
    monte(d, [(18, 120), (40, 98), (58, 110), (80, 92), (104, 114), (130, 100), (168, 118), (168, 154), (18, 154)], 0)
    r = baja(im); r2 = r.copy()
    im = Image.new("L", (W * 6, H * 3), 0); d = ImageDraw.Draw(im)
    monte(d, [(18, 122), (40, 100), (58, 112), (80, 94), (104, 116), (130, 102), (168, 120), (168, 154), (18, 154)], C); pagoda(d, 56, 154, 1.25, C, C, 0); pagoda(d, 142, 154, .8, C, C, 0)
    m = baja(im); r = np.where(m, m, r)
    for y in range(0, 154):                                                                 # todo a rayas: se queda detras de la accion
        for x in range(18, W):
            if r[y, x] == C and (y % 3): r[y, x] = 0
            if r[y, x] == O and (y % 2): r[y, x] = 0
    r[:, :18] = 0
    for n, c in enumerate(range(5)): pon_kanji(r, c, 1, 1 + n * 31, 15, 27, 4, 4, 7)
    r[:, 17] = 1; r[:, 16] = 10
    return r
def png(n, d, el, z=3): Image.fromarray(P27[el][d].astype("uint8")).resize((d.shape[1] * z * 2, d.shape[0] * z), 0).save(n)
if __name__ == "__main__":
    from graficos import paletas
    c = sys.argv[1]; png(c + "/carga.png", *carga()); png(c + "/victoria.png", *victoria()); png(c + "/menu.png", *menu()); p = paletas()[0][:]; p[12] = 1; p[14] = 4; png(c + "/arena.png", arena(), p)
