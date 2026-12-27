"""Cuanta musica se oye por debajo de los efectos de una partida (con teclas al azar). Uso: python3 -B mezcla.py EJECUTABLE_DE_PC [CARPETA para dejar los WAV]"""
import concurrent.futures as cf, os, subprocess, sys, tempfile
AQ = os.path.dirname(os.path.abspath(__file__)); SR = os.environ.get("SRC") or AQ + "/../src"; sys.path.insert(0, SR)
import musica as M, sonido as S
S.escribe(); t = tempfile.mkdtemp(); sh = lambda *a: subprocess.run(a, check=True, cwd=SR, stderr=subprocess.DEVNULL); PASOS = 3000
sh("ca65", "-DPRUEBA", "-o", t + "/sid.o", "sid.s"); sh("cl65", "-t", "sim6502", "-O", "-C", AQ + "/sim.cfg", "-o", t + "/toca", AQ + "/toca.c", t + "/sid.o"); sh("gcc", "-O2", "-w", "-o", t + "/onda", "onda.c", "-lm"); open(t + "/mu", "wb").write(b"".join(m.ljust(8192, b"\x0f") for m in S.muestras()))
def una(a):
    niv, tem = a; e = {}
    for l in subprocess.run([sys.argv[1], str(niv + 3), str(PASOS), str(niv), "efectos"], capture_output=True, text=True).stdout.split("\n"):
        if l[:2] == "E ": f, k = map(int, l[2:].split()); e.setdefault(f, []).append(k)
    n = PASOS; toca = lambda e: subprocess.run(["sim65", t + "/toca", str(tem), str(n), "1", "p"], input=b"".join(bytes([len(e.get(f, []))] + e.get(f, [])) for f in range(n)), capture_output=True).stdout; con, sin = toca(e), toca({}); assert len(con) == len(sin) == 26 * n, (len(con), len(sin)); r = []
    for v in range(3):
        su = oi = 0
        for f in range(n):
            a, b = con[26 * f + 7 * v:][:7], sin[26 * f + 7 * v:][:7]
            if b[4] & 1: su += 1; oi += a[4] & 1 and a[:2] == b[:2]
        r.append(100 * oi // max(1, su))
    if len(sys.argv) > 2:
        os.makedirs(sys.argv[2], exist_ok=True)
        for q, d in (("partida", con), ("sola", sin)): open("%s/%d_%s.wav" % (sys.argv[2], tem, q), "wb").write(subprocess.run([t + "/onda", "1", t + "/mu"], input=d, capture_output=True).stdout)
    return "tema %d, desde el nivel %d: %3d efectos; de la musica se oye, por voces: %s" % (tem, niv, sum(map(len, e.values())), " ".join("%d%%" % x for x in r))
with cf.ThreadPoolExecutor(4) as e: print("\n".join(e.map(una, [(1, 2), (5, 3), (10, 4), (15, 5), (20, 6)])))
