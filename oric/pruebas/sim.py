"""El juego compilado para el 6502, en sim65: 1) contra el mismo juego compilado para el PC (mismas sumas de estado y pantalla); 2) la musica y los efectos, contra la partitura del CPC; 3) ciclos.
Uso: python3 -B sim.py EJECUTABLE_DE_PC [PASOS]"""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
AQ = os.path.dirname(os.path.abspath(__file__)); SR = os.path.normpath(AQ + "/../src"); sys.path.insert(0, SR); pc = os.path.abspath(sys.argv[1]); n = sys.argv[2] if len(sys.argv) > 2 else "200"; T = os.environ.get("DONDE") or tempfile.mkdtemp()
import genera
S = genera.S; b, sim = S.banco(0xC000); open(T + "/sonido.inc", "w").write("\n".join("%s = %d" % x for x in sim.items()) + '\n\t.segment "SONIDO"\n' + "\n".join(genera.byt(b)) + "\n"); shutil.copy(SR + "/motor.s", T + "/motor.s")
def sh(*a): r = subprocess.run(a, cwd=SR, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr
sh("cc65", "-t", "sim6502", "-Oirs", "-Cl", "--codesize", "100", "-I" + SR, "-I" + AQ, "-o", T + "/s.s", AQ + "/sim.c"); sh("ca65", "-o", T + "/s.o", T + "/s.s"); sh("ca65", "-DPRUEBA", "-I" + SR, "-o", T + "/m.o", T + "/motor.s"); sh("ca65", "-o", T + "/g.o", "graficos.s")
sh("ld65", "-C", AQ + "/sim.cfg", "-m", T + "/mapa", "-o", T + "/sim", T + "/s.o", T + "/m.o", T + "/g.o", "sim6502.lib")
def corre(*a): r = subprocess.run(["sim65", "-c", T + "/sim", *map(str, a)], capture_output=True, text=True); s = r.stdout + r.stderr; m = re.search(r"(\d+) cycles\s*$", s); return s[:m.start()] if m else s, int(m[1]) if m else 0
E = ThreadPoolExecutor(os.cpu_count()); mal = 0; tr = ((0, 5), (5, 10), (10, 15), (15, 20)); R = [(a, z, E.submit(corre, a, z, n), subprocess.run([pc, "guion", str(a), str(z), n], capture_output=True, text=True).stdout) for a, z in tr]
for a, z, p, q in R:
    r = p.result()[0]
    if r == q and q.count("\n") > 5: print("niveles %d-%d: iguales (%d sumas)" % (a + 1, z, q.count("\n"))); continue
    mal += 1; x, y = r.split("\n"), q.split("\n"); print("DISTINTO desde", a, next(((i, u, v) for i, (u, v) in enumerate(zip(x + ["fin"], y + ["fin"])) if u != v), None))
def ay(f):
    """un cuadro de la partitura -> lo que se tiene que oir: por canal, volumen, periodo si hay tono, ruido"""
    return [(v, p if t and v else None, r if v else None) for p, v, t, r in f]
def oido(r): return [(r[8 + c] & 15, r[2 * c] | r[2 * c + 1] << 8 if not r[7] >> c & 1 and r[8 + c] else None, r[6] if not r[7] >> 3 + c & 1 and r[8 + c] else None) for c in range(3)]
def compara(k, tipo):
    global mal
    if tipo == "t": nom, o = S.fotos_tema(k); o = o[:1500]; s = corre("t", k + 1, len(o))[0]
    else: nom = S.EFECTOS[k][0]; o = S.fotos_efecto(k); s = corre("e", k, len(o))[0]
    r = [list(map(int, l.split())) for l in s.strip().split("\n")]; dif = 0; ej = None
    for i, (f, g) in enumerate(zip(o, r)):
        a, c = ay(f), oido(g); assert g[7] & 0xC0 == 0x40, "el puerto del teclado"; ru = [x[2] for x in a if x[2] is not None]
        if any(x[:2] != y[:2] or (x[2] is None) != (y[2] is None) for x, y in zip(a, c)) or (ru and g[6] not in ru): dif += 1; ej = ej or (i, a, c)
    return nom, len(o), len(r), dif, ej
for tipo, m in (("t", 8), ("e", len(S.EFECTOS))):
    L = list(E.map(lambda k: compara(k, tipo), range(m))); d = [x for x in L if x[3] or x[1] != x[2]]; mal += len(d); print({"t": "temas", "e": "efectos"}[tipo], "iguales a la partitura:", m - len(d), "de", m, d[:3])
base = corre("t", 1, 0, "x")[1]; print("ciclos de la musica por interrupcion:", *((corre("t", k, 1000, "x")[1] - base) // 1000 for k in range(1, 9)))
def mide(l): z = [corre("m", l, 0, 3)[1]] + [corre("m", l, 300, p)[1] for p in (1, 2, 3)]; return l + 1, *((x - z[0]) // 300 for x in z[1:])
print("ciclos por nivel (reglas, dibujo, todo):", *E.map(mide, (0, 5, 8, 12, 15, 18, 19))); sys.exit(mal > 0)
