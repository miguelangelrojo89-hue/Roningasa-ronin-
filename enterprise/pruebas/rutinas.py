"""Prueba las rutinas de motor.s y carga.s en el simulador de Z80 de sdcc (sz80), cada una contra lo que deberia salir.
Uso: rutinas.py CARPETA d|f|m|s|r PC (r necesita el programa de pc.py)   (la carpeta donde build.py dejo RONIN.COM)"""
import importlib.util, os, pickle, random, re, struct, subprocess, sys
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import build, genera, graficos as G
S, IMG, X = pickle.load(open(sys.argv[1] + "/ronin.pick", "rb")); T = sys.argv[1]; w = lambda v: bytes([v & 255, v >> 8 & 255])
def ihx(n, m):
    with open(n, "w") as f:
        for a in range(0, 65536, 32): d = bytes([32, a >> 8, a & 255, 0]) + m[a:a + 32]; f.write(":" + d.hex().upper() + "%02X\n" % (-sum(d) & 255))
        f.write(":00000001FF\n")
def sim(k, m, pc, fin, extra=("",), pasos=("",)):
    """corre desde pc hasta fin tantas veces como pasos; devuelve lo que se vuelca en cada una"""
    f = "%s/%s.ihx" % (T, k); ihx(f, m); g = "set error stack off\nfile \"%s\"\nbreak 0x%x\npc 0x%x\n" % (f, fin, pc) + "\n".join(extra) + "\n" + "".join("run\nstate\n%s\n" % p for p in pasos) + "quit\n"
    o = subprocess.run(["sz80", "-tZ80"], input=g, capture_output=True, text=True, timeout=100).stdout; q = o.split("Simulation started")[1:]; assert len(q) == len(pasos), o[-1500:]
    for x in q: assert "Stop at 0x%06x" % fin in x, x[:1500]
    return q
def vuelca(o):
    r = {}
    for x in re.finditer(r"0x([0-9a-f]{4,6}) ((?:[0-9a-f]{2} ){1,32})", o, re.M):
        for i, v in enumerate(bytes.fromhex(x[2].replace(" ", ""))): r[int(x[1], 16) + i] = v
    return r
ex = lambda c: (128 if c & 1 else 0) | (32 if c & 4 else 0) | (8 if c & 2 else 0) | (2 if c & 8 else 0)
TODO = "dump /h rom 0 0xffff 32"
class M:
    def __init__(s):
        s.m = bytearray(IMG); s.c = bytearray(b"\x31\xf0\x3f"); s.m[0x8000:] = bytes(0x8000); s.m[0x103:0x106] = b"\xF9\xFA\xF8"
        for y in range(165): s.p16(S["_tr0"] + 2 * y, 0x8000 + 84 * y)
        for i in range(256): s.m[S["_masc"] + i] = (0 if i & 0xAA else 0xAA) | (0 if i & 0x55 else 0x55)
        for c in range(3): s.m[S["_tics"] - 0 + s.ch() + 20 * c + 8 - S["_tics"]] = c; s.m[s.ch() + 20 * c + 16] = c
    def ch(s): return S["_tabla"] + 1
    def p16(s, a, v): s.m[a:a + 2] = w(v)
    def pon8(s, n, v): s.c += b"\x3e" + bytes([v]) + b"\x32" + w(S[n])
    def pon16(s, n, v): s.c += b"\x21" + w(v) + b"\x22" + w(S[n])
    def llama(s, n, a=None):
        if a is not None: s.c += b"\x3e" + bytes([a])
        s.c += b"\xcd" + w(S[n])
    def corre(s, k, org=0x3C00):
        assert S["_lis0"] < 0x3B00 or org != 0x3C00; s.m[org:org + len(s.c) + 1] = bytes(s.c) + b"\x76"; o = sim(k, s.m, org, org + len(s.c), pasos=(TODO,))[0]; r = vuelca(o); assert len(r) == 65536, len(r)
        s.t = int(re.search(r"Simulated (\d+) ticks", o)[1]); s.r = bytes(r[i] for i in range(65536)); return s.r
def iguales(q, a, b):
    d = [i for i in range(len(b)) if a[i] != b[i]]
    if d: print("DISTINTO", q, len(d), "primero", hex(d[0]), a[d[0]], b[d[0]])
    return not d
