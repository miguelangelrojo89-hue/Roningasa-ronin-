"""Dibujos para el Alice: casillas de 8 x 10 y personajes de 16 x 10, sacados de los del ZX (16 x 12) quitandoles dos lineas"""
import importlib.util, os
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location("dibujoszx", os.path.join(AQ, "../../zx/src/dibujos.py")); Z = importlib.util.module_from_spec(s); s.loader.exec_module(Z)
FUERA = dict(pie=(1, 7), anda1=(1, 7), anda2=(1, 7), tira=(1, 8), salta=(1, 7), trepa1=(4, 9), cuerda1=(2, 7), cuerda2=(2, 7), tumba=(0, 1), n0=(1, 8), n1=(1, 8), n2=(1, 8))   # lineas que sobran
def figuras():
    r = []
    for k in "pie anda1 anda2 salta n0 n1 n2 tira trepa1 cuerda1 cuerda2 tumba".split():
        a = Z.P.get(k) or Z.E[k]; r.append((k, Z.borde([l for y, l in enumerate(a) if y not in FUERA[k]])))
    return r
def octeto(t, que): return sum(1 << i for i, c in enumerate(t) if c in que)          # el punto de la izquierda es el bit 0
def figura(a): return b"".join(bytes((octeto(l[:8], "."), octeto(l[8:], "."), octeto(l[:8], "#"), octeto(l[8:], "#"))) for l in a)
V = "........"
EXIT = ["#" * 24, "#....##.###.##....##....", "#.######.#.####..####..#", "#...#####.#####..####..#", "#.######.#.####..####..#", "#....##.###.##....###..#", "#" * 24] + ["..##..............##...."] * 3
CAS = [
 ("nada", 0, [V] * 10),
 ("cuerda", 3, [V] * 2 + "##..##.. .##..##. ..##..##".split() + [V] * 5),
 ("escalera", 2, "##....## ######## ######## ##....## ##....## ##....## ######## ######## ##....## ##....##".split()),
 ("moneda", 3, [V] + "..####.. .######. ##.##.## ##.##### ##.##### ##.##.## .######. ..####..".split() + [V]),
 ("llave", 7, [V] + "..###... .##.##.. .##.##.. ..###... ...#.... ...###.. ...#.... ...###.. ........".split()),
 ("puertaC", 5, "######## #......# #.####.# #.####.# #......# #.##...# #.##.#.# #......# #.####.# ########".split()),
 ("puertaA", 2, "######## #....### #....### #....### #....### #...#.## #....### #....### #....### ########".split()),
 *[("cartel%d" % k, 2, [l[8 * k:8 * k + 8] for l in EXIT]) for k in range(3)],
 ("poste", 2, ["..##...."] * 10),
 ("pinchos", 7, [V] * 2 + "...#.... ...#...# ..##..## .###.### .###.### .####### ######## ########".split()),
 ("ladrillo", 1, "######## ###.#### ###.#### ###.#### ........ #######. #######. ........ .#.#.#.# ........".split()),
 ("roca", 7, "..#####. .####### ###.#### ##.##.## ######## ####.### #######. ##.####. ###..### .#####..".split()),
 ("col1", 6, "######## .######. ..#.##.. ..#.##.. ..#.##.. ..#.##.. ..#.##.. ..#.##.. .######. ########".split()),
 ("colA", 6, "######## .######. ........".split() + ["..#.##.."] * 7), ("colM", 6, ["..#.##.."] * 10), ("colB", 6, ["..#.##.."] * 7 + "........ .######. ########".split()),
 ("teja", 1, "...##... ..####.. .######. ######## ######## ##.##.## #..##..# ######## ........ ########".split()),
 ("piedra", 6, "######## #.....## #.....## #......# ######## ....#... ....##.. ....#... ######## ........".split()),
 ("bambu", 2, "..###... ..###... ..##.... ..###... .......# ..####.# ..###### ..###... ..##.... ..###...".split())]
ESTR = ("..#..... ..#..... ##.##... ..#..... ..#.....".split(), "#...#... .#.#.... ..#..... .#.#.... #...#...".split())
def casilla(a): assert len(a) == 10 and all(len(l) == 8 for l in a), a; return bytes(octeto(l, "#") for l in a)
def estrella(a): return bytes(3) + bytes(octeto(l, "#") for l in a) + bytes(2)
if __name__ == "__main__":
    import sys
    from PIL import Image
    im = Image.new("RGB", (17 * 12 + 4, 52), (70, 40, 90))
    for i, (k, a) in enumerate(figuras()):
        for y, l in enumerate(a):
            for x, c in enumerate(l):
                if c != ".": im.putpixel((2 + i * 17 + x, 2 + y), ((0, 255, 255) if k[0] != 'n' else (255, 0, 255)) if c == "#" else (0, 0, 0))
    P = [(255 * (c & 1), 255 * (c >> 1 & 1), 255 * (c >> 2 & 1)) for c in range(8)]
    for i, (k, col, a) in enumerate(CAS):
        for y, l in enumerate(a * 2):
            for x, c in enumerate(l): im.putpixel((2 + i * 9 + x, 16 + y), P[col] if c == "#" else (0, 0, 0))
    im.resize((im.width * 6, im.height * 6), 0).save(sys.argv[1])
