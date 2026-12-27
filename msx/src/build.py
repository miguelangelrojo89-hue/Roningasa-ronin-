"""Compila El Roningasa Ronin para MSX. Uso: python3 build.py salida.rom [-DNIVEL0=3 ...]
Hace falta sdcc, Python 3 con pillow y numpy. La salida es un cartucho de 32 K (4000-BFFF); en la RAM, la musica va en C002 y detras las variables."""
import os, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import genera
def sh(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k); assert r.returncode == 0, r.stdout + r.stderr; return r.stdout
def simbolos(mapa): return {m[2]: int(m[1], 16) for m in re.finditer(r"([0-9A-F]{8})  (\S+)", open(mapa).read()) if int(m[1], 16) or "INITIA" not in m[2]}
def lee(ihx):
    m = bytearray(b"\xff" * 65536); tope = 0
    for l in open(ihx):
        n, q, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
        if t == 0: m[q:q + n] = bytes.fromhex(l[9:9 + 2 * n]); tope = max(tope, q + n)
    return m, tope
def compila(sal, defs=()):
    T = tempfile.mkdtemp(); lib = [l for l in sh("sdcc", "-mz80", "--print-search-dirs").split("\n") if l.startswith("/") and os.path.exists(l + "/z80.lib")][-1]
    def enlaza(nom, *l):
        open(T + "/%s.lk" % nom, "w").write("\n".join(["-mjxu", "-i %s/%s.ihx" % (T, nom), *l, "", "-e", ""])); r = subprocess.run(["sdldz80", "-nf", T + "/%s.lk" % nom], capture_output=True, text=True); assert r.returncode == 0 and "Undefined" not in r.stdout + r.stderr, r.stdout + r.stderr
        return simbolos(T + "/%s.map" % nom)
    base = 0xC267
    for _ in range(2):                         # los datos del AY van justo detras de su programa
        genera.ay(base); sh("sdasz80", "-plosgff", "-I" + AQ, T + "/ay.rel", "ay.s", cwd=AQ); sy = enlaza("ay", "-b _CODE = 0xC002", T + "/ay.rel")
        if sy["findatos"] == base: break
        base = sy["findatos"]
    else: assert 0
    n = sy["l__CODE"]; tam, n = genera.todo(bytes(lee(T + "/ay.ihx")[0][0xC002:0xC002 + n]))
    sh("sdasz80", "-plosgff", "-I" + AQ, T + "/motor.rel", "motor.s", cwd=AQ)
    sh("sdcc", "-mz80", "--std-c11", "--opt-code-size", "--max-allocs-per-node", os.environ.get("ALLOCS", "20000"), *defs, "-c", "juego.c", "-o", T + "/juego.rel", cwd=AQ)
    s = enlaza("j", "-b _CODE = 0x4000", "-b _DATA = 0x%04X" % (0xC002 + n), "-k " + lib, "-l z80.lib", T + "/motor.rel", T + "/juego.rel"); m, tope = lee(T + "/j.ihx"); tope = 0x4000 + s["l__CODE"]; fin = 0xC002 + n + s["l__DATA"]
    print(tam, "suma", sum(tam.values()), "| programa", tope - 0x4000 - sum(tam.values()), "| cartucho libre", 0xC000 - tope, "| musica y dibujos en RAM", n, "variables", s["l__DATA"], "pila", 0xF380 - fin)
    assert not s.get("l__INITIA") and not s.get("l__GSINIT") and fin <= 0xF300; assert tope <= 0xC000, "no cabe"
    open(sal, "wb").write(m[0x4000:0xC000]); open(sal + ".map", "w").write(open(T + "/j.map").read()); open(sal + ".rst", "w").write(open(T + "/juego.rst").read() if os.path.exists(T + "/juego.rst") else "")
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")])
