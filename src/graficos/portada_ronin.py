"""Portada de presentacion de El Roningasa Ronin para el Sinclair QL (MODE 8).

Uso: python3 portada_ronin.py imagen.jpg
Genera dos versiones a elegir:
  presentaA_scr  fiel a la imagen: tramado Floyd-Steinberg con contraste local
  presentaB_scr  encuadre mas cerrado sobre el ronin con el titulo del juego
Cada una con su vista previa en 4:3 (como en el monitor).
"""
import sys
import itertools
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
from foto_a_scr import PAL8, scr_modo8


def guardar(nombre, idx):
    open(nombre, "wb").write(scr_modo8(idx))
    Image.fromarray(PAL8[idx].astype(np.uint8)).resize((768, 576), Image.NEAREST).save(nombre + "_vista.png")
    print(nombre, "listo")


def contraste_local(img, mezcla):
    """Mezcla la imagen con su version ecualizada: saca detalle de las zonas oscuras."""
    eq = ImageOps.equalize(img)
    return Image.blend(img, eq, mezcla)


def fs(a, damp):
    h, w, _ = a.shape
    out = np.zeros((h, w), int); a = a.copy()
    for y in range(h):
        d = 1 if y % 2 == 0 else -1
        for x in (range(w) if d == 1 else range(w - 1, -1, -1)):
            v = a[y, x]; k = int(np.argmin(((PAL8 - v) ** 2).sum(1))); out[y, x] = k
            e = (v - PAL8[k]) * damp
            if 0 <= x + d < w: a[y, x + d] += e * 7 / 16
            if y + 1 < h:
                if 0 <= x - d < w: a[y + 1, x - d] += e * 3 / 16
                a[y + 1, x] += e * 5 / 16
                if 0 <= x + d < w: a[y + 1, x + d] += e / 16
    return out


def version_a(src):
    img = src.crop((300, 0, 1324, 768)).filter(ImageFilter.MedianFilter(3))
    img = contraste_local(img, 0.45)
    img = img.resize((256, 256), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2))
    img = ImageEnhance.Color(img).enhance(1.6)
    return fs(np.asarray(img, float), 0.7)


def version_b(src):
    """Encuadre mas cerrado sobre el ronin y el titulo del juego encima."""
    from PIL import ImageDraw, ImageFont
    img = src.crop((380, 0, 1300, 690)).filter(ImageFilter.MedianFilter(3))
    img = contraste_local(img, 0.45)
    img = img.resize((256, 256), Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2))
    img = ImageEnhance.Color(img).enhance(1.6)
    a = np.asarray(img, float).copy()
    a[:56] *= np.linspace(0.35, 1, 56)[:, None, None]      # oscurece el cielo bajo el titulo
    idx = fs(a, 0.7)
    # titulo dibujado a 512x256 (proporcion real) y reducido a 256x256
    tam = 46
    while True:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", tam)
        if f.getbbox("RONINGASA RONIN")[2] <= 470:
            break
        tam -= 1
    def capa(dx=0, dy=0):
        m = Image.new("1", (512, 256), 0)
        ImageDraw.Draw(m).text((256 + dx, 6 + dy), "RONINGASA RONIN", font=f, fill=1, anchor="ma")
        return m
    base = capa()
    caja = base.getbbox()
    def grosor(m, r):
        return m.filter(ImageFilter.MaxFilter(r))
    capas = [(grosor(base, 9), 0), (grosor(base, 5), 2)]          # contorno negro y rojo
    sombra = capa(5, 4)
    def a256(m):
        return np.asarray(m.convert("L").resize((256, 256), Image.NEAREST)) > 0
    for m, c in capas:
        idx[a256(m)] = c
    idx[a256(sombra) & ~a256(base)] = 2
    letras = a256(base)
    idx[letras] = 6
    alto = caja[3] - caja[1]
    brillo = np.zeros((256, 256), bool); brillo[caja[1]:caja[1] + alto // 3] = True
    idx[letras & brillo] = 7
    return idx


if __name__ == "__main__":
    src = Image.open(sys.argv[1]).convert("RGB")
    guardar("presentaA_scr", version_a(src))
    guardar("presentaB_scr", version_b(src))
