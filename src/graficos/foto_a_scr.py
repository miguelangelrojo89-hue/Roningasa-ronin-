"""Convierte una foto/ilustracion a pantalla del Sinclair QL con varias tecnicas.

Uso:
    python3 foto_a_scr.py imagen.jpg salida_scr [modo] [tramado] [--recorte x0,y0,x1,y1]
      modo:    8  -> 256x256, 8 colores (por defecto)
               4  -> 512x256, 4 colores (negro, rojo, verde, blanco)
      tramado: fs    -> Floyd-Steinberg (mas detalle, por defecto)
               bayer -> matriz ordenada 4x4 (aspecto retro regular)
Guarda salida_scr (32768 bytes) y salida_scr_vista.png.
"""
import sys
import numpy as np
from PIL import Image, ImageEnhance

PAL8 = np.array([(0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255),
                 (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255)], float)
IDX4 = [0, 2, 4, 7]                 # colores disponibles en MODE 4
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16


def preparar(img, ancho, recorte=None, brillo=1.35, contraste=1.25, saturacion=1.6, gamma=0.75):
    """Recorta a 4:3 (la forma de la pantalla del QL), aclara y satura (los 8 colores son puros)."""
    img = img.convert("RGB")
    if recorte:
        img = img.crop(recorte)
    img = img.resize((ancho, 256), Image.LANCZOS)
    img = ImageEnhance.Brightness(img).enhance(brillo)
    img = ImageEnhance.Contrast(img).enhance(contraste)
    img = ImageEnhance.Color(img).enhance(saturacion)
    a = np.asarray(img, float) / 255.0
    return np.clip(a ** gamma, 0, 1) * 255


def tramar(a, colores, metodo):
    pal = PAL8[colores]
    h, w, _ = a.shape
    out = np.zeros((h, w), int)
    if metodo == "bayer":
        if len(colores) == 8:   # cada canal por separado contra el umbral
            t = (BAYER[np.arange(h)[:, None] % 4, np.arange(w)[None, :] % 4] * 255)[..., None]
            b = a > t
            return (b[..., 1] * 4 + b[..., 0] * 2 + b[..., 2] * 1)
        a = a.copy()
        a += (BAYER[np.arange(h)[:, None] % 4, np.arange(w)[None, :] % 4][..., None] - 0.5) * 160
    a = a.copy()
    for y in range(h):
        rango = range(w) if y % 2 == 0 else range(w - 1, -1, -1)   # serpentina: menos "gusanos"
        d = 1 if y % 2 == 0 else -1
        for x in rango:
            v = a[y, x]
            k = int(np.argmin(((pal - v) ** 2).sum(1)))
            out[y, x] = colores[k]
            if metodo != "fs":
                continue
            e = (v - pal[k]) * 0.85            # algo de amortiguacion: menos ruido en las zonas oscuras
            if 0 <= x + d < w:
                a[y, x + d] += e * 7 / 16
            if y + 1 < h:
                if 0 <= x - d < w:
                    a[y + 1, x - d] += e * 3 / 16
                a[y + 1, x] += e * 5 / 16
                if 0 <= x + d < w:
                    a[y + 1, x + d] += e * 1 / 16
    return out


def scr_modo8(idx):
    out = bytearray(32768)
    for y in range(256):
        for x4 in range(64):
            hi = lo = 0
            for i in range(4):
                c = int(idx[y, x4 * 4 + i]); b = 7 - 2 * i
                if c & 4: hi |= 1 << b
                if c & 2: lo |= 1 << b
                if c & 1: lo |= 1 << (b - 1)
            out[y * 128 + x4 * 2] = hi; out[y * 128 + x4 * 2 + 1] = lo
    return bytes(out)


def scr_modo4(idx):
    out = bytearray(32768)
    for y in range(256):
        for x8 in range(64):
            hi = lo = 0
            for i in range(8):
                c = int(idx[y, x8 * 8 + i])
                if c & 4: hi |= 1 << (7 - i)     # verde
                if c & 2: lo |= 1 << (7 - i)     # rojo
            out[y * 128 + x8 * 2] = hi; out[y * 128 + x8 * 2 + 1] = lo
    return bytes(out)


def vista(idx, modo):
    rgb = PAL8[idx].astype(np.uint8)
    im = Image.fromarray(rgb)
    return im.resize((1024, 512), Image.NEAREST)


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    rec = None
    if "--recorte" in sys.argv:
        rec = tuple(int(v) for v in sys.argv[sys.argv.index("--recorte") + 1].split(","))
        args = [x for x in args if x != sys.argv[sys.argv.index("--recorte") + 1]]
    origen, destino = args[0], args[1]
    modo = int(args[2]) if len(args) > 2 else 8
    metodo = args[3] if len(args) > 3 else "fs"
    a = preparar(Image.open(origen), 256 if modo == 8 else 512, rec)
    idx = tramar(a, list(range(8)) if modo == 8 else IDX4, metodo)
    datos = scr_modo8(idx) if modo == 8 else scr_modo4(idx)
    open(destino, "wb").write(datos)
    vista(idx, modo).save(destino + "_vista.png")
    print(destino, len(datos), "bytes")
