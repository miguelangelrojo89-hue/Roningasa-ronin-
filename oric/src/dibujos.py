"""Dibujos de El Roningasa Ronin para el Oric. # = tinta, o = negro que tapa el fondo, . = transparente.
Una casilla es una columna del Oric (6 puntos) por 12 lineas; los personajes son de 12 x 12 y pisan la casilla y media de cada lado."""
import importlib.util, os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, os.path.join(AQ, "../../src/juego"))
import boss_art
def modulo(nom, f):
    s = importlib.util.spec_from_file_location(nom, os.path.join(AQ, f)); m = importlib.util.module_from_spec(s); d = sys.path[:]; sys.path.insert(1, os.path.dirname(os.path.join(AQ, f))); s.loader.exec_module(m); sys.path[:] = d; return m
def gira(s): return [r[::-1] for r in s]
def borde(s):
    """un punto negro alrededor, para que se despegue del fondo"""
    h, w = len(s), len(s[0]); t = [list(r) for r in s]
    for y in range(h):
        for x in range(w):
            if s[y][x] == "." and any(0 <= y + b < h and 0 <= x + a < w and s[y + b][x + a] == "#" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): t[y][x] = "o"
    return ["".join(r) for r in t]
d = lambda t: t.split()
HAT = d("....####.... ..########.. .##########.")
P = {}
P["pie"] = HAT + d("...o##o#.... ...#####.... ..##o#o##... .###o#o###.. .#.##o##.#.. .#.ooooo.#.. ...#####.... ...##o##.... ...##.###...")
P["anda1"] = HAT + d("...o##o#.... ...#####.... ..##o#o#.... .###o#o###.. .#.##o##.##. ...ooooo.... ..######.... .###o.###... .##....###..")
P["anda2"] = HAT + d("...o##o#.... ...#####.... ...#o#o#.... ..##o#o##... ..##o##.#... ...ooooo.... ...#####.... ...###o#.... ....####....")
P["tira"] = HAT + d("...o##o#.... ...#####.... ..##o#o####. .###o#o####. .#.##o##.... .#.ooooo.... ..#######... .###..###... .##....##...")
P["salta"] = HAT + d("#..o##o#..#. ##.#####.##. .###o#o###.. ..##o#o##... ...##o##.... ...ooooo.... ..#######... .###...###.. .##.....#...")
P["trepa1"] = d("....####..#. ..########.# .##########. ...#####.##. .#######.#.. ##.#o#o##... #..#####.... ...ooooo.... ...######... ..###.###... ..##...##... .......##...")
P["cuerda1"] = d(".##....##... .##.##.##... ..######.... .##########. .##o##o#.... ..#######... ...#o#o##... ...#o#o#.... ...ooooo.... ...######... ..##..##.... .##..##.....")
P["cuerda2"] = d("...##....##. ...##.##.##. ....######.. .##########. ...o##o#.##. ...#######.. ..##o#o#.... ...#o#o#.... ...ooooo.... ..######.... ...##..##... ....##..##..")
P["tumba"] = ["." * 12] * 7 + d("......####.. ....#######. ##o##o##o#.. ####o#####.. ##.#####.##.")
nin = d("....####.... ...######... ...######.#. ...o#oo#o##. ...######...")
E = {}
E["n0"] = nin + d("..#oooooo#.. .##oooooo##. .#o#oooo#o#. .###oooo###. ...#oooo#... ...#o##o#... ..###..###..")
E["n1"] = nin + d("..#oooooo#.. ###oooooo##. #o#oooooo#o# ...#oooo###. ..#oo##oo#.. .#oo#..#oo#. .###....###.")
E["n2"] = nin + d("...#oooo#... ...#o#oo#... ...#o##o#... ...##o##.... ...#oooo#... ....#oo#.... ....####....")
O = {"est0": d("..#... ..#... ##o##. ..#... ..#..."), "est1": d("#...#. .#.#.. ..o... .#.#.. #...#."), "ola": d(".####. #o##o# ######"), "bola": d(".###.. #oo##. ##o##. .###.."),
 "humo0": d("............ ............ .....#...... ..#..#..#... ...#.#.#.... .oo#####oo.. ###########. .oo#####oo.. ...#.#.#.... ..#..#..#... .....#...... ............"),
 "humo1": d(".#......#... ....#....... #........#.. ...#..#..... ............ #..........# ....##...... #..........# ............ ...#..#..... #........#.. .#...#...#..")}
