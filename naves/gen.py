"""Genera prototipo/datos.js: sprites, letras, titulo y planetas de ALAS DE RONIN.

Las letras 3x5 y el dibujo del ladrillo salen del Ronin (src/juego). Los mismos
datos serviran para crear el data.h de la version de 68000.
Caracteres: K negro, B azul, R rojo, M magenta, G verde, C cian, Y amarillo, W blanco, . transparente
"""
import json, math, os, random, re
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
COL = "KBRMGCYW"
S = {}
esp = lambda f: f + f[::-1]                         # mitad izquierda -> sprite simetrico
def sim(n, *f):
    assert all(len(r) == 8 for r in f), n
    S[n] = [esp(r) for r in f]

# ---------- nave del jugador: alas plegadas (sube), normales y abiertas (baja) ----------
morro = [".......W", ".......W", "......WC", "......WC", "......CB", ".....WCB", ".....WCC"]
sim("nave1", *morro, "R...WWCC", "R..WWRWC", "R.WWRRWC", "WWWRRCWW", "WWRRCCWM", "WCCCCMWM", ".CC..MMR", ".....RRR", "......R.")
sim("nave0", *morro, ".....WCC", "....WWWC", "...WWRWC", "..RWRRWW", "..WWRCWM", "..WRRCWM", "..WRCMMR", "..WC.RRR", "..C...R.")
sim("nave2", *morro[:4], "R.....CB", "R....WCB", "WW...WCC", "WWWW.WCC", ".RRWWWWC", "..RRRWWC", "...CRRWW", "....CCWM", ".....CWM", ".....MMR", ".....RRR", "......R.")
sim("fuego0", "......Y.", "......R.")
sim("fuego1", ".....YWY", "......YY", "......R.", "......R.")
sim("fuego2", ".....YWY", ".....YWY", "......YY", "......YR", "......R.", "......R.", ".......R")

# ---------- enemigos 16x12, dos fotogramas ----------
sim("e0a", "........", ".....GGG", "....GWWG", "...GGWGG", "..GGGGGG", ".MMMMMMM", "MYMMYMMY", ".MMMMMMM", "..GGGGGG", "....RR..", "........", "........")
sim("e0b", "........", ".....GGG", "....GWWG", "...GGWGG", "..GGGGGG", ".MMMMMMM", "MMYMMYMM", ".MMMMMMM", "..GGGGGG", "...RR..R", "........", "........")
sim("e1a", "R.......", "RR....Y.", ".RR..YYY", ".MRR.YKY", "..MRRYYY", "...MRRYK", "..MMRRYY", ".MM..RYK", "MM....YY", "M.....YK", ".......Y", ".......W")
sim("e1b", "........", "......Y.", ".....YYY", "RRR..YKY", "MRRRRYYY", ".MMRRRYK", "...MMRYY", "....MRYK", "......YY", "......YK", ".......Y", ".......W")
kab = ["Y.......", "YY....RR", ".YY..RRR", "..YYRRRR", "...YYRRY", "..RRRYYY", ".RRRRRRR", "RRYYYYYY", "RR.KWWKK"]
sim("e2a", *kab, "R..WKWWW", "...BWWKK", "....BBBB")
sim("e2b", *kab, "R..WRWWW", "...BWKKK", "....BBBB")
a = [".......C", "......CC", "......CW", ".....CWW", "..CCCWWB", "CCWWWWBK"]
b = ["........", ".CC.....", ".CWC....", "..CWWC..", "...CWWWB", "....WWBK"]
sim("e3a", *a, *a[::-1]); sim("e3b", *b, *b[::-1])
can = ["..WW....", "..WW..BB", ".BWWBBBB", "BBBBBBCC", "BRRBBCWW", "BRRBBCWC", "BBBBBBCC", ".BBBBBBB", "..BB.BBB", "..CC..BB"]
sim("e4a", *can, "..YY...R", "........"); sim("e4b", *can, "..RR...Y", "..YY....")
kam = [".MMMRRYR", ".RMMRRYR", "..RMRRRR", "..RRRRRW", "...RRRWW", "....RRWW", ".....RRW", "......RR", ".......Y"]
sim("e5a", "M.......", "MM....RR", "MMM..RRR", *kam); sim("e5b", "........", ".M....YY", "MMM..RRR", *kam)

# ---------- naves grandes: poligonos sobre media silueta y espejo ----------
def grande(n, w, h, ops):
    m = w // 2; im = Image.new("L", (m, h), 255); d = ImageDraw.Draw(im); d.fontmode = "1"
    for tipo, c, *p in ops:
        k = COL.index(c)
        if tipo == "p": d.polygon(p, fill=k)
        elif tipo == "r": d.rectangle(p, fill=k)
        elif tipo == "e": d.ellipse(p, fill=k)
        elif tipo == "l": d.line(p, fill=k)
    px = im.load()
    S[n] = [esp("".join("." if px[x, y] == 255 else COL[px[x, y]] for x in range(m))) for y in range(h)]
