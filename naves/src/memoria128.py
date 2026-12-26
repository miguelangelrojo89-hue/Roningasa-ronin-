"""Recorre los siete niveles del juego REAL de ../ql128 (sin piloto) y falla si pasa de la memoria que reserva el boot.
Uso: python3 memoria128.py MEM. Lo llama empaqueta128.py. Hace falta unicorn. Lo ultimo que se carga es el jefe: si falta sitio, sale roto."""
import os, re, struct, subprocess, sys, tempfile
from unicorn import *; from unicorn.m68k_const import *
AQ = os.path.dirname(os.path.abspath(__file__)); MEM = int(sys.argv[1]); L = 0x50000; T = tempfile.mkdtemp()
subprocess.run([sys.executable, AQ + "/build.py", T + "/b", "-DQ128"], check=True, stdout=subprocess.DEVNULL, env={**os.environ, "ELF": T + "/e"})
b = open(T + "/b", "rb").read(); assert b == open(AQ + "/../ql128/naves_bin", "rb").read(), "naves_bin no es el de naves.c"
run = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
nm = {s: int(a, 16) + L for a, s in re.findall(r"^(\w+) \w (\S+)$", run("m68k-linux-gnu-nm", T + "/e"), re.M)}
traps = [int(a, 16) + L for a in re.findall(r"^\s*([0-9a-f]+):\s+4e41", run("m68k-linux-gnu-objdump", "-d", "-m", "68000", T + "/e"), re.M)]
u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN); u.ctl_set_cpu_model(UC_CPU_M68K_M68000); u.mem_map(0, 0x100000); u.mem_write(L, b)
u.mem_write(0x9FFF8, struct.pack(">L", 0x500)); u.reg_write(UC_M68K_REG_A7, 0x9FFF8); st = {"f": 0, "max": 0, "sig": 75}; topes = []
def trap(u, a, s, d):
    if u.reg_read(UC_M68K_REG_D0) & 255 == 8: t = struct.unpack(">H", u.mem_read(nm["tics"], 2))[0]; u.mem_write(nm["tics"], struct.pack(">H", (t + 1) & 65535))
    else: c = u.mem_read(u.reg_read(UC_M68K_REG_A3), 16); u.reg_write(UC_M68K_REG_D1, 64 if c[0] == 9 and c[6] == 1 and st["f"] < 60 and st["f"] % 20 < 4 else 0)   # ESPACIO en el menu
def cuadro(u, a, s, d):
    st["f"] += 1
    if st["f"] > st["sig"] and u.mem_read(nm["estado"], 1)[0] == 1:      # nivel empezado: se apunta y se salta al siguiente
        topes.append(st["max"]); st["max"] = 0; st["sig"] = st["f"] + 60
        if u.mem_read(nm["nivel"], 1)[0] == 6: u.emu_stop()
        else: u.mem_write(nm["estado"], b"\2"); u.mem_write(nm["reloj"], b"\0\0")
    if st["f"] > 3000: u.emu_stop()
def escribe(u, t, a, s, v, d):
    if nm["pila"] <= a < nm["pila_fin"]: st["pila"] = min(st.get("pila", a), a)
    elif L <= a < 0x9F000: st["max"] = max(st["max"], a + s - L)
for a in traps: u.mem_write(a, b"\x4e\x71"); u.hook_add(UC_HOOK_CODE, trap, None, a, a)
u.hook_add(UC_HOOK_CODE, cuadro, None, nm["sincro"], nm["sincro"]); u.hook_add(UC_HOOK_MEM_WRITE, escribe); u.emu_start(L, 0x500)
uso = nm["pila_fin"] - st["pila"]; print("pila", uso, "de 800"); assert uso < 700, "poca pila"
print("memoria por nivel", topes, "de", MEM); assert len(topes) == 7 and max(topes) <= MEM, "NO CABE: el jefe saldria roto"