def shogun(n):
    """el del QL, 24 x 36, a 18 columnas; cada color queda separado de su vecino por una linea negra"""
    a = boss_art.pose(n); h, w = 36, 18; cols = [round(x * 23 / 17) for x in range(w)]; q = [[a[y][c] for c in cols] for y in range(h)]; s = [["."] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            c = q[y][x]
            if c == ".": continue
            s[y][x] = "o" if c == "K" else "#"
            if c != "K":
                for dx, dy in ((1, 0), (0, 1)):
                    if x + dx < w and y + dy < h and q[y + dy][x + dx] not in (c, ".", "K") and not (dx and x >= 9): s[y][x] = "o"
                if x > 9 and q[y][x - 1] not in (c, ".", "K"): s[y][x] = "o"
    return ["".join(r) for r in s]
def dibujos():
    """(nombre, puntos, tres desplazamientos): el dibujo se elige con la posicion dentro de la columna: 0-1, 2-3 o 4-5"""
    o = []
    for k, s in P.items(): o += [("P_" + k, borde(s), (0, 3)), ("P_" + ("trepa2" if k == "trepa1" else k + "_I"), borde(gira(s)), (0, 3))]
    for k, s in E.items(): o += [("E_" + k, borde(s), (1, 3, 5)), ("E_" + k + "_I", borde(gira(s)), (1, 3, 5))]
    for k, s in O.items(): o.append(("O_" + k, s if "humo" in k else borde(s), (3,) if "humo" in k else (0, 2, 4)))
    for n in range(4): o.append(("S%d" % n, borde(shogun(n)), (0,)))
    return o
def columnas(s, d):
    """por columnas de 6 puntos: primero todas las mascaras (1 = se ve el fondo) y luego los dibujos"""
    w = (len(s[0]) + d + 5) // 6; t = [("." * d + r).ljust(w * 6, ".") for r in s]
    while w > 1 and all(set(r[6 * w - 6:6 * w]) <= {"."} for r in t): w -= 1
    f = lambda c, i, s_: sum(32 >> k for k in range(6) if t[i][6 * c + k] in s_)
    return w, b"".join(bytes(0xC0 | f(c, i, ".") for i in range(len(s))) + bytes(f(c, i, "#") for i in range(len(s))) for c in range(w))
# ---------------------------------------------------------------- casillas de 6 x 12. Una linea que empieza por ! va invertida: tinta contraria sobre blanco
V = "......"; B = {}; C = {}
def pon(nom, car, t): t = t.split() if isinstance(t, str) else t; t = t + [V] * (12 - len(t)); assert len(t) == 12 and all(len(r.lstrip("!")) == 6 for r in t), (nom, t); B[nom] = t; C[nom] = car
pon("nada", " ", [])
pon("ladrillo", "#", "!###### !##.### !##.### !##.### !...... !#####. !#####. !###### ...... ...... ...... ......")
pon("escalera", "H", ["##..##", "######", "##..##", "##..##"] * 3)
pon("cuerda", "-", [V] * 3 + ["##.##.", ".##.##"])
pon("puertaA", "D", "###### #...## #...## #...## #...## #...## #...#. #...## #...## #...## #...## ######")
pon("puertaC", "D", "###### #....# #.##.# #.##.# #....# #.#..# #.#.## #.#..# #....# #.##.# #....# ######")
pon("llave", "k", ". .".replace(".", V) + " " + V + " .###.. #...#. #...#. .###.. ..#... ..#... ..###. ..#... ..###.")
LEX = dict(E="### #.. ##. #.. ###", X="#.# #.# .#. #.# #.#", I="### .#. .#. .#. ###", T="### .#. .#. .#. .#."); car = [["#"] * 18 for _ in range(7)] + [["."] * 18 for _ in range(5)]
for x, l in ((1, "E"), (5, "X"), (9, "I"), (13, "T")):
    for j, r in enumerate(LEX[l].split()):
        for i, c in enumerate(r):
            if c == "#": car[1 + j][x + i] = "."
for y in range(7, 12): car[y][2] = car[y][15] = "#"
for k in range(3): pon("cartel%d" % k, "abc"[k], ["".join(r[6 * k:6 * k + 6]) for r in car])
pon("poste", "p", ["..##.."] * 12)
f = ".####."; cap = ["######", "######", ".#.##."]; f = ".#.##."; pie = [".#.##.", "######", "######"]
pon("col1", "=", cap + [f] * 6 + pie); pon("colA", "=", cap + [f] * 9); pon("colM", "=", [f] * 12); pon("colB", "=", [f] * 9 + pie)
pon("pinchos", "^", [V] * 4 + "..#... ..#... .###.. .###.. .###.. #####. ###### ######".split())
pon("roca", "r", ".####. ###### ##.### #.#### ###### ####.# ###.## ###### #.#### ##.### ###### .####.")
pon("moneda", "$", [V] * 2 + "..##.. .####. ##.### #.#### #.#### ##.### .####. ..##..".split())
pon("cana", "x", ".###.. .###.. .##... .###.. .###.. .###.. .##... .###.. .###.. .###.. ...... #####.")
pon("teja", " ", "###### !...... .####. .####. .####. !...... #....# #....# ...... ......")
pon("piedra", " ", "###### #..... #..... #..... ###### ...#.. ...#.. ...#.. ###### ......")
far = ["....####....", "...######...", "..########..", ".##.####.##.", ".##.####.##.", "##..####..##", "##..####..##", "##..####..##", "############", "##..####..##", "##..####..##", "##..####..##", ".##.####.##.", ".##.####.##.", "..########..", "...######...", "....####....", ".....##.....", "....####....", "....#.##....", "....#.##....", "......#.....", "............", "............"]
for j in range(2):
    for i in range(2): pon("farol%d%d" % (j, i), " ", [r[6 * i:6 * i + 6] for r in far[12 * j:12 * j + 12]])
BALD = list(B); SOLIDAS = "#=rx"
def bald(k): return bytes((0xC0 if r[0] == "!" else 0x40) | int("".join("1" if c == "#" else "0" for c in r.lstrip("!")), 2) for r in B[k])
# ---------------------------------------------------------------- letras de 5 x 7, por columnas (bit 0 = arriba)
L57 = """00 00 00 00 00|00 00 5F 00 00|00 07 00 07 00|14 7F 14 7F 14|24 2A 7F 2A 12|23 13 08 64 62|36 49 55 22 50|00 05 03 00 00|00 1C 22 41 00|00 41 22 1C 00|14 08 3E 08 14|08 08 3E 08 08|00 50 30 00 00|08 08 08 08 08|00 60 60 00 00|20 10 08 04 02
3E 51 49 45 3E|00 42 7F 40 00|42 61 51 49 46|21 41 45 4B 31|18 14 12 7F 10|27 45 45 45 39|3C 4A 49 49 30|01 71 09 05 03|36 49 49 49 36|06 49 49 29 1E|00 36 36 00 00|00 56 36 00 00|08 14 22 41 00|14 14 14 14 14|00 41 22 14 08|02 01 51 09 06
32 49 79 41 3E|7E 11 11 11 7E|7F 49 49 49 36|3E 41 41 41 22|7F 41 41 22 1C|7F 49 49 49 41|7F 09 09 09 01|3E 41 49 49 7A|7F 08 08 08 7F|00 41 7F 41 00|20 40 41 3F 01|7F 08 14 22 41|7F 40 40 40 40|7F 02 0C 02 7F|7F 04 08 10 7F|3E 41 41 41 3E
7F 09 09 09 06|3E 41 51 21 5E|7F 09 19 29 46|46 49 49 49 31|01 01 7F 01 01|3F 40 40 40 3F|1F 20 40 20 1F|3F 40 38 40 3F|63 14 08 14 63|07 08 70 08 07|61 51 49 45 43|00 7F 41 41 00|02 04 08 10 20|00 41 41 7F 00|04 02 01 02 04|40 40 40 40 40"""
def fuente():
    o = bytearray()
    for g in L57.replace("\n", "|").split("|"): c = [int(x, 16) for x in g.split()]; o += bytes(sum(16 >> i for i in range(5) if c[i] >> r & 1) << 0 for r in range(7)) + b"\0"
    assert len(o) == 512; return bytes(o)
if __name__ == "__main__":
    from PIL import Image
    im = Image.new("RGB", (260, 200), (70, 40, 90)); x = y = al = 0
    def dib(s, t1, t2):
        global x, y, al
        if x + 24 > 258: x = 0; y += al + 2; al = 0
        for j, r in enumerate(s):
            inv = r[0] == "!"
            for i, c in enumerate(r.lstrip("!")):
                if c != ".": im.putpixel((x + i, y + j), (0, 0, 0) if c == "o" else (255, 0, 0) if inv else t1 if j < 3 else t2)
                elif inv: im.putpixel((x + i, y + j), (255,) * 3)
        x += len(s[0].lstrip("!")) + 2; al = max(al, len(s))
    for n, s, _ in dibujos(): dib(s, (255, 255, 0), (0, 255, 255) if n[0] != "E" else (255, 255, 255))
    x = 0; y += al + 3; al = 0
    for k in B: dib([r.replace(".", "o") if r[0] != "!" else r for r in B[k]], (255, 255, 0), (0, 255, 255))
    im.resize((260 * 6, 200 * 5), 0).save(sys.argv[1])
    print(sum(len(columnas(s, e)[1]) for _, s, ds in dibujos() for e in ds), 12 * len(B))
