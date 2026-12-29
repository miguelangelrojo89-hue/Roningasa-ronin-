"""Dibujos para el Alice de 4 K y el MC-10: 128 x 96 puntos en cuatro colores. Casillas de 4 x 6 y personajes de 8 x 10.
. = fondo azul (en los personajes, transparente), o = azul que tapa, G verde, Y amarillo, R rojo, c = el color del suelo del nivel"""
COL = {"G": 0, "Y": 1, ".": 2, "o": 2, "R": 3}
s = lambda t: t.split()
HAT = s("...YY... .YYYYYY. YYYYYYYY")
CARA = s("..GGoG.. ..GGGG..")
P = {
 "pie": HAT + CARA + s(".GGGGGG. G.GGGG.G ..RRRR.. ..G..G.. .GG..GG."),
 "anda1": HAT + CARA + s(".GGGGGG. G.GGGG.G ..RRRR.. .GG..GG. GG....GG"),
 "anda2": HAT + CARA + s("..GGGG.. .GGGGG.. ..RRRR.. ...GG... ..GGG..."),
 "salta": s("G..YY..G GYYYYYYG YYYYYYYY") + CARA + s("..GGGG.. ..RRRR.. .GGGGGG. GG....GG ........"),
 "n0": s("..RRRR.. .RRRRRR. .RYoYoR. ..RRRR.. .RRRRRR. RRRRRRRR R.RRRR.R ..YYYY.. ..R..R.. .RR..RR."),
 "n1": s("..RRRR.. .RRRRRR. .RYoYoR. ..RRRR.. .RRRRRR. RRRRRRRR R.RRRR.R ..YYYY.. .RR..RR. RR....RR"),
 "n2": s("..RRRR.. .RRRRRR. .RYoYoR. ..RRRR.. ..RRRR.. .RRRRRR. .RRRRR.. ..YYYY.. ...RR... ..RRR..."),
 "tira": HAT + s("..GGoG.. ..GGGG.. .GGGGGGG G.GGGG.. ..RRRR.. .GG..GG. GG....GG"),
 "trepa1": s("...YY.G. .YYYYYYG YYYYYYYY ..GGGG.G G.GGGGGG GGGGGG.. ..RRRR.. ..GGGG.. ..G..GG. .GG....."),
 "cuerda1": s("G......G GG.YY.GG .YYYYYY. YYYYYYYY ..GGoG.. ..GGGG.. ..RRRR.. ..GGGG.. .GG..GG. .G....G."),
 "cuerda2": s("...G...G ..GYYYGG .YYYYYY. YYYYYYYY ..GGoG.. ..GGGG.. ..RRRR.. ..GGGG.. ...GGG.. ..GG.G.."),
 "tumba": ["........"] * 6 + s("....YY.. .GG.YYYY GGRGGGo. G.GGGGG.")}
ORDEN = s("pie anda1 anda2 salta n0 n1 n2 tira trepa1 cuerda1 cuerda2 tumba")     # los mismos numeros que en el Alice 32
CAS = [
 ("nada", s(".... .... .... .... .... ....")), ("cuerda", s(".... YRYR RYRY .... .... ....")), ("escalera", s("G..G GGGG G..G G..G GGGG G..G")),
 ("moneda", s(".... .YY. YYRY YYRY .YY. ....")), ("llave", s("YYY. Y.Y. YYY. .Y.. .YY. .YY.")), ("puertaC", s("RRRR RYYR RYYR RYoR RYYR RYYR")), ("puertaA", s("GGGG G... G... G... G... G...")),
 ("cartel0", s("YYYG Y... YY.. Y... YYYG ....")), ("cartel1", s(".GYY G..Y G..Y G..Y .GYY ....")), ("cartel2", s("YGGG ..G. ..G. ..G. Y.G. ....")),
 ("poste", s(".GG. .GG. .GG. .GG. .GG. .GG.")), ("pinchos", s(".... .... Y.Y. R.R. RRRR RRRR")), ("ladrillo", s("cccc ccc. .... c.cc c.cc ....")),
 ("roca", s(".GG. GGYG GGGG GYGG GGGG .GG.")), ("col1", s("GGGG .YY. .YY. .YY. .YY. GGGG")), ("colA", s("GGGG .YY. .YY. .YY. .YY. .YY.")), ("colM", [".YY."] * 6), ("colB", s(".YY. .YY. .YY. .YY. .YY. GGGG")),
 ("bambu", s(".GG. .GG. .YY. .GG. .GG. .GG.")), ("margen", ["GGGG"] * 6)]