P, R, E, L = "p", "r", "e", "l"
# 1 KAMAKIRI (mantis)
grande("j0", 40, 28, [(P,"G",0,4,3,0,8,10,17,14,17,18,6,17,0,10),(P,"W",0,6,0,26,4,16,3,10),(P,"C",1,8,1,20,3,14),(E,"G",11,2,28,16),(E,"R",12,5,17,11),(R,"Y",13,6,15,8),(P,"G",13,14,19,14,19,27,16,22),(L,"Y",15,18,19,18),(L,"Y",16,21,19,21),(R,"W",18,1,19,4),(P,"K",18,12,19,12,19,15,18,15)])
# 2 KABUTO (yelmo)
grande("j1", 40, 28, [(P,"Y",2,0,6,3,12,11,16,12,14,14,7,10),(P,"R",9,9,14,4,19,3,19,16,5,16),(P,"M",0,13,7,14,7,24,2,21),(R,"Y",5,15,19,17),(R,"Y",18,1,19,9),(R,"W",8,18,19,23),(R,"K",10,19,16,21),(R,"R",12,20,15,20),(P,"B",9,24,19,24,19,27,13,27),(R,"K",12,23,19,23),(L,"Y",1,17,6,19)])
# 3 KUMO (arana)
grande("j2", 40, 28, [(L,"M",0,12,5,3,12,11),(L,"M",1,12,6,3,13,11),(L,"M",0,20,4,11,12,14),(L,"M",1,20,5,11,12,15),(L,"M",3,27,4,18,12,17),(L,"M",4,27,5,18,13,18),(E,"B",10,1,29,16),(E,"M",13,3,26,13),(P,"Y",16,5,19,8,19,9,16,12),(R,"Y",16,5,19,5),(E,"C",12,14,27,26),(R,"R",14,18,15,20),(R,"R",17,21,18,22),(R,"W",16,25,16,27)])
# 4 HANNYA (mascara)
grande("j3", 40, 28, [(P,"Y",5,0,8,8,14,9,11,13,5,9,3,4),(E,"W",6,5,33,27),(R,"R",7,14,12,15),(P,"K",8,11,16,14,15,17,9,16),(R,"Y",11,14,14,15),(R,"R",18,14,19,19),(P,"R",10,20,19,20,19,25,14,25),(R,"W",11,20,12,22),(R,"W",15,20,16,21),(R,"W",18,23,19,24),(P,"C",6,14,8,18,9,23,6,19),(L,"R",9,10,16,12)])
# 5 RYU (dragon)
grande("j4", 40, 28, [(P,"R",0,2,14,8,13,14,9,18,8,12,4,13,5,8,1,8),(L,"Y",0,2,13,8),(P,"Y",9,0,14,4,16,9,12,8),(P,"G",12,6,19,4,19,27,16,27,11,18),(P,"C",15,18,19,16,19,27,17,26),(P,"K",13,11,17,12,16,15,14,14),(R,"Y",14,12,15,13),(R,"R",17,22,17,23),(L,"W",12,18,14,25),(L,"Y",16,8,19,8),(L,"Y",17,10,19,10)])
# 6 TENGU
grande("j5", 40, 28, [(P,"K",0,0,14,8,14,20,0,20),(P,"B",0,1,13,8,13,11,1,5),(P,"M",0,7,13,12,13,15,2,11),(P,"B",1,13,13,16,13,20,4,17),(E,"R",10,4,29,24),(P,"W",10,8,17,11,16,13,11,11),(R,"K",13,13,16,15),(R,"Y",14,14,15,14),(R,"Y",17,0,19,6),(R,"M",18,12,19,26),(R,"W",12,20,17,21),(P,"W",13,22,17,22,15,26)])
# nave nodriza 112x48 (media: 56)
# casco roto (sin la parte de arriba) y SHOGUN, la nave de mando que va acoplada encima y escapa al final
nod = [(P,"B",0,16,14,8,30,5,56,5,56,40,30,34,10,30,0,22),(P,"C",4,16,16,10,34,8,56,8,56,10,36,13,18,14),
 (L,"W",4,16,16,10),(L,"W",16,10,34,8),(R,"K",0,20,56,21),(P,"M",6,23,56,23,56,30,30,29,12,27),
 (R,"R",22,15,32,18),(L,"Y",22,14,32,14),(P,"C",34,30,44,31,46,40,40,38),(R,"K",45,24,56,45),(P,"Y",44,23,47,23,47,42,56,46,56,47,46,44,44,38),
 (P,"R",33,4,38,8,36,12,41,14,40,19,47,19,49,23,56,23,56,4),(P,"Y",35,4,40,8,38,11,43,13,43,17,49,17,51,22,56,22,56,4),(P,"K",37,3,42,8,41,10,45,12,45,15,51,15,53,20,56,20,56,3),
 (L,"C",44,3,48,11),(L,"M",49,3,51,13),(L,"B",54,3,54,17)]
