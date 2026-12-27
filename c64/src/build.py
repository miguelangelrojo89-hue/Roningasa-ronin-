"""Compila El Roningasa Ronin para Commodore 64. Uso: python3 build.py CARPETA [-DNIVEL0=3 ...] [-rapido]
Hace falta cc65, gcc, Python 3 con pillow y numpy. Con -rapido no comprime: deja solo la imagen de la memoria (.img), para las pruebas.
Salen roningasa_ronin.prg y roningasa_ronin.d64 (y .map y .lbl para las pruebas)."""
import hashlib, os, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import genera
C = genera.C; NOM = "roningasa_ronin"
def sh(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, cwd=AQ, **k); assert r.returncode == 0 and "Warning" not in r.stderr, r.stdout + r.stderr; return r.stdout
def d64(nombre, ficheros):
    """disco de 35 pistas: [(nombre, bytes)]"""
    sec = lambda t: 21 if t < 18 else 19 if t < 25 else 18 if t < 31 else 17; ini = lambda t: 256 * sum(sec(i) for i in range(1, t)); d = bytearray(174848); usado = {(18, 0), (18, 1)}; pet = lambda s, n: s.upper().encode().ljust(n, b"\xa0"); ent = b""
    libres = [(t, s) for t in [*range(17, 0, -1), *range(19, 36)] for s in range(sec(t))]; t = 17; s = 0
    for nom, b in ficheros:
        tro = [b[i:i + 254] for i in range(0, len(b), 254)]; sit = []
        for _ in tro:                                  # salta 10 sectores, como el DOS
            while not any((t, x) not in usado for x in range(sec(t))): t = t - 1 if 1 < t < 18 else 19 if t == 1 else t + 1; s = 0
            while (t, s) in usado: s = (s + 1) % sec(t)
            sit.append((t, s)); usado.add((t, s)); s = (s + 10) % sec(t)
        for i, x in enumerate(tro): p = ini(sit[i][0]) + 256 * sit[i][1]; d[p:p + 2] = bytes(sit[i + 1] if i + 1 < len(tro) else (0, len(x) + 1)); d[p + 2:p + 2 + len(x)] = x
        ent += bytes([0, 0, 0x82, *sit[0]]) + pet(nom, 16) + bytes(9) + bytes([len(tro) & 255, len(tro) >> 8])
    p = ini(18); d[p:p + 4] = bytes([18, 1, 0x41, 0])
    for q in range(1, 36): l = [x for x in range(sec(q)) if (q, x) not in usado]; m = sum(1 << x for x in l); d[p + 4 * q:p + 4 * q + 4] = bytes([len(l), m & 255, m >> 8 & 255, m >> 16])
    d[p + 144:p + 171] = pet(nombre, 16) + b"\xa0\xa0RR\xa02A\xa0\xa0\xa0\xa0"; d[p + 256:p + 258] = b"\0\xff"; d[p + 256:p + 256 + len(ent)] = b"\0\xff" + ent[2:]; return bytes(d)
def lz(d):
    T = tempfile.mkdtemp(); sh("gcc", "-O2", "-o", T + "/lz", "lz.c"); z = subprocess.run([T + "/lz"], input=d, capture_output=True, check=True).stdout; assert C.deslz(z) == d; return z
def monta(imagen, arranque, donde=0x900):
    z = lz(imagen); T = tempfile.mkdtemp(); open(os.path.join(AQ, "carga.inc"), "w").write("DATOS = %d\nDONDE = $%04X\nARRANQUE = $%04X\n" % (len(z), donde, arranque)); s = 0xFFFA - len(z); d = donde; p = 0      # se descomprime sobre si mismo: comprueba que no se pisa
    while z[p] != 127:
        t = z[p]; q = p + 1
        if t < 127: n = t + 1; q += n
        else:
            n = (t & 63) + 2
            if t & 63 == 63: n += z[q]; q += 1
            q += 2 if t & 64 else 1
        d += n; p = q; assert d <= s + p, ("se pisa", hex(d), hex(s + p))
    sh("ca65", "-o", T + "/c.o", "carga.s"); sh("ld65", "-C", "carga.cfg", "-o", T + "/c", T + "/c.o"); return open(T + "/c", "rb").read() + z
def compila(sal, defs=(), rapido=False):
    os.makedirs(sal, exist_ok=True); sal = os.path.join(os.path.abspath(sal), NOM); T = tempfile.mkdtemp(); tam, spr, p, m = genera.todo()
    sh("cc65", "-t", "none", "-Oirs", "-Cl", "--codesize", os.environ.get("TALLA","120"), *defs, "-o", T + "/juego.s", "juego.c"); [sh("ca65", "-g", "-o", "%s/%s.o" % (T, n), f) for n, f in (("juego", T + "/juego.s"), ("motor", "motor.s"), ("sid", "sid.s"))]
    sh("ld65", "-C", "juego.cfg", "-m", sal + ".map", "-Ln", sal + ".lbl", "-o", T + "/j", T + "/motor.o", T + "/juego.o", T + "/sid.o", "none.lib"); j = open(T + "/j", "rb").read(); col = open(T + "/j.col", "rb").read()
    fin = int(re.search(r"^BSS +([0-9A-F]+) +([0-9A-F]+)", open(sal + ".map").read(), re.M)[2], 16); im = bytearray(0xFF40 - 0x900); im[:len(j)] = j; pon = lambda a, b: im.__setitem__(slice(a - 0x900, a - 0x900 + len(b)), b); assert 0x900 + len(j) <= 0xBC00 and fin < 0xC000
    pon(0xBC00, col); pon(0xC000, m); pon(0xC400, spr); pon(0xE000, p); open(sal + ".img", "wb").write(im)
    if rapido: print("sin comprimir; hasta $%04X" % fin); return sal
    prg = genera.recuerda("prg%s" % hashlib.md5(im).hexdigest(), lambda: monta(bytes(im), 0x900), "carga.s", "deslz.inc", "build.py"); open(sal + ".prg", "wb").write(prg); open(sal + ".d64", "wb").write(d64("RONINGASA RONIN", [("RONINGASA RONIN", prg)]))
    print(tam, "| programa y datos %d, hasta $%04X con variables, libres %d | prg %d" % (len(j), fin, 0xC000 - fin, len(prg))); return sal
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")], "-rapido" in sys.argv)
