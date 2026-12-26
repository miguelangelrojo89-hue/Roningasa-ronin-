"""La misma partida al azar en el Z80 simulado (sz80) y en el PC: puntos, sitio, azar, nivel y vidas tienen que coincidir. Y cuanto tarda cada fotograma.
Uso: igual.py DISCO(-DAUTO -DSIMULA -DNIVEL0=n) TMP PC(-DAUTO, mismo nivel) FOTOGRAMAS"""
import pickle, re, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../src"); import genera
B, T, PC, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); SI, IMG, BAN = pickle.load(open(B + ".img", "rb")); m = bytearray(IMG)
sy = {x[2]: int(x[1], 16) for x in re.finditer(r"^\s+([0-9A-F]{6,8})\s+\d+ (_\w+):", open(B + ".rst").read(), re.M)}
w = lambda v: bytes([v & 255, v >> 8])
# el simulador no tiene bancos: los niveles van descomprimidos en 8000 y lo que cambia de banco se salta (se prueba aparte en rutinas.py)
for k in ("_sonido", "_borra", "_baldosa", "_aplica", "_guarda", "_ordena", "_letra", "_rect"): m[SI[k]] = 0xC9
d = b"\x2a" + w(SI["_lis"]) + b"\x11\x05\x00\x19\x22" + w(SI["_lis"]) + b"\xc9"; m[SI["_pon"]:SI["_pon"] + len(d)] = d                # apunta el rectangulo (para contarlos)
m[SI["_pontema"]:SI["_pontema"] + 4] = b"\x32" + w(SI["_tema"]) + b"\xc9"
d = b"\x2a" + w(SI["_cs"]) + b"\xed\x5b" + w(SI["_cd"]) + b"\x01\xe0\x01\xed\xb0\xc9"; m[SI["_deslz"]:SI["_deslz"] + len(d)] = d
for n in range(19): a = sy["_NIVEL"] + 3 * n; dd, b = m[a] | m[a + 1] << 8, m[a + 2]; m[0x8000 + 480 * n:0x8000 + 480 * n + 480] = genera.deslz(BAN[b & 15 if b < 0xC0 else b - 0xC0][dd - 0x4000:]); m[a:a + 2] = w(0x8000 + 480 * n)
with open(T + ".ihx", "w") as f:
    for a in range(0, 65536, 32): d = bytes([32, a >> 8, a & 255, 0]) + m[a:a + 32]; f.write(":" + d.hex().upper() + "%02X\n" % (-sum(d) & 255))
    f.write(":00000001FF\n")
q = [(sy["_score"], 2), (sy["_p"], 2), (sy["_rs"], 2), (sy["_lvl"], 1), (sy["_lives"], 1), (SI["_lis"], 2), (sy["_lista"], 0)]; dump = "".join("dump /h rom 0x%x 0x%x 32\n" % (a, a + l - 1) for a, l in q if l)
g = 'set error stack off\nfile "%s.ihx"\nbreak 0x%x\npc 0x100\nrun\n' % (T, SI["_crtc12"]) + ("run\nstate\n" + dump) * N + "quit\n"
o = subprocess.run(["sz80", "-tZ80"], input=g, capture_output=True, text=True).stdout; open(T + ".tx", "w").write(o); z = []
for a, l in q:
    if l: z.append([int.from_bytes(bytes.fromhex(x.replace(" ", "")), "little") for x in re.findall(r"0x%04x ((?:[0-9a-f]{2} ){%d})" % (a, l), o)])
c = [int(x) for x in re.findall(r"Total time since last reset= *\S+ sec \((\d+) clks", o)]
pc = {int(l.split()[1]): tuple(map(int, l.split()[2:])) for l in subprocess.run([PC, "auto", str(N)], capture_output=True, text=True).stdout.split("\n") if l.startswith("T ")}
Z = [(s, p & 255, p >> 8, r, l, v) for s, p, r, l, v in zip(*z[:5])]; ks = [k for k in pc if k < len(Z)]; mal = [k for k in ks if Z[k] != pc[k]]
print("comparados", len(ks), "distintos", len(mal), "ultimo", Z[ks[-1]] if ks else None); [print("  ", k, pc[k], Z[k]) for k in mal[:4]]
L = [sy["_lista"], sy["_lista"] + 240]; nr = [min((x - a) // 5 for a in L if x >= a) for x in z[5]]; t = [b - a for a, b in zip(c, c[1:])]
tt = sorted((a * 1.17 + n * (3300 + 1700) + 5600 * 2) / 4 for a, n in zip(t, nr[1:]))      # esperas del CPC, borrar y pintar, musica
print("us por fotograma: mediana %d, 90%% %d, 99%% %d, maximo %d (caben 39936); se pasan %d de %d; dibujos hasta %d; logica mediana %d" % (tt[len(tt) // 2], tt[len(tt) * 9 // 10], tt[len(tt) * 99 // 100], tt[-1], sum(x > 39936 for x in tt), len(tt), max(nr), sorted(t)[len(t) // 2] / 4))
