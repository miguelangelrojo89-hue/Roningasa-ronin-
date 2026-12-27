"""En que se va el tiempo: ciclos por fotograma quitando rutinas del motor una a una. Uso: perfil.py CINTA VUELTAS"""
from z80 import *
from concurrent.futures import ThreadPoolExecutor
tap, N = sys.argv[1], int(sys.argv[2]); S, m0, _, _ = carga(tap)
def mide(q):
    m = bytearray(m0); m[S["_leetec"]] = 0xC9; m[0x100:0x106] = b"\x31\x00\x5d\xc3" + w(S["_main"])
    for x in q: m[S[x]] = 0xC9
    r = corre(m, "break 0x%x\npc 0x100\nrun\n" % S["_leetec"] + "state\nrun\n" * N, "%s.%s" % (tap, "".join(q))); c = [int(x) for x in re.findall(r"Total time since last reset= *\S+ sec \((\d+) clks", r)]
    t = [b - a for a, b in zip(c, c[1:])]; return sum(sorted(t)[:N * 9 // 10]) // (N * 9 // 10)
q = [(), ("_copia",), ("_repon",), ("_pon",), ("_copia", "_repon", "_pon")]
with ThreadPoolExecutor(4) as e: v = list(e.map(mide, q))
print("media", v[0], {x[0]: v[0] - y for x, y in zip(q[1:4], v[1:])}, "resto (C)", v[4])
