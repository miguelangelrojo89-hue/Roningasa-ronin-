"""Compila El Roningasa Ronin para el Amstrad CPC 6128. Uso: python3 build.py salida.dsk [-DAUTO=0 -DNIVEL0=3 ...]
Hace falta sdcc, Python 3 con pillow y numpy."""
import os, pickle, re, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import disco, genera, pantalla
# funciones de juego.c que van a la memoria de abajo, porque en 4000-7FFF no cabe todo
ABAJO = "menu hoja barra marcador mensaje aviso entrada marco grande trazo inicia num centro txt bossTick bossDamage bossFire load teclas truco casilla bal poneFondo pantalla caja".split()
def sh(*a, **k): return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout
def simbolos(mapa): return {m[2]: int(m[1], 16) for m in re.finditer(r"([0-9A-F]{8})  (\S+)", open(mapa).read())}
def datos():
    import hashlib
    k = hashlib.sha1(b"".join(open(os.path.join(AQ, f), "rb").read() for f in ("genera.py", "graficos.py", "pantalla.py", "sonido.py", "musica.py", "../../src/juego/data.h", "../../src/juego/boss_art.py"))).hexdigest()
    c = os.path.join(tempfile.gettempdir(), "ronin_cpc_%s.pickle" % k)
    if not os.path.exists(c) or not os.path.exists(AQ + "/datos.h"):
        r = genera.todo(0x0103); r = (r, pantalla.carga(), open(AQ + "/datos.inc").read(), open(AQ + "/datos.h").read()); pickle.dump(r, open(c + ".tmp%d" % os.getpid(), "wb")); os.replace(c + ".tmp%d" % os.getpid(), c)
    r = pickle.load(open(c, "rb"))
    for n, t in (("datos.inc", r[2]), ("datos.h", r[3])):
        if open(os.path.join(AQ, n)).read() != t: open(os.path.join(AQ, n), "w").write(t)
    return r[0], r[1]
def compila(sal, defs=(), rapido=False):
    (ban, *_), carga = datos(); T = tempfile.mkdtemp()
    sh("sdasz80", "-plosgff", T + "/motor.rel", "motor.s", cwd=AQ)
    sh("sdcc", "-mz80", "--std-c11", "--opt-code-speed", "--max-allocs-per-node", "500" if rapido else "3000", *defs, "-S", "juego.c", "-o", T + "/j.asm", cwd=AQ)
    lib = [l for l in sh("sdcc", "-mz80", "--print-search-dirs").split("\n") if l.startswith("/") and os.path.exists(l + "/z80.lib")]
    def enlaza(bajoc, data):
        open(T + "/j.lk", "w").write("\n".join(["-mjxui", "-i " + T + "/j.ihx", "-b _BAJO = 0x0100", "-b _BAJOC = 0x%04X" % bajoc, "-b _CODE = 0x4000", "-b _DATA = 0x%04X" % data, "-k " + lib[-1], "-l z80.lib", T + "/motor.rel", T + "/j.rel", "", "-e", ""]))
        r = subprocess.run(["sdldz80", "-nf", T + "/j.lk"], capture_output=True, text=True); assert r.returncode == 0 and "Undefined" not in r.stdout + r.stderr, r.stdout + r.stderr
        return simbolos(T + "/j.map")
    a = open(T + "/j.asm").read().split("\n")
    for cuantas in range(1, len(ABAJO) + 1):         # baja solo las funciones que haga falta para que el resto quepa arriba
        o = []
        for x in a:                                  # cada funcion empieza con un comentario "; Function nombre"
            m = re.match(r";\s*Function (\w+)", x)
            if m: o.append("\t.area " + ("_BAJOC" if m[1] in ABAJO[:cuantas] else "_CODE"))
            o.append(x)
        open(T + "/j.s", "w").write("\n".join(o)); sh("sdasz80", "-plosgff", T + "/j.rel", T + "/j.s")
        s = enlaza(0x1000, 0x3000)
        if s["l__CODE"] <= 16384: break
    b = 0x100 + s["l__BAJO"]; d = b + s["l__BAJOC"]; s = enlaza(b, d); fin = d + s["l__DATA"]; cod = s["l__CODE"]
    assert not s.get("l__INITIALIZED"), "hay variables con valor inicial: aqui empiezan todas a cero"
    print("abajo %d + %d, datos %d, libre para la pila %d; arriba %d de 16384" % (s["l__BAJO"], s["l__BAJOC"], s["l__DATA"], 0x4000 - fin, cod))
    assert fin < 0x3E80 and cod <= 16384, "no cabe"
    m = bytearray(65536)
    for l in open(T + "/j.ihx"):
        n, q, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
        if t == 0: m[q:q + n] = bytes.fromhex(l[9:9 + 2 * n])
    bajo = bytes(m[0x100:d]); arriba = bytes(m[0x4000:0x4000 + cod])
    # arranque en 8000: apaga interrupciones, baja el codigo a su sitio y salta a el
    w = lambda v: bytes([v & 255, v >> 8]); n = 24
    mueve = (b"\xf3\x01\x8c\x7f\xed\x49\x0e\xc0\xed\x49\x21" + w(0x8000 + n) + b"\x11\x00\x01\x01" + w(len(bajo)) + b"\xed\xb0\xc3\x00\x01").ljust(n, b"\0"); assert len(mueve) == n and n + len(bajo) < 0x2500, len(bajo)   # por encima de A500 manda el BASIC
    idx, tin = carga; scr = bytearray(16384)
    for y in range(200):
        for x in range(80): scr[(y & 7) * 2048 + (y >> 3) * 80 + x] = genera.dos(int(idx[y][2 * x]), int(idx[y][2 * x + 1]))
    bas = "\r\n".join(["10 MEMORY &3FFF:MODE 0:BORDER 0:FOR i=0 TO 15:READ c:INK i,c:NEXT", "20 DATA " + ",".join(map(str, tin)), '30 LOAD"RONIN.SCR",&C000', '40 FOR i=1 TO 3:READ b:OUT &7F00,&C0+b:LOAD"RONIN"+CHR$(48+b)+".BIN",&4000:NEXT:DATA 4,5,7', '50 OUT &7F00,&C0:LOAD"RONIN1.BIN",&4000:LOAD"RONIN0.BIN",&8000:CALL &8000', ""]).encode()
    f = [("DISC.BAS", bas), ("RONIN.SCR", disco.cabecera("RONIN.SCR", bytes(scr), 0xC000, 0))]
    f += [("RONIN%d.BIN" % b, disco.cabecera("RONIN%d.BIN" % b, bytes(ban[b]), 0x4000, 0)) for b in (4, 5, 7)]
    f += [("RONIN1.BIN", disco.cabecera("RONIN1.BIN", arriba, 0x4000, 0)), ("RONIN0.BIN", disco.cabecera("RONIN0.BIN", mueve + bajo, 0x8000, 0x8000))]
    D = disco.dsk(f); v = disco.lee(D); assert all(v[n][:len(d)] == d for n, d in f), "el disco no se lee igual"
    open(sal, "wb").write(D); open(sal + ".rst", "w").write(open(T + "/j.rst").read()); open(sal + ".map", "w").write(open(T + "/j.map").read()); print("disco %s: %d K ocupados" % (sal, sum((len(d) + 1023) // 1024 for _, d in f))); pickle.dump((s, bytes(m), {k: bytes(v) for k, v in ban.items()}), open(sal + ".img", "wb"))
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")], "rapido" in sys.argv)
