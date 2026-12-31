"""Compila El Roningasa Ronin para el Enterprise 128. Uso: python3 build.py CARPETA [-DNIVEL0=3 ...] [cinta]
Con cinta, el cargador es otro (busca RONIN.DAT en la cinta) y sale ademas ronin_enterprise.wav.
Deja RONIN.COM y un disquete de 720 K que arranca solo. Hace falta sdcc, gcc, Python 3 con pillow y numpy."""
import hashlib, os, pickle, re, struct, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import genera, disco, cinta
ARR = "fila va compila inicia".split()
ABAJO = "main hoja ponmenu opciones menu agua aviso banda grande marco entrada".split()
def sh(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k); assert r.returncode == 0, r.stdout + r.stderr
    if "warning" in r.stderr: print(r.stderr[:1500])
    return r.stdout
def simbolos(mapa): return {m[2]: int(m[1], 16) for m in re.finditer(r"([0-9A-F]{8})  (\S+)", open(mapa).read())}
def datos():
    F = [os.path.join(AQ, f) for f in ("genera.py", "graficos.py", "paisajes.py", "../../cpc/src/graficos.py", "../../cpc/src/sonido.py", "../../cpc/src/musica.py", "../../cpc/src/pantalla.py")]
    c = os.path.join(tempfile.gettempdir(), "ronin_ep_%s.pickle" % hashlib.sha1(b"".join(open(f, "rb").read() for f in F)).hexdigest()); N = [os.path.join(AQ, f) for f in ("datos.inc", "datos.h", "negro.inc")]
    if not os.path.exists(c): r = genera.todo(); pickle.dump((r, [open(n).read() for n in N]), open(c, "wb"))
    r, t = pickle.load(open(c, "rb"))
    for n, x in zip(N, t):
        if not os.path.exists(n) or open(n).read() != x: open(n, "w").write(x)
    return r
def ihx(f, m):
    for l in open(f):
        n, q, t = int(l[1:3], 16), int(l[3:7], 16), int(l[7:9], 16)
        if t == 0: m[q:q + n] = bytes.fromhex(l[9:9 + 2 * n])
def solo_arranque(rst):
    """lo que cae en el trozo del arranque lo pisa luego la pantalla: fuera de ahi nadie puede usarlo"""
    area = f = ""; den = {}; usa = []
    for l in rst.split("\n"):
        m = re.search(r"\.area\s+(\w+)", l); area = m[1] if m else area; m = re.search(r";\s*Function (\w+)", l); f = m[1] if m else f
        l = l.split(";")[0]; m = re.search(r"\s\d+ (_\w+)::?\s*$", l)
        if m: den[m[1]] = area
        elif not re.search(r"\.(area|globl)", l): usa += [(x, area, f) for x in re.findall(r"\b_\w+", l)]
    arr = {k for k, a in den.items() if a == "_ARR"}; assert "_compila" in arr, "no encuentro el arranque"; mal = sorted({(x, g) for x, a, g in usa if x in arr and a != "_ARR" and g != "main"}); assert not mal, "del arranque y usados despues: %s" % mal
