"""Perfil aproximado por funcion: ejecuta naves_bin en Unicorn y suma ciclos de 68008 (4 por byte de bus + extras).
Uso: python3 perfil.py fotogramas_a_saltar fotogramas [-D...]"""
import collections, os, re, struct, subprocess, sys, tempfile
from unicorn import *; from unicorn.m68k_const import *
AQ = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); skip, n = int(sys.argv[1]), int(sys.argv[2])
subprocess.run([sys.executable, AQ + "/build.py", T + "/x", *sys.argv[3:]], env={**os.environ, "ELF": T + "/e"}, check=True, stdout=subprocess.DEVNULL)
img = open(T + "/x", "rb").read(); L = 0x50000
sim = sorted((int(a, 16), s) for a, _, s in re.findall(r"^(\w+) ([tT]) (\S+)$", subprocess.run(["m68k-linux-gnu-nm", T + "/e"], capture_output=True, text=True).stdout, re.M) if s[0] != "." )
dis = subprocess.run(["m68k-linux-gnu-objdump", "-d", "-m", "68000", T + "/e"], capture_output=True, text=True).stdout
func = {}; coste = {}; k = 0
for m in re.finditer(r"^\s*([0-9a-f]+):\s+((?:[0-9a-f]{4} )+)\s*(\S+)\s*(.*)$", dis, re.M):
    a = int(m[1], 16); op = m[3]; ln = len(m[2].split()) * 2
    while k + 1 < len(sim) and sim[k + 1][0] <= a: k += 1
    e = 46 if op.startswith("mul") else 130 if op.startswith("div") else 6 if op[:3] in ("lsl", "lsr", "asl", "asr", "rol", "ror") else 0
    if op[:3] in ("lsl", "lsr", "asl", "asr"): q = re.match(r"#(\d+)", m[4]); e = 2 + 2 * (int(q[1]) if q else 5)
    func[a + L] = sim[k][1]; coste[a + L] = ln * 4 + e
nm = {s: a for a, s in sim}
uc = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN); uc.ctl_set_cpu_model(UC_CPU_M68K_M68000); uc.mem_map(0, 0x100000); uc.mem_write(L, img)
uc.mem_write(0x9FFFC - 4, struct.pack(">L", 0x500)); uc.reg_write(UC_M68K_REG_A7, 0x9FFF8); uc.reg_write(UC_M68K_REG_D1, 0)
est = {"f": 0, "c": collections.Counter(), "tot": [], "x": 0, "act": None}; tics = int(re.search(r"^(\w+) . tics$", subprocess.run(["m68k-linux-gnu-nm", T + "/e"], capture_output=True, text=True).stdout, re.M)[1], 16) + L
def code(u, a, s, d):
    f = func.get(a)
    if not f: return
    est["act"] = f; c = coste[a]; est["x"] += c
    if est["f"] >= skip: est["c"][f] += c
def mem(u, t, a, s, v, d):
    if s > 1 and a & 1: raise SystemExit('ACCESO IMPAR en %s: colgaria un 68008' % est['act'])
    c = s * 4; est["x"] += c + (4 * s if 0x20000 <= a < 0x28000 else 0)
    if est["f"] >= skip: est["c"][est["act"]] += c + (4 * s if 0x20000 <= a < 0x28000 else 0)
def sus(u, a, s, d):
    op = u.reg_read(UC_M68K_REG_D0) & 0xff
    if op == 8: u.mem_write(tics, struct.pack(">H", (struct.unpack(">H", u.mem_read(tics, 2))[0] + 1) & 0xffff))
    if op == 0x11: u.reg_write(UC_M68K_REG_D1, 0); est["x"] += 5000; est["c"]["(IPC)"] += 5000 if est["f"] >= skip else 0
def fr(u, a, s, d):
    if est["f"] >= skip: est["tot"].append(est["x"])
    est["x"] = 0; est["f"] += 1
    if est["f"] >= skip + n: u.emu_stop()
for m in re.finditer(r"^\s*([0-9a-f]+):\s+4e41", dis, re.M):
    a = int(m[1], 16) + L; uc.mem_write(a, b"\x4e\x71"); uc.hook_add(UC_HOOK_CODE, sus, None, a, a)
uc.hook_add(UC_HOOK_CODE, code, None, L, L + len(img)); uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, mem); a = nm["sincro"] + L; uc.hook_add(UC_HOOK_CODE, fr, None, a, a)
uc.emu_start(L, 0x500)
t = est["tot"]; print("ciclos/fotograma: media %d (%.0f %%), peor %d (%.0f %%)" % (sum(t) / len(t), sum(t) / len(t) / 3000, max(t), max(t) / 3000))
for f, c in est["c"].most_common(22): print("%7d %5.1f %%  %s" % (c / len(t), c * 100 / sum(t), f))
