"""Ejecuta musica_bin en un 68000 simulado con una QSound de mentira y compara lo que llega al AY con el simulador de gen.py"""
import os, struct, sys
from unicorn import *; from unicorn.m68k_const import *
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from gen import TEMAS, registros
img = open(sys.argv[1], "rb").read(); num = int(sys.argv[2]) if len(sys.argv) > 2 else 1; B = 0x32002
_, _, tempo, voces = TEMAS[num - 1](); R = registros(tempo, voces, 2); reg = [0] * 16; est = {"sel": 0, "dat": 0, "trap": []}
def lanza(tarjeta):
    u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN); u.ctl_set_cpu_model(UC_CPU_M68K_M68000); u.mem_map(0, 0x100000); u.mem_write(B, img)
    if tarjeta: u.mem_write(0xC0000, struct.pack(">L", 0x4AFB0001) + b"\0\0\0\0\0\x0aQSound 1.94")
    def io(u, t, a, s, v, d):
        assert not (s > 1 and a & 1), "impar"
        if t == UC_MEM_WRITE:
            if a == 0xC2000: est["dat"] = v & 255
            elif a == 0xC2002:
                if v == 15: est["sel"] = est["dat"]
                elif v == 14: reg[est["sel"]] = est["dat"]
            elif not (B <= a < B + len(img) or 0x3E000 < a < 0x40000 or 0xC2000 <= a < 0xC2004): raise SystemExit("escribe fuera %x" % a)
    u.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, io)
    def tr(u, n, d): est["trap"].append((u.reg_read(UC_M68K_REG_D0) & 255, u.reg_read(UC_M68K_REG_A0)))
    i = 0
    while (i := img.find(b"\x4e\x41", i)) >= 0:
        u.mem_write(B + i, b"\x4e\x71")
        def f(u, a, s, d):                           # las ROM originales pueden estropear estos registros
            tr(u, 0, 0); [u.reg_write(r, 0xDEADBEEF) for r in (UC_M68K_REG_D1, UC_M68K_REG_D2, UC_M68K_REG_D3, UC_M68K_REG_A0, UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_A3)]
        u.hook_add(UC_HOOK_CODE, f, None, B + i, B + i); i += 2
    return u
def llama(u, a): u.reg_write(UC_M68K_REG_A7, 0x3FF00); u.mem_write(0x3FF00, struct.pack(">L", 0x500)); u.emu_start(a, 0x500, count=20000); assert u.reg_read(UC_M68K_REG_PC) == 0x500
u = lanza(True); llama(u, B); g = est["trap"][-1]; assert g[0] == 0x1c and u.mem_read(B + 8, 4) == b"\0\x0c\x20\0"
son = struct.unpack(">L", u.mem_read(g[1] + 4, 4))[0]; mal = 0
for f, r in enumerate(R):
    llama(u, son)
    for c in range(3):
        if reg[8 + c] != r[8 + c] or (r[8 + c] and reg[2 * c:2 * c + 2] != r[2 * c:2 * c + 2]): mal += 1; mal < 4 and print("fotograma", f, "canal", c, reg, r)
    assert reg[7] & 63 == 0x38
llama(u, B + 4); assert est["trap"][-1][0] == 0x1d and reg[8:11] == [0] * 3
llama(u, B); llama(u, son); print("vuelve a empezar", reg[8:11] == R[0][8:11])
n = len(est["trap"]); v = lanza(False); llama(v, B); llama(v, B + 4); assert len(est["trap"]) == n and v.mem_read(B + 8, 4) == bytes(4)
print("fotogramas comparados", len(R), "diferencias", mal, "- sin tarjeta: no hace nada, bien")
