"""El codigo del Alice en el simulador de procesador de GDB (sim/m68hc11: el 6811 ejecuta las mismas instrucciones que el 6803), comparado paso a paso con el PC.
No imita al Alice: lo que se manda al EF9345 solo se apunta. prueba.py SIMULADOR CARPETA [pasos]  |  prueba.py SIMULADOR CARPETA foto NIVEL PASOS [x: a la puerta cada 512]  |  prueba.py SIMULADOR CARPETA medir"""
import os, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../src"); import build as B
SIM, T = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(T, exist_ok=True)
def haz(nom, n0, pasos, salta, nn=19, modo=1):
    m, s, t = B.ensambla(modo, "NPASOS = %d\nSALTA = %d\n" % (pasos, salta) + open(AQ + "/apuntes.s").read(), nom, nn, n0); assert not any(0x5400 <= a < 0x9400 for a in m); d = T + "/" + nom; os.makedirs(d, exist_ok=True); o = []; k = sorted(m); i = 0
    while i < len(k):
        a = k[i]; b = [m[a]]; i += 1
        while i < len(k) and k[i] == a + len(b) and len(b) < 28: b.append(m[k[i]]); i += 1
        q = bytes([len(b) + 3, a >> 8, a & 255] + b); o.append("S1" + q.hex().upper() + "%02X" % (~sum(q) & 255))
    q = bytes([3, B.INI >> 8, 0]); o.append("S9" + q.hex().upper() + "%02X" % (~sum(q) & 255)); open(d + "/p.s", "w").write("\n".join(o) + "\n"); return d
def corre(d):
    f = open(d + "/sal", "w+b"); return subprocess.Popen([SIM, "--target", "srec", "--architecture", "m68hc11", "p.s"], cwd=d, stdin=f, stdout=open(d + "/log", "w"), stderr=subprocess.STDOUT)
if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "foto":
        n, p = int(sys.argv[4]), int(sys.argv[5]); d = haz("f%d_%d" % (n, p), n - 1, p, int(len(sys.argv) > 6)); corre(d).wait(); print(d, os.path.getsize(d + "/sal"), open(d + "/log").read()); sys.exit()
    if len(sys.argv) > 3 and sys.argv[3] == "medir":
        for n in range(19):
            d = haz("m%d" % n, n, 3000, 0, 19, 2); corre(d).wait(); z = open(d + "/sal", "rb").read()[:-16864]; q = [z[i] << 8 | z[i + 1] for i in range(0, len(z), 2)][34:]; print("nivel %2d: %4d cuadros, media %5d ciclos, el peor %5d; se pasan de 40000: %d" % (n + 1, len(q), sum(q) // len(q), max(q), sum(x > 40000 for x in q)))
        sys.exit()
    pasos = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
    if not os.path.exists(T + "/orig"): subprocess.run([sys.executable, "-B", AQ + "/../../oric/pruebas/pc.py", T + "/orig"], check=True)
    subprocess.run(["gcc", "-O1", "-g", "-w", "-include", "string.h", "-I" + T + "/orig.d", AQ + "/pc.c", "-o", T + "/pc"], check=True); mal = 0
    q = [(n, haz("n%d" % n, n, pasos, 1)) for n in range(0, 19, 3)]; r = [(n, d, corre(d)) for n, d in q]
    for n, d, p in r:
        try: p.wait(100)
        except subprocess.TimeoutExpired: p.kill(); print("nivel %d: se queda colgado" % (n + 1))
        z = open(d + "/sal", "rb").read(); x = subprocess.run([T + "/pc", str(n), "1"], input=z[:max(0, len(z) - 16864) if p.returncode == 0 else len(z)], capture_output=True); mal |= x.returncode; print(x.stdout.decode().strip(), x.stderr.decode()[-300:], open(d + "/log").read()[-200:], len(z))
    sys.exit(mal)
