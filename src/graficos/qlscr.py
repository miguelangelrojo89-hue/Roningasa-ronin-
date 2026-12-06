"""Utilidades para el formato de pantalla del Sinclair QL (MODE 8, 256x256, 8 colores).

La pantalla ocupa 32768 bytes (128 bytes por linea, 256 lineas) y se carga en
la direccion 131072 ($20000) con LBYTES.

En MODE 8 cada palabra de 16 bits guarda 4 pixeles:
  byte alto: G F G F G F G F   (verde / flash)
  byte bajo: R B R B R B R B   (rojo / azul)
Color = G*4 + R*2 + B  -> 0 negro, 1 azul, 2 rojo, 3 magenta,
                          4 verde, 5 cian, 6 amarillo, 7 blanco
"""
from PIL import Image

PALETA = [(0, 0, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255),
          (0, 255, 0), (0, 255, 255), (255, 255, 0), (255, 255, 255)]


def a_scr(idx):
    """idx: lista de 256 filas de 256 indices de color (0-7). Devuelve 32768 bytes."""
    out = bytearray(32768)
    for y in range(256):
        for x4 in range(64):
            alto = bajo = 0
            for i in range(4):
                c = idx[y][x4 * 4 + i]
                bit = 7 - 2 * i
                if c & 4:
                    alto |= 1 << bit          # verde
                if c & 2:
                    bajo |= 1 << bit          # rojo
                if c & 1:
                    bajo |= 1 << (bit - 1)    # azul
            off = y * 128 + x4 * 2
            out[off] = alto
            out[off + 1] = bajo
    return bytes(out)


def de_scr(data):
    """Decodifica un SCR de MODE 8 a imagen PIL (para comprobar)."""
    img = Image.new("RGB", (256, 256))
    px = img.load()
    for y in range(256):
        for x4 in range(64):
            alto = data[y * 128 + x4 * 2]
            bajo = data[y * 128 + x4 * 2 + 1]
            for i in range(4):
                bit = 7 - 2 * i
                c = (((alto >> bit) & 1) << 2) | (((bajo >> bit) & 1) << 1) | ((bajo >> (bit - 1)) & 1)
                px[x4 * 4 + i, y] = PALETA[c]
    return img


def vista_previa(data, escala=2):
    """Vista como en un monitor: en MODE 8 los pixeles son el doble de anchos."""
    img = de_scr(data)
    return img.resize((512 * escala, 256 * escala), Image.NEAREST)