def hojas():
    o = []
    for k, s, c in G.dibujos(): s = [[max(0, int(v)) for v in r] for r in s]; o += [(k, s, c)] + ([(k, [r[::-1] for r in s], c)] if c != 3 else [])
    return o
def dibujos():
    """el Z80 compila los dibujos al arrancar; luego se pinta cada uno sobre un fondo al azar, y se borra"""
    m = bytearray(IMG); m[0x103:0x106] = b"\xF9\xFA\xF8"; ini = simb("_compila"); m[0x3D00:0x3D07] = b"\x31\xf0\x3f\xcd" + w(ini) + b"\x76"; o = sim("compila", m, 0x3D00, 0x3D06, pasos=(TODO,))[0]; r = vuelca(o); r = bytes(r[i] for i in range(65536)); t = int(re.search(r"Simulated (\d+) ticks", o)[1])
    tsp = r[S["_TSP"]:S["_TSP"] + 320]; cod = r[0xC000:]; print("compilar los dibujos: %.2f segundos, %d bytes" % (t / 4e6, max(i for i in range(16384) if cod[i]) + 1)); H = hojas(); random.seed(4); bien = n = tp = tb = 0; caro = {}
    for q in range(0, len(H), 5):
        L = H[q:q + 5]; z = M(); z.m[0x4000:0x8000] = cod; z.m[S["_TSP"]:S["_TSP"] + 320] = tsp; f = bytes(random.randrange(256) for _ in range(16384)); z.m[0x8000:0xC000] = z.m[0xC000:] = f; esp = bytearray(f); LI = 0x3F00 - 256
        z.pon16("_lis", LI); z.pon16("_lis0", LI); som = ex(11); z.pon8("_sombi", som); z.pon8("_sombd", som >> 1); z.pon8("_sombr", som | som >> 1); org = 0x3800 if S["_tr0"] + 650 < 0x3800 else 0x3A80
        for j, (k, s, c) in enumerate(L):
            for v in range(2):
                x = (0, 30, 60, 90, 120)[j] + random.randrange(5) * 2 + v; y = 10 + 70 * v + random.randrange(20); x &= ~1 if c == 2 or c == 3 and len(s[0]) == 10 else ~0; z.pon8("_px", x); z.pon8("_py", y); z.llama("_pon", q + j)
                for b, l in enumerate(s):
                    for a, p in enumerate(l):
                        if p: e = 11 if c == 1 and p == 13 else p; i = (y + b) * 84 + (x + a) // 2; esp[i] = esp[i] & 0xAA | ex(e) >> 1 if x + a & 1 else esp[i] & 0x55 | ex(e)
        z.c += b"\xc3" + w(0xFF00); z.c = z.c[:-3]; r = z.corre("pon%d" % q, org); n += 2; bien += iguales("dibujos %d" % q, r[0x8000:0xC000], esp); tp += z.t; lis = r[S["_lis"]] | r[S["_lis"] + 1] << 8; assert lis == LI + 8 * len(L), hex(lis)
        q2 = M(); q2.m = bytearray(r); q2.pon16("_lis1", lis); q2.llama("_borra"); r = q2.corre("bor%d" % q, org); bien += iguales("borrado %d" % q, r[0x8000:0xC000], f); tb += q2.t
    print("dibujos y borrados: %d de %d bien; pintar %d T, borrar %d T de media" % (bien, n, tp // (2 * len(H)), tb // (2 * len(H))))
def simb(n):
    """direccion de una funcion de C, que no sale en el mapa"""
    t = open(T + "/ronin.rst").read(); return int(re.search(r"([0-9A-F]{6})\s+\d+ %s:" % n, t)[1], 16)
def fondo():
    random.seed(5); f = bytes(random.randrange(256) for _ in range(16384)); z = M(); z.m[0xC000:] = f; esp = bytearray(f); B = [genera.crudo(b) for b in genera.baldosas()]; org = 0x4000
    for y in range(15):
        for x in range(28):
            k = random.randrange(len(B)); z.pon16("_cs", S["_BALD"] + 33 * k); z.pon16("_cd", 0xC000 + 924 * y + 3 * x); z.llama("_baldosa")
            for j in range(11):
                for i in range(3): v = B[k][3 * j + i]; a = 924 * y + 84 * j + 3 * x + i; esp[a] = esp[a] & ((0 if v & 0xAA else 0xAA) | (0 if v & 0x55 else 0x55)) | v
    r = z.corre("bal", org); print("baldosas", iguales("baldosas", r[0xC000:], esp), "%d T cada una" % (z.t // 420))
    z = M(); z.m[0xC000:] = f; [z.pon16(a, b) for a, b in (("_cs", 0xC000), ("_cd", 0x8000), ("_cl", 13860))]; z.llama("_copia"); r = z.corre("cop", org); print("copia", iguales("copia", r[0x8000:0xC000], f[:13860] + bytes(16384 - 13860)), z.t, "T")
    z = M(); esp = bytearray(16384)
    for a, n, v in ((0, 13860, 7), (13860, 2520, 0xF0), (100, 1, 9), (200, 5, 0xFF)): z.pon16("_cd", 0x8000 + a); z.pon16("_cl", n); z.pon8("_rv", v); z.llama("_relle"); esp[a:a + n] = bytes([v]) * n
    r = z.corre("rel", org); print("relleno", iguales("relleno", r[0x8000:0xC000], esp))
    z = M(); fi = genera.fina(); esp = bytearray(16384)
    for t, m in enumerate((0xF0, 0x0F, 0xFF)):
        z.pon16("_cd", 0x8000 + 84 * 9 * t); z.pon8("_lt", m)
        for k in range(42):
            z.llama("_letra", 32 + k + 22 * (t == 1)); g = fi[8 * (k + 22 * (t == 1)):][:8]
            for j in range(8): e = lambda v: (v | v << 4) & m; a = 84 * (9 * t + j) + 2 * k; esp[a] = e(g[j] >> 4); esp[a + 1] = e(g[j] & 15)
    r = z.corre("let", org); print("letras", iguales("letras", r[0x8000:0xC000], esp))
    h = open(AQ + "/../src/datos.h").read(); L = [(int(a), int(b)) for a, b in re.findall(r"\{(\d+),(25[35])\}", h)]; bien = n = 0
    for a, b in L:
        src = (X["ff"], 0xC000) if b == 255 else (X["fd"], 0x10000 - 2524)
        try: o = genera.CG.deslz(src[0][a - src[1]:])
        except Exception: continue
        if len(o) % 84 or len(o) < 5000: continue
        z = M(); z.m[src[1]:src[1] + len(src[0])] = src[0]; z.pon16("_cs", a); z.pon16("_cd", 0x8000); z.llama("_deslz"); r = z.corre("lz", org); n += 1; bien += iguales("lz", r[0x8000:0x8000 + len(o)], o)
    print("pantallas: %d de %d bien" % (bien, n)); assert n == 9
def musica():
    """los registros del Dave, cambio a cambio, contra las notas y volumenes que da el sonido.py del Amstrad"""
    e = importlib.util.spec_from_file_location("son", AQ + "/../../cpc/src/sonido.py"); sys.path.insert(0, AQ + "/../../cpc/src"); so = importlib.util.module_from_spec(e); e.loader.exec_module(so)
    VOL = [0, 1, 1, 1, 2, 2, 3, 4, 6, 8, 11, 16, 22, 32, 45, 63]; PAN = [(0, 2), (0, 0), (2, 0)]; from concurrent.futures import ThreadPoolExecutor
    def saca(k, pre, n, ef={}):
        z = M(); z.m[genera.MUS:genera.MUS + len(X["mus"])] = X["mus"]; z.m[0x3C00:0x3C00 + len(z.c)] = z.c; p = 0x3C00 + len(z.c)
        for c in pre: z.m[p:p + len(c)] = c; p += len(c)
        bu = p; z.m[p:p + 10] = b"\xcd" + w(S["_musica"]) + b"\x00\x00\x00\x00\x18\xf7\x00"; fin = p + 3; ent = p + 4; o = []
        q = sim(k, z.m, 0x3C00, fin, pasos=["dump /h outputs 0xa0 0xaf 16"] * n) ; return [vuelca(x) for x in q], [int(re.search(r"Simulated (\d+) ticks", x)[1]) for x in q]
    def cmp(R, F, pan):
        mal = 0; peor = 0
        for i, (q, f) in enumerate(zip(R, F)):
            for c, (p, v, to, r) in enumerate(f):
                iz, de = [VOL[max(0, v - a)] for a in pan(c)]; reg = q[0xA0 + 2 * c] | q[0xA1 + 2 * c] << 8; vi, vd = q[0xA8 + c], q[0xAC + c]
                if r is not None and v and r >= 10: ok = (vi, vd) == (iz, de) and reg == 0x3000 | min(4095, 4 * r - 1)
                elif not to: ok = (vi, vd) == (0, 0) and (r is None or not v or q[0xAB] >= iz)
                else:
                    ok = (vi, vd) == (iz, de)
                    if v and ok: d = abs((reg + 1) / min(4096, 2 * p) - 1); peor = max(peor, d); ok = reg < 4096 and d < 0.06 + 1 / (2 * p)              # los deslizamientos redondean distinto a mitad de camino
                if not ok:
                    mal += 1
                    if mal < 4: print("  cambio", i, "voz", c, (p, v, to, r), hex(reg), vi, vd, q[0xA6], q[0xAB])
        return "%d fallos, desafino como mucho %.2f%%" % (mal, 100 * peor)
    def tema(t):
        nom, F = so.fotos_tema(t - 1, 2); n = min(1500, len(F)); R, tt = saca("mus%d" % t, [b"\x3e" + bytes([t]) + b"\xcd" + w(S["_pontema"])], n); pickle.dump(R, open(T + "/tema%d.pick" % t, "wb")); return "%s: %d cambios, %s, %d T de media" % (nom, n, cmp(R, F[:n], lambda c: PAN[c]), tt[-1] // n if tt[-1] > tt[0] * 9 else sum(tt) // n)
    def efecto(k): F = so.fotos_efecto(k); R, _ = saca("efe%d" % k, [b"\x3e\x06\x32" + w(S["_pans"]) + b"\x3e" + bytes([k]) + b"\xcd" + w(S["_sonido"])], len(F)); pickle.dump(R, open(T + "/efe%d.pick" % k, "wb")); return "%s: %s" % (so.EFECTOS[k][0], cmp(R, F, lambda c: (0, 0)))
    with ThreadPoolExecutor(4) as e: [print(x) for x in e.map(tema, range(1, 9))]; [print(x) for x in e.map(efecto, range(len(so.EFECTOS)))]
def sistema():
    """el cargador, trozo a trozo; el arranque; y la interrupcion"""
    com = X["com"][16:] + X["dat"]; assert len(X["com"]) == 0x3F10; m = bytearray(65536); ex = bytes.fromhex("e37e23e3e52a5800772373237223712370232258 00e1af0ef9c9"); m[0x30:0x30 + len(ex)] = ex; m[0x58] = 0x60      # en 0030, un sistema de mentira que apunta lo que se le pide
    m[0x100:0x100 + len(com)] = com; q = open(T + "/carga.lst").read(); et = lambda n: int(re.search(r"([0-9A-F]{6})[^\n]*?\d+ %s:" % re.escape(n), q)[1], 16); fin = et("deslz"); ent = ["set mem inputs 0xb%d 0x%x" % x for x in ((0, 0xF8), (1, 0xF9), (2, 0xFA))]
    o = sim("carga", m, 0x100, 0xC000, ent, (TODO,))[0]; r = vuelca(o); p = vuelca(sim("carga2", m, 0x100, 0xC000, ent, ("dump /h outputs 0x80 0xbf 32",))[0])
    print("cargador: segundos %.1f;" % (int(re.search(r"Simulated (\d+) ticks", o)[1]) / 4e6), "puertos", {hex(k): hex(p[k]) for k in (0xB1, 0xB3, 0x82, 0x83)}); arr = IMG[0x8000:0x8000 + S["l__ARR"]]; print("arranque en su sitio", all(r[0xC000 + i] == arr[i] for i in range(5, len(arr)) if not 0x103 <= i <= 0x105), "segmentos", [hex(r[0xC100 + i]) for i in (3, 4, 5)], "salto", bytes(r[0xC000 + i] for i in range(5)).hex())
    for (d, s), k, t in zip(X["trozos"], X["dirs"], X["pk"]): assert com[k - 0x100:k - 0x100 + len(t)] == t and genera.CG.deslz(t) == d
    print("los %d trozos, bien; el ultimo empieza en %x" % (len(X["pk"]), X["dirs"][5])); assert X["dirs"][5] >= 0x8000
    q6 = sim("trozos", m, 0x100, m.index(b"\xDD\x6E\x00", 0x100), ent, ("dump /h outputs 0xb0 0xb3 4",) * 5) + sim("trozos", m, 0x100, m.index(b"\xDD\x6E\x05", 0x100), ent, ("dump /h outputs 0xb0 0xb3 4",)); va = [vuelca(x)[0xB3] for x in q6]; assert va == [0xFB, 0xFC, 0xFE, 0xFF, 0xFD, 0xFC], [hex(x) for x in va]; print("cada trozo va a su segmento:", [hex(x) for x in va])
    cas = "CINTA = 1" in X["cte"]; r = vuelca(sim("pide", m, 0x100, et("hay"), ent, (TODO,))[0]); a = [bytes(r[0x60 + i * 5 + j] for j in range(5)) for i in range(6)]; assert [x[0] for x in a] == [24, 24, 1, 6, 6, 3] and r[0x58] == 0x7E; n = a[2][1] | a[2][2] << 8; N = b"TAPE:" * cas + b"RONIN.DAT"; assert bytes(m[n:n + len(N) + 1]) == bytes([len(N)]) + N
    if cas:      # la primera vez no se puede abrir: cierra los 256 canales y lo repite
        z = bytearray(m); z[0x30:0x58] = bytes.fromhex("e37e23e3c3c000").ljust(40, b"\0"); f = bytes.fromhex("fe03200c2a5a0023225a00010000afc9 e52a5800772373237223712370232258 00e1fe01200b215c00 7eb72804 35 3e01c9 af0ef9c9".replace(" ", "")); z[0xC0:0xC0 + len(f)] = f; z[0x5C] = 1; assert len(f) <= 0x40
        r2 = vuelca(sim("reabre", z, 0x100, et("hay"), ent, (TODO,))[0]); b = [r2[0x60 + i * 5] for i in range(6)]; assert b == [24, 24, 1, 1, 6, 6] and r2[0x58] == 0x7E and r2[0x5A] | r2[0x5B] << 8 == 257 and not r2[et("err")], (b, r2[0x5A], r2[0x5B]); print("si la cinta esta ocupada, cierra todo y repite")
    assert a[3][1:] == struct.pack("<HH", 0x4000, 0x4000) and a[4][1:] == struct.pack("<HH", 0x8000, len(X["dat"]) - 0x4000); print("al sistema se le pide: 2 trozos, abrir, leer 4000 y 8000, cerrar")
    z = bytearray(m); z[0x9000] ^= 1; sim("mal", z, 0x100, et("informe"), ent); inf = vuelca(sim("mal", z, 0x100, m.index(b"\x18\xFE", et("informe")), ent, (TODO,))[0]); im = Image.new("L", (336, 190)); im.putdata([255 if inf[0xC000 + y * 42 + x // 8] >> (7 - x % 8) & 1 else 0 for y in range(190) for x in range(336)]); im.save(T + "/aviso.png"); print("con un byte cambiado, avisa")
    v = lambda r: [r[et(n)] for n in ("sa", "sb", "sc", "sd")]; hay = et("hay"); entra = lambda *x: ["set mem inputs 0xb%d 0x%x" % (i, y) for i, y in enumerate(x)]      # segun donde haya cargado el sistema
    for pu in ((0xF8, 0xF9, 0xFA), (0xF8, 0xFD, 0xFE), (0xFC, 0xFB, 0xFA), (0xFE, 0xFD, 0xFC), (0x40, 0xFE, 0xF9), (0xF8, 0xF9, 0xFF)):
        r = vuelca(sim("muda", m, 0x100, hay, entra(*pu), (TODO,))[0]); k = v(r); p = vuelca(sim("muda", m, 0x100, hay, entra(*pu), ("dump /h outputs 0xb0 0xb3 4",))[0]); assert len(set(k)) == 4 and max(k) < 0xFC and min(k) >= 0x20 and p[0xB3] == k[3], k
        for i, x in enumerate(pu): assert (k[i] == x) if x < 0xFC else p[0xB0 + i] == k[i], (pu, k, p)
        print("cargado en", [hex(x) for x in pu], "queda en", [hex(x) for x in k])
    m = bytearray(IMG); m[0x103:0x106] = b"\xF9\xFA\xF8"; m[S["s__DATA"]:S["s__DATA"] + S["l__DATA"]] = b"\xAA" * S["l__DATA"]; o = sim("arr", m, 0x100, S["_main"], pasos=(TODO,))[0]; r = vuelca(o); D = S["s__DATA"]; mm = [(0 if i & 0xAA else 0xAA) | (0 if i & 0x55 else 0x55) for i in range(256)]; ch = S["_tabla"] + 1
    resto = [i for i in range(D + 256, D + S["l__DATA"]) if r[i]]; print("arranque: tabla", [r[S["_masc"] + i] for i in range(256)] == mm, "voces", [i - ch for i in resto], "salto", hex(r[0x38]), r[0x39] | r[0x3A] << 8 == S["_isr"])
    z = M(); z.m[S["_pide"]] = 1; z.m[S["_tabla"]] = 0x55; z.m[genera.MUS:genera.MUS + len(X["mus"])] = X["mus"]; z.c += b"\x01\x34\x12\x11\x78\x56\x21\xbc\x9a\xdd\x21\xf0\xde\xfd\x21\x11\x22\x3e\x5a\x37\xcd" + w(S["_isr"]) + b"\xf3\xf5\xc5\xd5\xe5\xdd\xe5\xfd\xe5"; z.m[0x3C00:0x3C00 + len(z.c)] = z.c
    z.m[0x3C00 + len(z.c)] = 0; o, o2 = [sim("isr", z.m, 0x3C00, 0x3C00 + len(z.c), ["set mem inputs 0xb3 0x77", "set mem inputs 0xb5 0xf7", "set mem inputs 0xb6 0xfe"], (q,))[0] for q in (TODO, "dump /h outputs 0x80 0xbf 32")]; r = vuelca(o); p = vuelca(o2)
    print("interrupcion: registros", bytes(r[i] for i in range(0x3FE2, 0x3FF0)).hex(), "tics", r[S["_tics"]], "pide", r[S["_pide"]], "tabla", hex(p[0x82]), "pagina 3", hex(p[0xB3]), "aviso", hex(p[0xB4]), "teclas", {r[S["_tec"] + i] for i in range(10)}, "mando", r[S["_mando"]], "tiempo", re.search(r"Simulated (\d+) ticks", o)[1])
def dire(n):
    return S["_" + n] if "_" + n in S else int(re.search(r"([0-9A-F]{5,6})\s+\d+ _%s::?\s" % n, open(T + "/ronin.rst").read())[1], 16)
def tablas():
    """las dos tablas de lineas, hechas por el codigo del sdcc: tienen que ser gemelas y llevar los colores en su sitio"""
    m = bytearray(IMG); m[0x103:0x106] = b"\xF9\xFA\xF8"; c = b"".join(b"\xCD" + w(dire(n)) for n in ("inicia", "lineas", "marco")); m[0x3C00:0x3C00 + len(c)] = c; r = None
    def corre(m, ini, fin): r = vuelca(sim("tab", m, ini, fin, pasos=(TODO,))[0]); return bytearray(r[i] for i in range(65536))
    m = corre(m, 0x3C00, 0x3C03); R = random.Random(5); cie = bytes(R.randrange(256) for _ in range(165)); tono = bytes(R.randrange(8) for _ in range(15)); q = dire("cie"); m[q:q + 165] = cie; q = dire("tono"); m[q:q + 15] = tono; m[dire("bphase")] = 1; m = corre(m, 0x3C03, 0x3C00 + len(c))
    C = lambda n: int(re.search(r"#define C_%s (\d+)" % n, open(AQ + "/../src/datos.h").read())[1]); A, B = [[bytes(m[0xC000 + b + 16 * i:0xC010 + b + 16 * i]) for i in range(203)] for b in (128, 0xD30)]; fijos = bytes(C(n) for n in ("BLANCO", "AMARI", "NARAN", "PIEL"))
    for y, (a, b) in enumerate(zip(A, B)):
        if y < 165: x = bytes([255, 0x52, 11, 53]), y * 84, bytes([cie[y]]) + fijos + bytes(G.SUELO[tono[y // 11]])
        elif y < 197: n = y - 165; x = bytes([255, 0x32, 11, 53]), 13860 + 84 * (n - 1 if 0 < n < 31 else 0), None
        else: assert a == b; continue
        for t, mas in ((a, 0), (b, 0x4000 if y < 165 else 0)): assert t[:4] == x[0] and t[4] | t[5] << 8 == x[1] + mas and not t[6] | t[7] and (x[2] is None or t[8:] == x[2]), (y, t.hex(" "))
        assert a[8:] == b[8:]
        if y in (165, 196): assert a[8] == C("ROJO")
        elif 168 <= y < 194: assert a[8] == C("NAVY") and a[9] in (C("BLANCO"), C("CLARO"), C("GRIS")), (y, a.hex(" "))
    assert sum(256 - a[0] for a in A) == sum(256 - b[0] for b in B) == 312; print("tablas de lineas: las dos bien, 312 lineas")
def reglas(pc, n, pasos=1500):
    """las reglas, tal como las traduce el sdcc, contra las mismas en el PC: mismas teclas, mismo resultado en cada paso. Sin sonido ni dibujo"""
    o = subprocess.run([pc, "traza", str(n), str(pasos)], capture_output=True, text=True, timeout=60); L = [bytes.fromhex(x) for x in o.stdout.split("\n") if re.fullmatch("[0-9a-f]{16}", x)]; assert len(L) == pasos, o.stderr[-500:]
    m = bytearray(IMG); m[0x103:0x106] = b"\xF9\xFA\xF8"; D = dire
    for f in ("sonido", "pontema", "baldosa"): m[D(f)] = 0xC9
    ld = lambda a: b"\x3A" + w(a); K, LOG = 0x8000, 0x8000 + pasos; m[K:K + pasos] = bytes(x[0] for x in L); P_, E_ = D("p"), D("en"); T_ = re.search(r"typedef struct\{([^}]*)\} En", open(AQ + "/../src/juego.c").read())[1]; te = len(re.findall(r"\b\w+(?=[,;])", T_))
    st = lambda *c: b"".join(c) + b"\x12\x13"                                       # a lo apuntado por DE
    cuerpo = b"\xE1\x7E\x23\xE5\x32" + w(D("k")) + ld(0x3BF0) + b"\xE6\x07\x20\x04\xAF\x32" + w(D("pk")) + ld(0x3BF0) + b"\xB7\x20\x0A\x3E\x01\x32" + w(D("haskey")) + b"\x3E\x05\x32" + w(D("lives")) + b"\xCD" + w(D("tick")) + b"\xAF\x32" + w(D("nuevo")) + b"\xED\x5B\xF2\x3B"
    cuerpo += st(ld(P_)) + st(ld(P_ + 1)) + st(ld(E_ + te) + b"\x87\x87\x87\x87\x47" + ld(E_) + b"\x80") + st(ld(D("score"))) + st(ld(D("rs")) + b"\x47" + ld(D("rs") + 1) + b"\xA8") + st(ld(D("state")) + b"\x87\x87\x87\x87\x87\x47" + ld(D("lvl")) + b"\x80") + st(ld(D("bhp")) + b"\x87\x87\x87\x47" + ld(D("lives")) + b"\x80\x47" + ld(D("bx0")) + b"\x80")
    cuerpo += b"\xED\x53\xF2\x3B\x21\xF0\x3B\x34\x2A\xF4\x3B\x2B\x22\xF4\x3B\x7C\xB5"
    c = b"\xCD" + w(D("inicia")) + b"\x3E" + bytes([n]) + b"\x32" + w(D("lvl")) + b"\x3E\x01\xCD" + w(D("load")) + b"\xAF\x32" + w(D("nuevo")) + b"\x21" + w(K) + b"\xE5"; v = 0x3B00 + len(c); c += cuerpo; c += b"\xC2" + w(v) + b"\0"; assert len(c) < 0xF0
    m[0x3B00:0x3B00 + len(c)] = c; m[0x3BF0] = 0; m[0x3BF2:0x3BF6] = w(LOG) + w(pasos); r = vuelca(sim("reg%d" % n, m, 0x3B00, 0x3B00 + len(c) - 1, pasos=(TODO,))[0])
    for i, x in enumerate(L):
        y = bytes(r[LOG + i * 7 + j] for j in range(7)); assert y == x[1:], "nivel %d, paso %d: Z80 %s, PC %s" % (n + 1, i, y.hex(), x[1:].hex())
    return len({x[1:3] for x in L})
def todas():
    from concurrent.futures import ThreadPoolExecutor; tablas()
    with ThreadPoolExecutor(4) as e: v = list(e.map(lambda n: reglas(sys.argv[3], n), range(20)))
    print("reglas: 20 niveles iguales que en el PC; sitios pisados", v)
if __name__ == "__main__": dict(d=dibujos, f=fondo, m=musica, s=sistema, r=todas)[sys.argv[2]]()
