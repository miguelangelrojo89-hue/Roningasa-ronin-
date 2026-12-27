"""El juego compilado para el 6502, en sim65, contra el mismo juego compilado para el PC: tienen que salir las mismas sumas (estado, pantalla y sprites). Uso: python3 -B sim.py EJECUTABLE_DE_PC [PASOS]"""
import os, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; pc = os.path.abspath(sys.argv[1]); n = sys.argv[2] if len(sys.argv) > 2 else "200"; T = os.environ.get("DONDE") or tempfile.mkdtemp()
def sh(*a): r = subprocess.run(a, cwd=SR, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr
sh("cc65", "-t", "sim6502", "-Oirs", "-Cl", "--codesize", "120", "-I" + SR, "-I" + AQ, "-o", T + "/s.s", AQ + "/sim.c"); sh("ca65", "-o", T + "/s.o", T + "/s.s"); sh("ca65", "-DPRUEBA", "-o", T + "/m.o", "motor.s"); sh("ca65", "-o", T + "/u.o", AQ + "/mudo.s"); sh("ld65", "-C", AQ + "/sim.cfg", "-m", T + "/mapa", "-o", T + "/sim", T + "/s.o", T + "/m.o", T + "/u.o", "sim6502.lib")
ps = []; mal = 0
for a, b in ((0, 5), (5, 10), (10, 15), (15, 20)): ps.append((a, subprocess.Popen(["sim65", T + "/sim", str(a), str(b), n], stdout=subprocess.PIPE, text=True), subprocess.run([pc, "guion", str(a), str(b), n], capture_output=True, text=True).stdout))
for a, p, q in ps:
    r = p.communicate()[0]
    if r == q: print("niveles %d-%d: iguales (%d sumas)" % (a + 1, a + 5, len(q.split("\n")) - 1)); continue
    mal = 1; x, y = r.split("\n"), q.split("\n"); print("DISTINTO desde", a, next(((i, u, v) for i, (u, v) in enumerate(zip(x + ["fin"], y + ["fin"])) if u != v), None))
r = subprocess.run(["sim65", T + "/sim", "i"], capture_output=True, text=True); print(r.stdout.strip()); sys.exit(mal or r.returncode)