nod += [("r","Y" if i % 2 else "W",x,16,x+1,17) for i, x in enumerate(range(6, 21, 4))] + [("r","K",x,24,x+2,26) for x in range(26, 43, 5)]
grande("casco", 112, 48, nod)
grande("shogun", 48, 24, [(P,"R",1,10,8,8,16,9,16,17,9,16,3,20),(P,"Y",1,10,3,10,5,19,3,22,1,20),(L,"W",5,10,14,10),(R,"K",8,12,13,13),(R,"C",9,12,10,13),
 (P,"Y",4,1,7,1,11,5,17,6,17,9,11,9,6,6),(L,"W",5,2,10,6),
 (P,"R",14,7,18,3,23,2,23,20,18,20,14,15),(L,"Y",14,8,23,8),(R,"M",15,16,23,17),(P,"K",15,10,23,11,23,14,16,13),(P,"C",17,11,22,12,22,13,18,13),(R,"W",19,12,20,12),
 (R,"Y",22,0,23,6),(R,"W",23,1,23,4),(P,"W",19,18,23,18,23,22,21,22),(R,"Y",22,20,23,22)])
def perfila(f):                                      # borde negro de un punto: despega un dibujo del que tiene detras
    v = lambda x, y: 0 <= y < len(f) and 0 <= x < len(f[0]) and f[y][x] != "."
    return ["".join("K" if c == "." and any(v(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else c for x, c in enumerate(r)) for y, r in enumerate(f)]
S["shogun"] = perfila(S["shogun"])
S["nodriza"] = [r[:32] + "".join(c if s == "." else s for c, s in zip(r[32:80], (S["shogun"] + ["." * 48] * 24)[y])) + r[80:] for y, r in enumerate(S["casco"])]
grande("torreta", 16, 16, [(P,"W",1,1,7,0,7,10,3,10,1,7),(R,"C",3,3,7,8),(R,"R",5,4,7,6),(R,"W",3,10,4,15),(R,"Y",3,14,4,15)])
grande("nucleo0", 16, 16, [(R,"C",0,1,7,14),(L,"W",0,1,7,1),(L,"K",0,5,7,5),(L,"K",0,10,7,10),(R,"K",7,1,7,14)])
grande("nucleo1", 16, 16, [(E,"R",0,0,15,15),(E,"Y",2,2,13,13),(E,"W",5,5,10,10)])
grande("nucleo2", 16, 16, [(E,"M",0,0,15,15),(E,"R",2,2,13,13),(E,"Y",5,5,10,10)])

# ---------- planetas (el pixel del QL es 4/3 mas ancho que alto) ----------
random.seed(7)
BAY = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def planeta(n, rad, fc, anillo=None):
    rx = rad * 3 / 4; mx = int(rx * (1.75 if anillo else 1)) + 1; f = []
    for y in range(-rad, rad + 1):
        r = ""
        for x in range(-mx, mx):
            u, v = (x + .5) / rx, y / rad; q = u * u + v * v; c = "."
            if q <= 1:
                luz = (-u * .55 - v * .55 + math.sqrt(max(0, 1 - q)) * .6)
                c = fc(u, v) if luz * 16 > BAY[y & 3][x & 3] * .85 else "K"
            if anillo:
                w = (u / 1.7) ** 2 + ((v - u * .18) / .32) ** 2
                if .55 < w <= 1 and (v - u * .18 > 0 or q > 1): c = anillo[int(w > .78)] if (x + y) & 1 or w > .78 else "K"
            r += c
        f.append(r)
    S[n] = f
def manchas(base, otro, lista): return lambda u, v: next((otro for a, b, r in lista if (u - a) ** 2 + (v - b) ** 2 < r * r), base)
planeta("p0", 26, manchas("R", "M", [(-.4, -.3, .25), (.3, .2, .3), (-.1, .6, .18)]))
planeta("p1", 28, manchas("B", "G", [(-.35, -.35, .33), (-.2, 0, .22), (.35, .3, .36), (.4, -.5, .2)]))
planeta("p2", 20, lambda u, v: "Y" if int((v + 1) * 5) % 2 else "R", "MC")
planeta("p3", 22, manchas("C", "B", [(-.4, -.2, .22), (.1, -.55, .16), (.2, .25, .28), (-.3, .5, .15)]))
planeta("p4", 24, lambda u, v: "M" if int((v + 1 + .1 * math.sin(u * 5)) * 4) % 2 else "B")
def nube(n, w, h, c):
    pts = [(random.uniform(.15, .85), random.uniform(.35, .65), random.uniform(.14, .24)) for _ in range(9)]
    S[n] = ["".join(c if min(((x / w - a) ** 2 + ((y / h - b) * .5) ** 2) / r ** 2 for a, b, r in pts) * 16 < 15 - BAY[y & 3][x & 3] else "." for x in range(w)) for y in range(h)]
nube("nube", 56, 26, "B"); nube("nubeM", 56, 26, "M")

# ---------- ladrillo del Ronin (gen.py, S['brick']): 8x12 ----------
S["ladrillo"] = ["".join("K" if (y % 6 == 5 or x == (3 if y < 6 else 7)) else "R" for x in range(8)) for y in range(12)]

# ---------- letras 3x5 del Ronin + las que le faltaban ----------
h = open(os.path.join(AQUI, "../src/juego/data.h")).read()
fuente = dict(zip(re.search(r'FONT_CH\[\]="(.*?)"', h)[1], map(int, re.search(r"FONT_BITS\[\]=\{(.*?)\}", h)[1].split(","))))
for c, b in {"Q": "010101101111011", "W": "101101111111101", "K": "101101110101101", ".": "000000000000010", ",": "000000000010100", ":": "000010000010000",
             "-": "000000111000000", "/": "001001010100100", "!": "010010010000010", "+": "000010111010000", "%": "101001010100101", "'": "010010000000000"}.items(): fuente[c] = int(b, 2)

# ---------- titulo de la portada: mismas letras vistosas que crear_portada_ronin.py ----------
im = Image.new("L", (512, 124), 255); d = ImageDraw.Draw(im); d.fontmode = "1"; px = im.load()
def texto(t, tam, ancho, y):
    while True:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", tam); c = d.textbbox((0, 0), t, font=f)
        if c[2] - c[0] <= ancho: break
        tam -= 2
    tx, ty = (512 - c[2] + c[0]) // 2 - c[0], y - c[1]
    for dx in range(-3, 4):
        for dy in range(-2, 3): d.text((tx + dx, ty + dy), t, font=f, fill=2)
    d.text((tx + 6, ty + 4), t, font=f, fill=2); d.text((tx, ty), t, font=f, fill=6)
    m = Image.new("1", im.size, 0); ImageDraw.Draw(m).text((tx, ty), t, font=f, fill=1); mp = m.load()
    for yy in range(y, y + (c[3] - c[1]) // 3):
        for xx in range(512):
            if mp[xx, yy]: px[xx, yy] = 7
texto("ALAS DE", 38, 300, 8); texto("RONIN", 84, 440, 48)
peq = im.resize((256, 124), Image.NEAREST); q = peq.load()
S["titulo"] = ["".join("." if q[x, y] == 255 else COL[q[x, y]] for x in range(256)) for y in range(124)]

def rle(f):                                          # "3W2." en vez de "WWW.."; corto y legible
    return re.sub(r"(.)\1{2,}", lambda m: str(len(m[0])) + m[1], f)
with open(os.path.join(AQUI, "prototipo/datos.js"), "w") as o:
    o.write("// Generado por gen.py: no editar a mano. Filas de sprite con repeticiones abreviadas (5R = RRRRR).\nconst SPRITES = {\n")
    for k, v in S.items():
        assert len({len(r) for r in v}) == 1, k
        o.write("  %s: %s,\n" % (k, json.dumps([rle(r) for r in v])))
    o.write("};\nconst FUENTE = %s;\n" % json.dumps(fuente))
if __name__ == "__main__" and os.environ.get("HOJA"):          # hoja de sprites para revisar
    PAL = [(0,0,0),(0,0,255),(255,0,0),(255,0,255),(0,255,0),(0,255,255),(255,255,0),(255,255,255)]
    hoja = Image.new("RGB", (256, 330), (60, 60, 60)); x = y = mh = 0
    for k, v in S.items():
        w = len(v[0])
        if x + w > 256: x = 0; y += mh + 2; mh = 0
        for j, r in enumerate(v):
            for i, c in enumerate(r):
                if c != "." and y + j < 330: hoja.putpixel((x + i, y + j), PAL[COL.index(c)])
        x += w + 2; mh = max(mh, len(v))
    hoja.resize((1024, 990), Image.NEAREST).save(os.environ["HOJA"])
