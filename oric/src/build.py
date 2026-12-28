"""Compila El Roningasa Ronin para el Oric-1 de 48 K y el Atmos. Uso: python3 build.py CARPETA [-DNIVEL0=3 ...]
Hace falta cc65 y Python 3 con pillow y numpy. Sale roningasa_ronin_oric.tap (y .map y .lbl para las pruebas)."""
import os, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import genera
NOM = "roningasa_ronin_oric"; TOPE = 0x9900; INI = 0x400
def sh(*a): r = subprocess.run(a, capture_output=True, text=True, cwd=AQ); assert r.returncode == 0 and "Warning" not in r.stderr, r.stdout + r.stderr; return r.stdout
def tap(nombre, ini, b):
    """cinta: sincronia, cabecera (codigo maquina, arranca solo), nombre y datos"""
    fin = ini + len(b) - 1; return b"\x16" * 8 + bytes([0x24, 0, 0, 0x80, 0xC7, fin >> 8, fin & 255, ini >> 8, ini & 255, 0]) + nombre.encode() + b"\0" + b
def compila(sal, defs=()):
    os.makedirs(sal, exist_ok=True); sal = os.path.join(os.path.abspath(sal), NOM); T = tempfile.mkdtemp(); tam, son = genera.todo(TOPE)
    sh("cc65", "-t", "none", "-Oirs", "-Cl", "--codesize", os.environ.get("TALLA", "100"), *defs, "-o", T + "/juego.s", "juego.c"); [sh("ca65", "-g", "-o", "%s/%s.o" % (T, n), f) for n, f in (("juego", T + "/juego.s"), ("motor", "motor.s"), ("graficos", "graficos.s"))]
    r = subprocess.run(["ld65", "-C", "juego.cfg", "-D", "__SONIDO__=%d" % son, "-m", sal + ".map", "-Ln", sal + ".lbl", "-o", T + "/j", T + "/motor.o", T + "/juego.o", T + "/graficos.o", "none.lib"], capture_output=True, text=True, cwd=AQ)
    if r.returncode: print(tam); sys.exit(r.stderr)
    j = open(T + "/j", "rb").read(); m = re.findall(r"^(\w+) +([0-9A-F]{6}) +([0-9A-F]{6}) +([0-9A-F]{6})", open(sal + ".map").read(), re.M); assert INI + len(j) == 0x9B00, hex(len(j))
    bss = next(int(x[2], 16) + 1 for x in m if x[0] == "BSS"); t = tap("RONINGASA", INI, j); open(sal + ".tap", "wb").write(t); print(tam); print({x[0]: int(x[3], 16) for x in m}, "libres", son - bss, "cinta", len(t)); return sal
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")])
