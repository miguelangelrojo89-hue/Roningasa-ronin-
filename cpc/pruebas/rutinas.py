"""Prueba las rutinas de motor.s en el simulador de Z80 de sdcc (sz80), cada una contra lo que deberia salir. Uso: rutinas.py DISCO CARPETA d|f|p|m|s"""
import os, pickle, random, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import build, genera, sonido
T = sys.argv[2]; SI, IMG, BAN = pickle.load(open(sys.argv[1] + ".img", "rb")); (_, DIB, BALD, F), _ = build.datos()
def lin(y): return 0x8000 + (y >> 3) * 84 + (y & 7) * 2048
w = lambda v: bytes([v & 255, v >> 8])
class M:
    def __init__(s, banco=None):
        s.m = bytearray(IMG); s.c = bytearray()
        if banco: s.m[0x4000:0x8000] = BAN[banco].ljust(16384, b"\0")
        for y in range(192): s.p16(SI["_tr0"] + 2 * y, lin(y)); s.p16(SI["_tr1"] + 2 * y, lin(y) | 0x4000)
        s.TS = SI["_tr0"]; s.LIS = 0xF900; s.p16(SI["_ts"], s.TS); s.p16(SI["_lis"], s.LIS); s.c += b"\x31\xf0\x3f"
    def p16(s, a, v): s.m[a:a + 2] = w(v)
    def pon8(s, n, v): s.c += b"\x3e" + bytes([v]) + b"\x32" + w(SI[n])                     # ld a,v / ld (n),a
    def pon16(s, n, v): s.c += b"\x21" + w(v) + b"\x22" + w(SI[n])
    def llama(s, n, a=None, l=None):
        if l is not None: s.c += b"\x2e" + bytes([l])
        if a is not None: s.c += b"\x3e" + bytes([a])
        s.c += b"\xcd" + w(SI[n] if isinstance(n, str) else n)
    def corre(s, k, org=0xD000, sp=0x3FF0):
        s.m[org:org + len(s.c) + 1] = bytes(s.c) + b"\x76"; fin = org + len(s.c); assert org + len(s.c) < 0xFFF0, len(s.c)
        with open(T + "/%s.ihx" % k, "w") as f:
            for a in range(0, 65536, 32): d = bytes([32, a >> 8, a & 255, 0]) + s.m[a:a + 32]; f.write(":" + d.hex().upper() + "%02X\n" % (-sum(d) & 255))
            f.write(":00000001FF\n")
        g = "set error stack off\nfile \"%s/%s.ihx\"\nbreak 0x%x\npc 0x%x\nrun\ninfo reg\nstate\ndump /h rom 0 0xffff 32\nquit\n" % (T, k, fin, org)
        o = subprocess.run(["sz80", "-tZ80"], input=g, capture_output=True, text=True, timeout=40).stdout; s.o = o
        r = bytearray(65536); n = 0
        for x in re.finditer(r"^0x([0-9a-f]{4,6}) ((?:[0-9a-f]{2} ){1,32})", o, re.M):
            v = bytes.fromhex(x[2].replace(" ", "")); r[int(x[1], 16):int(x[1], 16) + len(v)] = v; n += len(v)
        assert n == 65536, o[-3000:]; assert "Stop at 0x%06x" % fin in o, o[:3000]; s.t = int(re.search(r"Simulated (\d+) ticks", o)[1]); s.r = r; return r
def iguales(q, a, b):
    d = [i for i in range(len(a)) if a[i] != b[i]]
    if d: print("DISTINTO", q, len(d), "primero", hex(d[0]), a[d[0]], b[d[0]])
    return not d
