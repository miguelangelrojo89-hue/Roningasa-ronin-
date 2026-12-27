"""La misma partida automatica en el Z80 simulado y en el PC: la pantalla entera (puntos y colores) tiene que ser la misma. Y cuanto tarda cada fotograma.
Uso: igual.py CINTA(-DSIMULA -DAUTO=n -DNIVEL0=n) PC(-DAUTO=n -DNIVEL0=n) VUELTAS [SALIDA.png]"""
from z80 import *
tap, pc, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); S, m, _, _ = carga(tap); P = max(1, N // 24); f = list(range(1, N + 1, P))
m[S["_leetec"]] = 0xC9; m[0x100:0x106] = b"\x31\x00\x5d\xc3" + w(S["_main"]); m[0x5C00:0x5D00] = b"\xE5" * 256
o = "break 0x%x\npc 0x100\nrun\n" % S["_leetec"]
for k in range(1, N + 1): o += (VOLCADO if k in f else "") + "state\nrun\n"
o += "dump /h rom 0x5c00 0x5cff 32\n"; r = corre(m, o, tap); z = trozos(r, 0x4000, 6912); p = subprocess.run([pc, "auto", *map(str, f)], capture_output=True).stdout; p = [p[i:i + 6912] for i in range(0, len(p), 6912)]
mal = [k for k, a, b in zip(f, z, p) if a != b]; print(os.path.basename(tap), "pantallas comparadas", min(len(z), len(p)), "distintas", len(mal), mal[:5])
if mal: k = f.index(mal[0]); print("  primera diferencia: bytes", [hex(0x4000 + i) for i in range(6912) if z[k][i] != p[k][i]][:12])
c = [int(x) for x in re.findall(r"Total time since last reset= *\S+ sec \((\d+) clks", r)]; t = sorted(b - a for a, b in zip(c, c[1:]))
pila = trozos(r, 0x5C00, 256)[0]; libre = len(pila) - len(pila.lstrip(b"\xE5")); n = len(t)
print("  ciclos por fotograma: mediana %d, 95%% %d, 99%% %d (caben 139776, sin contar las esperas de la ULA); se pasan %d de %d; pila sin tocar %d de 256" % (t[n // 2], t[n * 95 // 100], t[n * 99 // 100], sum(x > 139776 for x in t), n, libre))
if len(sys.argv) > 4:
    im = Image.new("RGB", (1560, 784), (70, 70, 70)); [im.paste(imagen(x), (i % 3 * 520, i // 3 * 392)) for i, x in enumerate(z[2::max(1, len(z) // 6)][:6])]; im.save(sys.argv[4])
