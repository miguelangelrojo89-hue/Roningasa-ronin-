"""Lo que depende de la maquina, en openMSX: accesos a la VRAM demasiado seguidos, musica (registros del AY contra lo escrito en Python), ritmo a 50 y 60 Hz, joystick, teclas y pila.
Uso: maquina.py CARTUCHO [MAQUINA]"""
from omsx import *
import sys
sys.path.insert(0, AQ + "/../src"); import genera; Q = genera.Q
rom = sys.argv[1]; maq = sys.argv[2] if len(sys.argv) > 2 else "C-BIOS_MSX1_EU"; S = simbolos(rom); po = lambda n, v, m=0: "poke %d %d;" % (S["_" + n] + m, v); pe = lambda n, m=0: "[peek %d]" % (S["_" + n] + m)
ini = 'proc rapido {} {incr ::nr; if {$::nr<6} {di "RAPIDO [format %04X [reg PC]] [machine_info time]"}}; set nr 0; set VDP.too_fast_vram_access_callback rapido; '
ini += 'proc psg {} {incr ::np; if {$::np<=1500} {di "psg [peek16 %d] [binary encode hex [debug read_block {PSG regs} 0 11]]"}}; set np 0; debug set_bp %d {[peek %d]==1} {psg};' % (S["_tics"], S["_isr"], S["_tema"])
ini += "proc tic {} {di \"tic [peek16 %d] [machine_info time]\"};" % S["_tics"]
FIN = max(v for k, v in S.items() if 0xE000 < v < 0xF380 and k[0] == "_") + 40; g = [(.1, ini), (8, "set pt [reg SP]; debug write_block memory %d [string repeat Z [expr {$pt-80-%d}]]" % (FIN, FIN)), (10, "tic"), (20, "tic"), (25, "baja 8 1"), (25.2, "sube 8 1")]; t = 28; T = lambda s: g.append((t, s))
def prueba(nom, f, m, espera=.5):
    global t
    T(po("lvl", 0) + po("p", 10) + po("p", 13, 1) + po("p", 0, 5) + po("nen", 0)); t += .2; T('di "%s antes %s %s %s %s"' % (nom, pe("p"), pe("p", 1), pe("p", 5), pe("p", 7))); T("baja %d %d" % (f, m)); t += espera; T('di "%s con %s %s %s %s"' % (nom, pe("p"), pe("p", 1), pe("p", 5), pe("p", 7))); T("sube %d %d" % (f, m)); t += .6
for x in (("izquierda", 8, 16), ("derecha", 8, 128), ("salta", 8, 32, .05), ("agacha", 8, 64), ("O", 4, 16), ("P", 4, 32), ("Q", 4, 64, .05), ("A", 2, 64)): prueba(*x)
T("baja 7 4"); t += 1.5; T('di "esc: menu %s"' % pe("enMenu")); T("sube 7 4"); T('di "pila libre [expr {[string length [string trimleft [debug read_block memory %d [expr {0xF380-%d}]] Z]]}] usados de %d"' % (FIN, FIN, 0xF380 - FIN)); T("save_debuggable memory /tmp/ronin%d.bin" % os.getpid()); t += .1; T("exit")
r = corre(rom, g, maq, fotos=False); [print(x) for x in r if not x.startswith("psg")]; q = [x.split() for x in r if x.startswith("psg")]; p = [bytes.fromhex(a[2]) for a, b in zip(q, [None] + q) if not b or a[1] != b[1]]
f = "/tmp/ronin%d.bin" % os.getpid(); m = open(f, "rb").read(); os.remove(f)
sg = Q.S.con_signo; Q.S.periodo = lambda q: min(4095, max(1, round(Q.RELOJ / 16 / Q.nota(q)))); Q.S.con_signo = lambda v: sg(round(v * Q.RELOJ / 1e6)); fo = Q.S.fotos_tema(0, 3)[1]
def igual(z, e): return all((z[8 + c] & 15 == 0) if v == 0 else z[8 + c] == v and bool(z[7] >> c & 1) == (not to) and bool(z[7] >> 3 + c & 1) == (ru is None) and (not to or abs((z[2 * c] | z[2 * c + 1] << 8) - q) == 0) for c, (q, v, to, ru) in enumerate(e))
if len(set(p[:200])) < 2: print("sin sonido")
z = [x for x, y in zip(p, p[1:] + [None])]
me = max(((sum(igual(a, b) for a, b in zip(z[d:d + 800], fo)), d) for d in range(0, 30))); print("musica: %d de 800 pasos iguales (desfase %d); registro 7: %s" % (me[0], me[1], sorted({hex(x[7] & 0xC0) for x in p})))