def dibujos():
    """los dibujos, todos, contra el original, encima de un fondo; y borra los quita sin dejar rastro"""
    bien = n = tp = tb = 0; random.seed(4)
    for t in range(0, len(DIB), 12):
        z = M(4); z.p16(SI["_lis"], z.LIS); L = list(range(t, min(t + 12, len(DIB)))); fondo = bytes(random.randrange(256) for _ in range(16384)); z.m[0x8000:0xC000] = fondo; esp = bytearray(fondo); org = 0xE000
        sitios = [(c, y) for y in (2, 45, 88, 131) for c in (0, 26, 60)]; random.shuffle(sitios)
        for k, (c, y) in zip(L, sitios):
            c += random.randrange(12); y += random.randrange(9); s = DIB[k][1]; z.pon8("_px", c); z.pon8("_py", y); z.llama("_pon", k)
            for j, r in enumerate(s):
                for i, v in enumerate(r):
                    if v >= 0: a = (lin(y + j) & 0x3FFF) + c + i // 2; m = 0x55 if i & 1 else 0xAA; esp[a] = esp[a] & ~m | genera.dos(int(v), int(v)) & m
        r = z.corre("d%d" % t, org=org); tp += z.t; n += 1; bien += iguales("dibujos %d" % t, r[0x8000:0xC000], esp); assert r[z.TS:z.TS + 768] == z.m[z.TS:z.TS + 768], "tabla de lineas tocada"
        lis = r[SI["_lis"]] | r[SI["_lis"] + 1] << 8; assert lis == z.LIS + 5 * len(L)
        q = M(); q.m = bytearray(r); q.m[0x4000:0x8000] = fondo; q.pon16("_lis0", z.LIS); q.pon16("_lis1", lis); q.llama("_borra"); x = q.corre("b%d" % t, org=org); tb += q.t; bien += iguales("borrado %d" % t, x[0x8000:0xC000], fondo); n += 1
    print("dibujos y borrados: %d de %d bien (%d dibujos); pintar %d T, borrar %d T de media" % (bien, n, len(DIB), tp // len(DIB), tb // len(DIB)))
def fondo():
    random.seed(5); z = M(); esp = bytearray(16384); z.m[0x4000:0x8000] = bytes(16384)                                    # baldosas
    for y in range(15):
        for x in range(28): k = random.randrange(len(BALD)); z.pon8("_px", 3 * x); z.pon8("_py", 11 * y); z.pon16("_cs", SI["_BALD"] + 33 * k); z.llama("_baldosa"); b = genera.crudo(BALD[k]); [esp.__setitem__(slice((a := (lin(11 * y + j) & 0x3FFF) + 3 * x), a + 3), b[3 * j:3 * j + 3]) for j in range(11)]
    r = z.corre("bal", org=0x8000); print("baldosas", iguales("baldosas", r[0x4000:0x8000], esp), "%d T cada una" % (z.t // 420))
    z = M(); f = bytes(random.randrange(256) for _ in range(16384)); z.m[0x4000:0x8000] = f; z.pon8("_ph", 0x80); z.llama("_aplica"); r = z.corre("apl"); print("aplica", iguales("aplica", r[0x8000:0xC000], f), z.t, "T")
    z = M(); z.m[0xC000:] = f; z.pon8("_ph", 0xC0); z.llama("_guarda"); z.pon8("_ph", 0x80); z.llama("_aplica"); r = z.corre("gua", org=0x3000); print("guarda", iguales("guarda", r[0x4000:0x8000], f), iguales("guarda y aplica", r[0x8000:0xC000], f))
    z = M(); z.m[0xC000:] = f; z.llama("_ordena"); r = z.corre("ord", org=0x3000); print("ordena", all(r[lin(y):lin(y) + 84] == f[84 * y:84 * y + 84] for y in range(192)))
    z = M(); esp = bytearray(32768); random.seed(3)                                                    # letras y cajas, en las dos pantallas
    for k in range(59):
        c = chr(32 + k); x, y, h, t = (k % 13) * 6, 1 + (k // 13) * 30, 1 + k % 2, genera.dos(1 + k % 15, 1 + k % 15); z.pon8("_lx", x); z.pon8("_ly", y); z.pon8("_lh", h); z.pon8("_lt", t); z.llama("_letra", 32 + k)
        for q in range(5):
            m = F.get(c, 0) << 1 >> (13 - 3 * q) & 7
            for j in range(h):
                for p in (0, 16384): a = p + lin(y + q * h + j) - 0x8000 + x; esp[a] = t & ((m & 4 and 0xAA) | (m & 2 and 0x55)); esp[a + 1] = t & (m & 1 and 0xAA)
    for _ in range(12):
        x, y, a, h, v = random.randrange(40), 150 + random.randrange(20), 1 + random.randrange(44), 1 + random.randrange(22), random.randrange(256); [z.pon8(n, q) for n, q in (("_rc", x), ("_ry", y), ("_rw", a), ("_rh", h), ("_rv", v))]; z.llama("_rect")
        for j in range(h):
            for p in (0, 16384): q = p + lin(y + j) - 0x8000 + x; esp[q:q + a] = bytes([v]) * a
    r = z.corre("letras", org=0x3000); print("letras y cajas", iguales("letras", r[0x8000:], esp))
def pantallas():
    """cada pantalla y cada nivel, descomprimidos por el Z80 y por genera.deslz"""
    h = open(AQ + "/../src/datos.h").read(); L = re.findall(r"\{(0x[0-9A-Fa-f]+|\d+),(0x[0-9A-Fa-f]+|\d+)\}", h.replace(" ", "")); bien = 0
    for d, b in L:
        d, b = int(d, 0), int(b, 0) & 15; o = bytes(genera.deslz(BAN[b][d - 0x4000:])); z = M(b); z.pon16("_cs", d); z.pon8("_cb", 0xC0 + b); z.pon16("_cd", 0xC000 if len(o) > 500 else 0x9000); z.llama("_deslz"); r = z.corre("lz", org=0x3000); a = 0xC000 if len(o) > 500 else 0x9000; bien += iguales("pantalla %x" % d, r[a:a + len(o)], o) and r[a + len(o)] == 0
    print("pantallas y niveles: %d de %d bien" % (bien, len(L)))
def musica():
    """los registros del chip, cambio a cambio, contra lo que dice sonido.py: temas enteros por trozos y todos los efectos"""
    def saca(z, n, k, ef=(), por=700):
        sub = b"\xcd" + w(SI["_musica"]) + b"\x21" + w(SI["_regs"]) + b"\xed\x5b" + w(SI["_lis"]) + b"\x01\x0b\x00\xed\xb0\xed\x53" + w(SI["_lis"]) + b"\xc9"
        for q, x in enumerate(((1, 8), (2, 16), (4, 32))): z.m[SI["_tec"] + 18 + 16 * q:SI["_tec"] + 20 + 16 * q] = bytes(x)      # como lo deja el arranque
        z.m[0x3000:0x3000 + len(sub)] = sub; z.pon16("_lis", 0x8000); bucle = lambda m: b"\x01" + w(m) + b"\xc5\xcd\x00\x30\xc1\x0b\x78\xb1\x20\xf6"; t = 0
        for a, e in sorted(ef): (a > t) and z.c.extend(bucle(a - t)); t = a; z.llama("_sonido", e)
        z.c += bucle(n - t); x = z.corre(k, org=0x3100, sp=0); assert 0x8000 + 11 * n < 0xFFF0; return [list(x[0x8000 + 11 * q:0x8000 + 11 * q + 11]) for q in range(n)]
    def cmp(R, O):
        mal = 0
        for q, f in zip(R, O):
            mez = 0x3F; ru = None
            for c, (p, v, to, r) in enumerate(f):
                if v and to: mal += (q[2 * c] | q[2 * c + 1] << 8) != p
                mal += q[8 + c] != v
                if to: mez ^= 1 << c
                if r is not None: mez ^= 8 << c; ru = r
            mal += q[7] != mez; mal += ru is not None and q[6] != ru
        return '%d fallos' % mal
    from concurrent.futures import ThreadPoolExecutor
    def tema(t):
        z = M(7); z.llama("_pontema", t); nom, O = sonido.fotos_tema(t - 1, 2); n = min(2900, len(O)); R = saca(z, n, "mus%d" % t); return "%s: %d cambios, %s, %d T por cambio, dura %d" % (nom, n, cmp(R, O[:n]), z.t // n, len(O) // 2)
    with ThreadPoolExecutor(4) as e: [print(x) for x in e.map(tema, range(1, 9))]
    mal = 0; z = M(7); O = [[(1, 0, False, None)] * 3 for _ in range(2900)]; ef = []; t = 5
    for k in range(len(sonido.EFECTOS)):
        f = sonido.fotos_efecto(k); ef.append((t, k)); O[t:t + len(f)] = f; t += len(f) + 3
    print("efectos: %d, %s" % (len(ef), cmp(saca(z, t, "efe", ef), O[:t])))
def sistema():
    """interrupcion: respeta los registros y cuenta un tic de cada seis; arranque: deja cada cosa en su sitio"""
    import disco
    z = M(7); ba = SI["_tics"] - 2; z.m[ba:ba + 4] = b"\xc0\0\0\0"
    z.c += b"\x01\x34\x12\x11\x78\x56\x21\xbc\x9a\xdd\x21\xf0\xde\x3e\x5a\x37" + (b"\xcd" + w(SI["_isr"])) * 60 + b"\xf5\xc5\xd5\xe5\xdd\xe5"
    r = z.corre("isr"); print("interrupcion", bytes(r[0x3FE6:0x3FF0]) == b"\xf0\xde\xbc\x9a\x78\x56\x34\x12" + bytes([r[0x3FEE]]) + b"\x5a", "tics", r[SI["_tics"]], "carry", r[0x3FEE] & 1, "teclas", bytes(r[SI["_tec"]:SI["_tec"] + 10]).hex())
    f = disco.lee(open(sys.argv[1], "rb").read()); print({k: len(v) for k, v in f.items()}); print(f["DISC.BAS"].rstrip(b"\x1a").decode())
    z = M(); cab = lambda n: f[n][128:128 + int.from_bytes(f[n][64:67], "little")]; z.m[0:0x4000] = b"\x76" * 0x4000; z.m[0x100] = 0x76; d = cab("RONIN0.BIN"); z.m[0x8000:0x8000 + len(d)] = d; z.m[0x4000:0x8000] = cab("RONIN7.BIN").ljust(16384, b"\0")
    fin = SI["s__BAJOC"] + SI["l__BAJOC"]; z.c = bytearray(b"\xc3\x00\x80"); g0 = z.corre
    T_ = T + "/arr.ihx"
    with open(T_, "w") as h:
        for a in range(0, 65536, 32): q = bytes([32, a >> 8, a & 255, 0]) + z.m[a:a + 32]; h.write(":" + q.hex().upper() + "%02X\n" % (-sum(q) & 255))
        h.write(":00000001FF\n")
    o = subprocess.run(["sz80", "-tZ80"], input="set error stack off\nfile \"%s\"\nbreak 0x100\npc 0x8000\nrun\ndump /h rom 0 0x3fff 32\nquit\n" % T_, capture_output=True, text=True).stdout
    r = b"".join(bytes.fromhex(x[1].replace(" ", "")) for x in re.finditer(r"^0x[0-9a-f]{4} ((?:[0-9a-f]{2} ){32})", o, re.M)); print("arranque", "Stop at 0x000100" in o, r[0x100:fin] == IMG[0x100:fin], cab("RONIN1.BIN") == IMG[0x4000:0x4000 + SI["l__CODE"]], [cab("RONIN%d.BIN" % b) == BAN[b] for b in (4, 5, 7)])
if __name__ == "__main__": dict(d=dibujos, f=fondo, p=pantallas, m=musica, s=sistema)[sys.argv[3]]()
