"""Convierte cualquier imagen (PNG, JPG...) a pantalla SCR del Sinclair QL en MODE 8.

Uso:
    python3 png_a_scr.py mi_imagen.png titulo_scr
    python3 png_a_scr.py mi_imagen.png titulo_scr --sin-tramado

La imagen se ajusta a 256x256 (en el QL se ve el doble de ancha, 4:3 aprox.),
se reduce a los 8 colores del QL y se guarda el SCR y una vista previa PNG.
Consejo: dibuja la imagen original a 512x256 para que no salga deformada.
"""
import sys
from PIL import Image
from qlscr import PALETA, a_scr, vista_previa

BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def cuantizar(img, tramado=True):
    img = img.convert("RGB").resize((256, 256), Image.LANCZOS)
    px = img.load()
    idx = []
    for y in range(256):
        fila = []
        for x in range(256):
            r, g, b = px[x, y]
            if tramado:
                umbral = (BAYER4[y % 4][x % 4] + 0.5) / 16 * 255
            else:
                umbral = 128
            c = (4 if g > umbral else 0) | (2 if r > umbral else 0) | (1 if b > umbral else 0)
            fila.append(c)
        idx.append(fila)
    return idx


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    origen, destino = sys.argv[1], sys.argv[2]
    datos = a_scr(cuantizar(Image.open(origen), "--sin-tramado" not in sys.argv))
    with open(destino, "wb") as f:
        f.write(datos)
    vista_previa(datos).save(destino + "_vista.png")
    print(f"{destino}: {len(datos)} bytes  (vista previa en {destino}_vista.png)")
