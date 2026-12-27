"""Compila El Roningasa Ronin para el ZX Spectrum. Uso: python3 build.py salida.tap [-DAUTO=1 -DNIVEL0=3 ...]
Hace falta sdcc, Python 3 con pillow y numpy."""
import os, pickle, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import genera, pantallas
INI = 0x8B8E
def sh(*a, **k): return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout
def simbolos(mapa): return {m[2]: int(m[1], 16) for m in re.finditer(r"([0-9A-F]{8})  (\S+)", open(mapa).read())}
def lee(ihx):
    m = bytearray(65536)
    for l in open(ihx):
        n, q, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
        if t == 0: m[q:q + n] = bytes.fromhex(l[9:9 + 2 * n])
    return m
def bloque(flag, d): b = bytes([flag]) + bytes(d); x = 0; [x := x ^ c for c in b]; b += bytes([x]); return bytes([len(b) & 255, len(b) >> 8]) + b
def cabecera(tipo, nom, n, a, b): return bloque(0, bytes([tipo]) + nom.encode().ljust(10)[:10] + b"".join(bytes([v & 255, v >> 8]) for v in (n, a, b)))
def basic():
    num = lambda v: str(v).encode() + bytes([14, 0, 0, v & 255, v >> 8, 0]); o = b""
    CLEAR, LOAD, SCREEN, CODE, BORDER, PAPER, INK, POKE, RAND, USR = 0xFD, 0xEF, 0xAA, 0xAF, 0xE7, 0xDA, 0xD9, 0xF4, 0xF9, 0xC0; b = lambda *x: b"".join(y if isinstance(y, bytes) else bytes([y]) for y in x)
    ls = [b(BORDER, num(0), b":", PAPER, num(0), b":", INK, num(0), b":", CLEAR, num(INI - 1)), b(LOAD, b'""', SCREEN, b":", POKE, num(23739), b",", num(111), b":", LOAD, b'""', CODE, b":", RAND, USR, num(INI))]
    for k, l in enumerate(ls): l += b"\r"; o += bytes([0, 10 * k + 10, len(l) & 255, len(l) >> 8]) + l
    return o
def compila(sal, defs=()):
    T = tempfile.mkdtemp(); tam = genera.todo(); lib = [l for l in sh("sdcc", "-mz80", "--print-search-dirs").split("\n") if l.startswith("/") and os.path.exists(l + "/z80.lib")][-1]
    def enlaza(nom, *l): 
        open(T + "/%s.lk" % nom, "w").write("\n".join(["-mjxu", "-i %s/%s.ihx" % (T, nom), *l, "", "-e", ""])); r = subprocess.run(["sdldz80", "-nf", T + "/%s.lk" % nom], capture_output=True, text=True); assert r.returncode == 0 and "Undefined" not in r.stdout + r.stderr, r.stdout + r.stderr
        return simbolos(T + "/%s.map" % nom)
    base = 0xC265; genera.ay(base)            # el programa del AY y, detras, sus datos
    sh("sdasz80", "-plosgff", "-I" + AQ, T + "/ay.rel", "ay.s", cwd=AQ); sy = enlaza("ay", "-b _CODE = 0xC000", T + "/ay.rel"); n = sy["l__CODE"]; assert sy["findatos"] == base, "en build.py, base tiene que ser 0x%04X" % sy["findatos"]
    ay = bytes(lee(T + "/ay.ihx")[0xC000:0xC000 + n]); assert n <= 16384
    m = open(AQ + "/motor.s").read().replace("#LARGOAY", "#%d" % n); open(T + "/motor.s", "w").write(m); sh("sdasz80", "-plosgff", "-I" + AQ, T + "/motor.rel", T + "/motor.s")
    sh("sdcc", "-mz80", "--std-c11", "--opt-code-size", "--max-allocs-per-node", "3000", *defs, "-c", "juego.c", "-o", T + "/juego.rel", cwd=AQ)
    q = ["-b _CODE = 0x%04X" % INI, "-k " + lib, "-l z80.lib", T + "/motor.rel", T + "/juego.rel"]; s = enlaza("j", *q); fin = INI + s["l__CODE"]
    print(tam, "AY", n, "programa", s["l__CODE"], "variables", s["l__DATA"], "libre", 65536 - fin - s["l__DATA"]); assert fin + s["l__DATA"] <= 65536, "no cabe"
    s = enlaza("j", "-b _DATA = 0x%04X" % fin, *q); assert s["l__CODE"] == fin - INI and not s.get("l__INITIALIZED"); assert s["_repon"] < 0xC000, "lo que toca la paginacion tiene que estar debajo de C000"; im = lee(T + "/j.ihx"); prog = bytes(im[INI:fin])
    b = basic(); scr = pantallas.scr(*pantallas.carga())
    tap = cabecera(0, "RONINGASA", len(b), 10, len(b)) + bloque(255, b) + cabecera(3, "portada", 6912, 16384, 32768) + bloque(255, scr) + cabecera(3, "ronin", len(prog), INI, 32768) + bloque(255, prog) + bloque(255, ay)
    open(sal, "wb").write(tap); open(sal + ".rst", "w").write(open(T + "/juego.rst").read() if os.path.exists(T + "/juego.rst") else ""); open(sal + ".map", "w").write(open(T + "/j.map").read()); pickle.dump((s, bytes(im), (ay, sy), scr), open(sal + ".img", "wb")); print("cinta", len(tap), "bytes")
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")])