def compila(car, defs=(), cas=False):
    mus, ff, fd = datos(); T = tempfile.mkdtemp(); os.makedirs(car, exist_ok=True)
    sh("sdasz80", "-plosgff", T + "/motor.rel", AQ + "/motor.s"); sh("sdcc", "-mz80", "--opt-code-speed", "--max-allocs-per-node", "3000", "--fomit-frame-pointer", *defs, "-S", "-o", T + "/j.asm", AQ + "/juego.c")
    lib = next(l.strip() for l in sh("sdcc", "-mz80", "--print-search-dirs").split("libdir:")[1].split("\n") if os.path.exists(l.strip() + "/z80.lib"))
    def enlaza(bajoc, data):
        open(T + "/j.lk", "w").write("\n".join(["-mjxui", "-i " + T + "/j.ihx", "-b _BAJO = 0x0100", "-b _BAJOC = 0x%04X" % bajoc, "-b _CODE = 0x4000", "-b _ARR = 0x8000", "-b _DATA = 0x%04X" % data, "-k " + lib, "-l z80.lib", T + "/motor.rel", T + "/j.rel", "", "-e", ""]))
        r = subprocess.run(["sdldz80", "-nf", T + "/j.lk"], capture_output=True, text=True); assert r.returncode == 0 and "Undefined" not in r.stdout + r.stderr, r.stdout + r.stderr
        return simbolos(T + "/j.map")
    a = open(T + "/j.asm").read().split("\n")
    for cuantas in range(len(ABAJO) + 1):
        o = ["\t.area _BAJOC", "\t.area _CODE"]
        for x in a:
            m = re.match(r";\s*Function (\w+)", x)
            if m: o.append("\t.area " + ("_ARR" if m[1] in ARR else "_BAJOC" if m[1] in ABAJO[:cuantas] else "_CODE"))
            o.append(x)
        open(T + "/j.s", "w").write("\n".join(o)); sh("sdasz80", "-plosgff", T + "/j.rel", T + "/j.s"); s = enlaza(0x2000, 0x3000)
        if s["l__CODE"] <= 16384: break
    b = 0x100 + s["l__BAJO"]; d = (b + s.get("l__BAJOC", 0) + 255) & ~255; s = enlaza(b, d); fin = d + s["l__DATA"]; cod = s["l__CODE"]
    assert not s.get("l__INITIALIZED"), "hay variables con valor inicial: aqui empiezan todas a cero"
    print("arranque %d, abajo %d + %d (%d funciones), datos %d, libre para la pila %d; arriba %d de 16384" % (s["l__ARR"], s["l__BAJO"], s.get("l__BAJOC", 0), cuantas, s["l__DATA"], 0x4000 - fin, cod)); assert fin < 0x3E00 and cod <= 16384 and s["_masc"] & 255 == 0, "no cabe"
    m = bytearray(65536); ihx(T + "/j.ihx", m)
    # el .com: el cargador y los trozos comprimidos
    tro = [(bytes(m[0x100:d]), 0xC100, 1), (bytes(m[0x4000:0x4000 + cod]), 0xC000, 0xFC), (mus, genera.MUS, 0xFE), (ff, 0xC000, 0xFF), (fd, 0x10000 - 2524, 0xFD), (bytes(m[0x8000:0x8000 + s["l__ARR"]]), 0xC000, 0xFC)]; pk = [genera.lz(x) for x, _, _ in tro]
    def carga(dirs):
        F = genera.fina(); open(T + "/fuente.inc", "w").write(genera.db(F) + "\n"); todo = b"".join(pk); nl = "\t.db 1\n"; te = lambda t: "\t.db " + ",".join(str(ord(z)) for z in t) + "\n"; num = lambda *e: "".join("\t.db 2\n\t.dw %s\n" % x for x in e)
        open(T + "/texto.inc", "w").write(nl + te(" NO HE PODIDO LEER RONIN.DAT") + nl + nl + (te(" REBOBINA LA CINTA, CAMBIA EL VOLUMEN") + nl + te(" Y PRUEBA OTRA VEZ") if cas else te(" TIENE QUE ESTAR EN EL MISMO DISCO") + nl + te(" QUE RONIN.COM")) + nl + nl + te(" ") + num("sa") + te(" ") + num("sb") + te(" ") + num("sc") + te(" ") + num("sd") + te("  ") + num("err", "err+1", "err+2") + te("  ") + num("res+1", "res") + te(" %04X" % genera.suma(todo)) + "\t.db 0\n")
        L = [genera.lpb(190, 0x1E, 11, 53, 0x4000, (0, 255))] + genera.cola(122); open(T + "/lineas.inc", "w").write(genera.db(b"".join(L), 16) + "\n"); open(T + "/cte.inc", "w").write("CINTA = %d\nCARGA0 = %d\nCARGAN = %d\nCARGAS = %d\nDATOS1 = 0x4000\nDATOS2 = %d\n" % (cas, dirs[0], len(todo), genera.suma(todo), max(1, dirs[0] + len(todo) - 0x8000) & 0xFFFF))
        open(T + "/lista.inc", "w").write("".join(("\t.db 0,0,0,0,0\n" if k == 5 else "") + "\t.dw %d,%d\n\t.db %d\n" % (a, d, s) for k, (a, (_, d, s)) in enumerate(zip(dirs, tro)))); q = subprocess.run(["sdasz80", "-plosgff", "-I" + T, "-I" + AQ, T + "/c.rel", AQ + "/carga.s"], capture_output=True, text=True, cwd=T); assert q.returncode == 0, q.stdout + q.stderr
        sh("sdasz80", "-plosgff", "-I" + T, "-I" + AQ, T + "/c.rel", AQ + "/carga.s", cwd=T); open(car + "/carga.lst", "w").write(open(T + "/c.lst").read()); sh("sdldz80", "-nmjxi", T + "/c.ihx", T + "/c.rel"); x = bytearray(65536); ihx(T + "/c.ihx", x); n = max(i for i, v in enumerate(x) if v) + 1; return bytes(x[0x100:n + 8]).ljust(0, b"\0")
    # la lista no cambia de largo: primero con direcciones altas para medir
    n = 0x100 + len(carga([0xFFFF] * 6)); dirs = []; p = n + 16
    for x in pk: dirs.append(p); p += len(x)
    c = carga(dirs).ljust(n + 16 - 0x100, b"\0"); assert len(c) == n + 16 - 0x100
    com = c + b"".join(pk); assert 0x7F00 < len(com) <= 48896; dat = com[0x3F00:]; com = b"\0\5" + struct.pack("<H", 0x3F00) + bytes(12) + com[:0x3F00]; print("RONIN.COM %d + RONIN.DAT %d, de 48896 (%s)" % (len(com), len(dat), " ".join(str(len(x)) for x in pk)))
    open(car + "/RONIN.COM", "wb").write(com); open(car + "/RONIN.DAT", "wb").write(dat)
    if cas: print("cinta: %d segundos" % cinta.wav(car + "/ronin_enterprise.wav", [("RONIN.COM", com), ("RONIN.DAT", dat)]))
    f = [("RONIN.COM", com), ("RONIN.DAT", dat), ("EXDOS.INI", b"LOAD RONIN.COM\r\n")]; D = disco.fat12(f); assert disco.lee(D) == dict(f); open(car + "/ronin_enterprise.img", "wb").write(D)
    pickle.dump((s, bytes(m), dict(mus=mus, ff=ff, fd=fd, dirs=dirs, pk=pk, com=com, dat=dat, cte=open(T + "/cte.inc").read(), trozos=[(a, c) for a, _, c in tro])), open(car + "/ronin.pick", "wb")); open(car + "/ronin.rst", "w").write(open(T + "/j.rst").read()); solo_arranque(open(T + "/j.rst").read()); open(car + "/ronin.map", "w").write(open(T + "/j.map").read())
if __name__ == "__main__": compila(sys.argv[1], [x for x in sys.argv[2:] if x.startswith("-D")], "cinta" in sys.argv[2:])
