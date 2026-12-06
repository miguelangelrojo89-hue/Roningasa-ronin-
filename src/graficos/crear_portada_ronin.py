"""Genera ronin_scr: portada del menu de El Roningasa Ronin (MODE 8, 256x256).

Uso: python3 crear_portada_ronin.py
Se dibuja a 512x256 (proporcion del monitor) y se reduce a 256x256.
El hueco central de abajo coincide con la ventana del menu de ronin_bas:
WINDOW #1,216,88,148,160
"""
import random
from PIL import Image, ImageDraw, ImageFont
from qlscr import PALETA, a_scr, vista_previa

NEGRO, AZUL, ROJO, MAGENTA, VERDE, CIAN, AMARILLO, BLANCO = range(8)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
random.seed(3)

W, H = 512, 256
img = Image.new("P", (W, H), NEGRO)
pal = []
for c in PALETA:
    pal += c
img.putpalette(pal + [0] * (768 - len(pal)))
d = ImageDraw.Draw(img)
d.fontmode = "1"
px = img.load()


def texto_grande(texto, tam_max, ancho_max, y, color=AMARILLO, borde=ROJO):
    """Letras amarillas con contorno y sombra roja y brillo blanco arriba (como en el juego)."""
    tam = tam_max
    while True:
        f = ImageFont.truetype(SERIF, tam)
        c = d.textbbox((0, 0), texto, font=f)
        if c[2] - c[0] <= ancho_max or tam < 16:
            break
        tam -= 2

    tx, ty = (W - (c[2] - c[0])) // 2 - c[0], y - c[1]
    for dx in range(-3, 4):
        for dy in range(-2, 3):
            d.text((tx + dx, ty + dy), texto, font=f, fill=borde)
    d.text((tx + 6, ty + 4), texto, font=f, fill=borde)
    d.text((tx, ty), texto, font=f, fill=color)
    m = Image.new("1", (W, H), 0)
    ImageDraw.Draw(m).text((tx, ty), texto, font=f, fill=1)
    mp = m.load()
    alto = c[3] - c[1]
    for yy in range(y, y + alto // 3):
        for xx in range(W):
            if mp[xx, yy]:
                px[xx, yy] = BLANCO


# --- estrellas ---
for _ in range(60):
    x, y = random.randrange(8, W - 8, 2), random.randrange(4, 140)
    px[x, y] = px[x + 1, y] = random.choice([BLANCO, BLANCO, CIAN])

# --- luna roja grande con halo magenta punteado ---
lx, ly, r = 392, 112, 34
for yy in range(ly - r - 8, ly + r + 9):
    for xx in range(lx - r - 8, lx + r + 9):
        dd = (xx - lx) ** 2 + (yy - ly) ** 2
        if r * r < dd <= (r + 7) ** 2 and (xx // 2 + yy) % 2 == 0:
            px[xx, yy] = MAGENTA
d.ellipse([lx - r, ly - r, lx + r, ly + r], fill=ROJO)
d.ellipse([lx - 18, ly - 14, lx - 4, ly - 4], fill=MAGENTA)
d.ellipse([lx + 6, ly + 4, lx + 22, ly + 14], fill=MAGENTA)

# --- montanas lejanas (azul tramado) y cercanas (negro con borde magenta) ---
lejos = [(0, 175), (0, 140), (50, 126), (100, 142), (160, 112), (220, 138), (290, 120),
         (340, 140), (400, 118), (450, 136), (512, 122), (512, 175)]
d.polygon(lejos, fill=AZUL)
cerca = [(0, 180), (0, 160), (70, 150), (140, 164), (200, 146), (260, 160), (330, 150),
         (380, 166), (450, 148), (512, 158), (512, 180)]
d.polygon(cerca, fill=NEGRO)
d.line(cerca[1:-1], fill=MAGENTA, width=2)

# --- lago con reflejos ---
for y in range(184, 252, 4):
    for x in range(8, W - 8, 2):
        if random.random() < 0.18:
            px[x, y] = px[x + 1, y] = AZUL
    ancho = max(4, 30 - (y - 184) // 3)
    for x in range(lx - ancho, lx + ancho, 2):
        if random.random() < 0.7:
            px[x, y] = px[x + 1, y] = ROJO
    for x in range(86, 100, 2):
        if (y // 4) % 2 == 0 and y < 230:
            px[x, y] = px[x + 1, y] = AMARILLO

# --- pagoda en silueta a la izquierda ---
px0, base = 92, 168
def tejado(y, ancho, alto):
    d.polygon([(px0 - ancho, y), (px0 + ancho, y), (px0 + ancho - 12, y - alto),
               (px0 - ancho + 12, y - alto)], fill=ROJO)
    d.line([(px0 - ancho - 6, y - 4), (px0 - ancho, y)], fill=ROJO, width=2)
    d.line([(px0 + ancho + 6, y - 4), (px0 + ancho, y)], fill=ROJO, width=2)
d.rectangle([px0 - 22, base - 20, px0 + 22, base + 30], fill=NEGRO)
for i, (y, an) in enumerate([(base - 18, 50), (base - 40, 42), (base - 60, 34), (base - 78, 26)]):
    d.rectangle([px0 - an + 16, y, px0 + an - 16, y + 18], fill=NEGRO)
    tejado(y, an, 6)
    d.rectangle([px0 - 4, y + 6, px0 + 4, y + 12], fill=AMARILLO)   # ventanita encendida
d.line([(px0, base - 104), (px0, base - 86)], fill=ROJO, width=4)

# --- caracteres japoneses decorativos: 浪人 (ronin) a la derecha ---
fj = ImageFont.truetype(CJK, 34)
for i, ch in enumerate("浪人"):
    x, y = 462, 166 + i * 42
    d.text((x + 3, y + 3), ch, font=fj, fill=MAGENTA)
    d.text((x, y), ch, font=fj, fill=ROJO)

# --- hueco del menu ---
d.rectangle([140, 154, 372, 250], fill=NEGRO)

# --- titulo en dos lineas ---
texto_grande("RONINGASA", 64, 460, 8)
texto_grande("RONIN", 40, 300, 72)

# --- marco blanco como en el juego ---
d.rectangle([0, 0, W - 1, 1], fill=BLANCO)
d.rectangle([0, H - 2, W - 1, H - 1], fill=BLANCO)
d.rectangle([0, 0, 3, H - 1], fill=BLANCO)
d.rectangle([W - 4, 0, W - 1, H - 1], fill=BLANCO)

peq = img.resize((256, 256), Image.NEAREST)
pp = peq.load()
datos = a_scr([[pp[x, y] for x in range(256)] for y in range(256)])
with open("ronin_scr", "wb") as f:
    f.write(datos)
vista_previa(datos).save("ronin_scr_vista.png")
print("ronin_scr:", len(datos), "bytes")