ESTR = (s(".Y.. YYY. .Y.."), s("Y.Y. .Y.. Y.Y."), s(".R.. RYR. YYY."), s(".R.. RYR. .R.."))        # las dos ultimas, las ondas del Shogun
CAB = s(".....YY..... Y....YY....Y .Y..YYYY..Y. ..YRRRRRRY.. ...RRRRRR... ..RRRRRRRR.. ..YYYYYYYY..")
TRO = s("...YY..YY... RRR.GGGG.RRR RRRGGYYGGRRR YYYGYRRYGYYY RRRGYRRYGRRR .GG.GYYG.GG. .GGRRRRRRGG. .YYR.RR.RYY.")
JEFE = (CAB + s(".RRYYYYYYRR. .RRY.YY.YRR.") + TRO + s("...GG..GG..."), CAB + s(".RRYYYYYYRR. .RRY.YY.YRR.") + TRO + s("..GG....GG.."),
 CAB[:4] + s("YY.RRRRRR.YY GGRRRRRRRRGG GGYYYYYYYYGG GGRYYYYYYRGG GGRY.YY.YRGG RR.YY..YY.RR RRR.GGGG.RRR ...GGYYGG... ...GYRRYG... ...GYRRYG... ....GYYG.... ...RRRRRR... ...R.RR.R... ...GG..GG..."),
 s("..Y..YY..Y.. Y....YY....Y .YY.YYYY.YY. ..YRRRRRRY.. ...RRRRRR... ..RRRRRRRR.. ..YYYYYYYY.. .RRY.YY.YRR. .RRYYYYYYRR. ...Y....Y...") + TRO[1:] + s("...GG..GG..."))
FUENTE = {" ": "...............", "A": ".#.#.####.##.#", "0": "####.##.##.####", "1": ".#.##..#..#.###", "2": "##...#.#.#..###", "3": "##...#.#...###.", "4": "#.##.####..#..#", "5": "####..##...###.", "6": ".###..####.####", "7": "###..#.#..#..#.", "8": "####.#####.####", "9": "####.####..###.",
 "A": ".#.#.#####.##.#", "B": "##.#.###.#.###.", "C": ".###..#..#...##", "D": "##.#.##.##.###.", "E": "####..##.#..###", "F": "####..##.#..#..", "G": ".###..#.##.#.##", "H": "#.##.#####.##.#", "I": "###.#..#..#.###", "J": "..#..#..##.#.#.", "K": "#.##.###.#.##.#", "L": "#..#..#..#..###", "M": "#.########.##.#",
 "N": "##.#.##.##.##.#", "O": "####.##.##.####", "P": "##.#.###.#..#..", "Q": ".#.#.##.###..##", "R": "##.#.###.#.##.#", "S": ".###...#...###.", "T": "###.#..#..#..#.", "U": "#.##.##.##.####", "V": "#.##.##.##.#.#.", "W": "#.##.##.#####.#", "X": "#.##.#.#.#.##.#", "Y": "#.##.#.#..#..#.", "Z": "###..#.#.#..###", ":": "....#.....#....", "-": "......###......", "+": "....#.###.#...."}
def octeto(t): return sum(COL[c] << (6 - 2 * i) for i, c in enumerate(t))
def casilla(a, c="R"): assert len(a) == 6 and all(len(l) == 4 for l in a), a; return bytes(octeto(l.replace("c", c)) for l in a)
def plana(a):
    """por linea, dos mascaras (1 = se ve el fondo) y dos octetos; el programa los corre medio octeto si hace falta"""
    o = bytearray()
    for l in a:
        l = l.ljust(8, "."); q = [l[0:4], l[4:8]]; m = [sum(3 << (6 - 2 * j) for j, c in enumerate(x) if c == ".") for x in q]; o += bytes(m + [octeto(x) & ~y & 255 for x, y in zip(q, m)])
    return bytes(o)
def figuras():
    o = b""
    for k in ORDEN:
        a = P[k]; assert len(a) == 10 and all(len(l) == 8 for l in a), k
        for b in (a, [l[::-1] for l in a]): o += plana(b)
    return o
def estrellas(): return b"".join(map(plana, ESTR))
def shogun(): assert all(len(a) == 18 and all(len(l) == 12 for l in a) for a in JEFE); return b"".join(octeto(l[i:i + 4]) .to_bytes(1, "big") for a in JEFE for l in a for i in (0, 4, 8))
def fuente():
    o = b""
    for c in range(32, 91): t = FUENTE.get(chr(c), "." * 15); assert len(t) == 15, chr(c); v = int(t.replace("#", "1").replace(".", "0"), 2) << 1; o += bytes((v >> 8, v & 255))
    return o
