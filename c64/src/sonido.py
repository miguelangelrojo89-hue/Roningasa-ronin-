"""Datos para sid.s: tablas de notas y de filtro, instrumentos, partituras, efectos y muestras -> siddatos.inc
Uso: python3 sonido.py CARPETA [segundos]   (pasa los temas y los efectos a WAV: toca el reproductor de verdad en sim65 y la onda la hace onda.c)"""
import math, os, sys
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import musica as M
from musica import T, S, P, N, R, Y
RELOJ = 985248; BASE = 12                              # nota 1 = midi 13
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def frec(m): return min(65535, round(hz(m) * 16777216 / RELOJ))
# ---------------------------------------------------------------- efectos: {voz: (prioridad, AD, SR, [(onda, ancho, nota midi)...])}, voz 3 = muestra
def barre(o, n, a, b, w=8, w2=None, c=1.0): return [(o, round(w + ((w if w2 is None else w2) - w) * i / max(1, n - 1)), a + (b - a) * (i / max(1, n - 1)) ** c) for i in range(n)]
def suelta(l, n):                                      # deja sonar la caida con la ultima onda
    o, w, m = l[-1]; return l + [(o & 0xFE, w, m)] * n
def notas(l, f, o=P, w=6, cola=14):
    q = []
    for n in l: q += [(o, w + i % 3, n) for i in range(f - 1)] + [(o & 0xFE, w, n)]
    return suelta(q[:-1] + [(o, w, l[-1])] * 3, cola)
def boom(n, a=70, b=22, cada=3): return suelta([(N if i % cada else T, 8, a + (b - a) * i / n if i % cada == 0 else a + 14 - (a - b) * .6 * i / n) for i in range(n)], 6)
def alarma(k): return sum([barre(P, 5, 74, 86, 3, 9) + barre(P, 4, 86, 78, 9, 3) for _ in range(k)], [])
# la voz 4 es la que menos moleste a la musica en ese momento. Los que mas se repiten son lo mas cortos posible
E_ = [
 ("TIRO", {4: (2, 0x04, 0x04, [(N, 8, 104), (S, 8, 98), (S, 8, 84), (N, 8, 96)])}),
 ("BALA", {4: (1, 0x04, 0x05, suelta(barre(N, 2, 92, 88) + barre(P, 3, 74, 60, 3), 1))}),
 ("SALTO", {4: (2, 0x16, 0x66, suelta(barre(P, 6, 57, 81, 3, 9, .8), 2))}),
 ("ROCA", {4: (2, 0x05, 0x05, suelta([(N, 8, 70), (T, 8, 50), (N, 8, 62), (T, 8, 44)], 1))}),
 ("MONEDA", {4: (4, 0x08, 0x88, suelta([(P, 5, 83)] * 3 + [(P, 7, 88 + 12 * (i % 4 == 3)) for i in range(7)], 9))}),
 ("LLAVE", {1: (6, 0x09, 0x89, notas((74, 79, 81, 86, 91, 93), 4, cola=18)), 0: (6, 0x09, 0x69, [(P & 0xFE, 4, 74)] * 3 + notas((74, 79, 81, 86, 91, 93), 4, T, cola=18))}),
 ("NINJA", {4: (5, 0x07, 0x78, suelta([(N, 8, 100), (S, 8, 88), (N, 8, 90)] + sum([[(S, 8, 84 - 5 * i), (N, 8, 86 - 4 * i)] for i in range(5)], []), 5))}),
 ("MUERTE", {1: (8, 0x0A, 0xAA, suelta(barre(S | Y, 30, 86, 38, c=.8), 14)), 2: (8, 0x0A, 0x9B, boom(30, 60, 20)), 3: 2}),
 ("VIDA", {4: (9, 0x09, 0x89, notas((74, 76, 79, 81, 86, 88, 91), 5, cola=20))}),
 ("NIVEL", {0: (9, 0x19, 0xA9, notas((74, 79, 81, 83, 86, 91), 7, P, 5, 24)), 1: (9, 0x19, 0xA9, notas((67, 71, 74, 79, 78, 83), 7, P, 7, 24)), 2: (9, 0x09, 0x9A, notas((43, 50, 43, 50, 38, 43), 7, S, 8, 24)), 3: 2}),
 ("OLA", {4: (3, 0x18, 0x78, suelta(barre(N, 10, 78, 98, c=.6), 6))}),
 ("AVISO", {4: (5, 0x08, 0xC6, suelta(alarma(4), 4))}),
 ("GOLPE", {1: (7, 0x08, 0x99, suelta([(N, 8, 96)] + barre(S | Y, 14, 91, 50, c=.7), 8)), 3: 1}),
 ("FASE", {1: (8, 0x1A, 0xAA, suelta(barre(S | Y, 26, 50, 98), 14)), 2: (8, 0x0A, 0x9B, boom(26, 64, 24)), 3: 2}),
 ("CAE", {0: (9, 0x0B, 0xAC, suelta(barre(P, 66, 91, 26, 3, 12), 20)), 1: (9, 0x0B, 0xBC, suelta(barre(S | Y, 70, 96, 30, c=.6), 24)), 2: (9, 0x0B, 0xBC, boom(70, 64, 16, 4)), 3: 3}),
 ("GONG", {1: (8, 0x0C, 0x0C, [(T, 8, 58.3 - i * .002) for i in range(96)]), 2: (8, 0x0C, 0x0C, [(N, 8, 70)] + [(T | R, 8, 45 + .05 * math.sin(i / 5)) for i in range(95)]), 3: 3}),
 ("MENU", {4: (2, 0x06, 0x06, suelta([(P, 4, 81), (P, 6, 81), (P, 8, 81)], 3))}),
 ("ELIGE", {4: (3, 0x08, 0x78, suelta([(P, 5, 74)] * 3 + [(P, 7, 86)] * 4, 9))}),
]
EFECTOS = [(n, None) for n, _ in E_]
# ---------------------------------------------------------------- muestras de 4 kHz: un parche grave que cae, golpe de piel y, en el gong, parciales de metal
def muestras():
    fs = RELOJ / 246; ru = np.random.default_rng(7); o = []
    def tambor(pag, f0, f1, cae, piel):
        n = pag * 256; t = np.arange(n) / fs; f = f1 + (f0 - f1) * np.exp(-t * 28); x = np.sin(2 * np.pi * np.cumsum(f) / fs) * np.exp(-t * cae); x += piel * ru.normal(0, .5, n) * np.exp(-t * 90); return x
    def gong(pag):
        n = pag * 256; t = np.arange(n) / fs; x = sum(a * np.sin(2 * np.pi * f * t + 3 * p) * np.exp(-t * d) for p, (f, a, d) in enumerate(((98, 1, 1.6), (146, .8, 2), (207, .7, 2.4), (291, .6, 3), (398, .5, 3.6), (533, .4, 4.5), (742, .3, 6), (1010, .25, 8)))); x[:80] *= np.linspace(.2, 1, 80); return x + .4 * ru.normal(0, .5, n) * np.exp(-t * 30)
    err = 0
    for x in (tambor(4, 190, 78, 14, .6), tambor(6, 150, 52, 9, .7), gong(14)):
        n = len(x); x = x / abs(x).max(); s = np.minimum(1, np.arange(n) / 24) * np.minimum(1, (n - np.arange(n)) / 200); env = np.convolve(abs(x), np.ones(120) / 120, "same"); env = np.minimum(1, env * 1.9)
        y = 15 - 5 * s * (env - np.minimum(env, abs(x)) * np.sign(x)); q = np.zeros(n, np.uint8); e = 0.
        for i in range(n): v = min(15, max(0, y[i] + e)); q[i] = round(v); e = v - q[i]
        o.append(q.tobytes())
    return o
# ---------------------------------------------------------------- banco
def corte(modelo):
    """corte del filtro en semitonos midi -> $D416. En el 8580 es casi recto (12 kHz arriba); el 6581 se queda sordo por abajo y sube de golpe"""
    o = []
    for m in range(128):
        f = hz(m)
        if modelo == 0: v = f / 12000 * 255
        else:
            xs = [200, 230, 300, 480, 900, 1800, 3600, 6200, 9500, 14000]; ys = [0, 40, 64, 84, 104, 126, 150, 176, 208, 255]; v = np.interp(math.log(max(f, 200)), [math.log(x) for x in xs], ys)
        o.append(min(255, max(0, round(v))))
    return bytes(o)
def banco():
    o = []; tam = {}
    def db(nom, b, n=24): b = list(b); assert all(0 <= x < 256 for x in b), (nom, b); tam[nom] = len(b); o.append(nom + ":"); [o.append("\t.byte " + ",".join(map(str, b[i:i + n]))) for i in range(0, len(b), n)]
    fr = [0] + [frec(n + BASE) for n in range(1, 112)]; db("notl", [x & 255 for x in fr]); db("noth", [x >> 8 for x in fr]); db("c8580", corte(0)); db("c6581", corte(1))
    temas = [t() for t in M.TEMAS]; usa = sorted({i for _, _, v in temas for s, _ in v for _, n, i, _ in s if n is not None}); wc, wn, vistas, fil = [], [], {}, []; c = {k: [] for k in "ond cor vho vre pul pve pmi pma fil ad sr dig".split()}
    for i in usa:
        q = M.I[i]; k = (tuple(q["onda"]), q["vuelve"])
        if k not in vistas:
            p = len(wc); vistas[k] = p
            for f, n in q["onda"]: wc.append(f); wn.append(n if n < 900 else 128 | (n - 1000 - BASE))
            wc.append(255); wn.append(p + q["vuelve"])
        f = 0
        if q["filtro"]:
            if q["filtro"] not in fil: fil.append(q["filtro"])
            f = fil.index(q["filtro"]) + 1
        w = dict(ond=vistas[k], cor=q["corta"], vho=q["vib"][0], vre=q["vib"][1], pul=q["pulso"][0], pve=q["pulso"][1], pmi=q["pulso"][2], pma=q["pulso"][3], fil=f, ad=q["ad"], sr=q["sr"], dig=q["mues"])
        for a, b in w.items(): c[a].append(b)
    db("w_ct", wc); db("w_no", wn); assert len(wc) < 256
    for a, b in c.items(): db("i_" + a, b)
    db("f_res", [r << 4 for _, r, *_ in fil]); db("f_mod", [m << 4 for m, *_ in fil]); db("f_ini", [x[2] for x in fil]); db("f_fin", [x[3] for x in fil]); db("f_vel", [x[4] for x in fil])
    frases = {}; cab = []
    def frase(l):
        d = bytearray()
        for dur, n, i, z in l: q = 0 if n is None else (n - BASE) | (128 if z else 0); assert n is None or 1 <= n - BASE < 92, n; d.extend((dur, q, 0 if n is None else usa.index(i)))
        d = bytes(d) + b"\0"
        if d not in frases: frases[d] = "fr%d" % len(frases); db(frases[d], d)
        return frases[d]
    for k, (nom, tempo, voces) in enumerate(temas):
        for v, (s, L) in enumerate(voces):
            s = sorted(s, key=lambda e: e[0]); assert L == voces[0][1], (nom, L)
            if s[0][0]: s = [(0, None, None, False)] + s
            l = [((s[j + 1][0] if j + 1 < len(s) else L) - t, n, i, d) for j, (t, n, i, d) in enumerate(s)]; assert all(0 < x[0] < 256 for x in l), (nom, l); mejor = None
            for largo in (16, 32, 64, 128):
                tro = []; t = 0; a = []
                for x in l:
                    if a and t // largo != t0 // largo: tro.append(a); a = []
                    if not a: t0 = t
                    a.append(x); t += x[0]
                tro.append(a); cu = sum(3 * len(y) + 1 for y in {tuple(z) for z in tro}) + 2 * len(tro)
                if not mejor or cu < mejor[0]: mejor = cu, tro
            p = [frase(y) for y in mejor[1]]; o.append("ol%d_%d:" % (k, v)); o.append("\t.word " + ",".join(p + ["0", "ol%d_%d" % (k, v)])); tam["ol%d_%d" % (k, v)] = 2 * len(p) + 4
        cab.append("\t.byte 0,%d\n" % tempo)
    o.append("temas:"); [o.append("\t.byte %d\n\t.word ol%d_0,ol%d_1,ol%d_2\n\t.byte 0" % (t[1], k, k, k)) for k, t in enumerate(temas)]; dl = []
    for k, (nom, e) in enumerate(E_):
        r = []
        for v in (0, 1, 2, 4):
            if v not in e: continue
            pr, ad, sr, f = e[v]; b = [ad, sr]
            for w, a, m in f: q = frec(m); b += [w, a, q & 255, q >> 8]
            db("ef%d_%d" % (k, v), b + [255]); r.append("%d,%d,<ef%d_%d,>ef%d_%d" % (v, pr, k, v, k, v))
        if 3 in e: r.append("3,%d" % e[3])
        dl.append("el%d:\t.byte %s,255" % (k, ",".join(r)))
    o += dl; o.append("efel:\t.byte " + ",".join("<el%d" % k for k in range(len(E_)))); o.append("efeh:\t.byte " + ",".join(">el%d" % k for k in range(len(E_))))
    ms = muestras(); o.append("m_ini:\t.byte " + ",".join(">mu%d" % k for k in range(len(ms)))); o.append("m_fin:\t.byte " + ",".join(">(mu%d+%d)" % (k, len(m)) for k, m in enumerate(ms))); o.append('\t.segment "MUESTRAS"\n\t.align 256')
    for k, m in enumerate(ms): db("mu%d" % k, m, 64)
    return "; generado por sonido.py\n" + "\n".join(o) + "\n", tam
def escribe():
    t, tam = banco(); f = os.path.join(AQ, "siddatos.inc")
    if not os.path.exists(f) or open(f).read() != t: open(f, "w").write(t)
    return tam
def wavs(car, seg=0):
    """el reproductor de verdad, en el simulador del 6502 de cc65, y de ahi al sintetizador de onda.c"""
    import subprocess, tempfile, wave
    escribe(); t = tempfile.mkdtemp(); os.makedirs(car, exist_ok=True); sh = lambda *a: subprocess.run(a, check=True, cwd=AQ)
    sh("ca65", "-DPRUEBA", "-o", t + "/sid.o", "sid.s"); sh("cl65", "-t", "sim6502", "-O", "-C", AQ + "/../pruebas/sim.cfg", "-o", t + "/toca", AQ + "/../pruebas/toca.c", t + "/sid.o"); sh("gcc", "-O2", "-o", t + "/onda", "onda.c", "-lm"); mu = b"".join(m.ljust(8192, b"\x0f") for m in muestras()); open(t + "/mu", "wb").write(mu)
    ps = []; ts = [q() for q in M.TEMAS]
    for k in range(len(M.TEMAS) + 1):
        nom = "efectos" if not k else "%d_%s" % (k, ts[k - 1][0].lower().replace(" ", "_")); n = 0 if not k else ts[k - 1][1] * ts[k - 1][2][0][1]; n = min(n, int(seg) * 50) if seg and k else n
        for mo in (1, 0): ps.append((nom, subprocess.Popen("sim65 toca %d %d %d | ./onda %d mu > '%s/%s_%s.wav'" % (k, n, mo, mo, os.path.abspath(car), nom, ("8580", "6581")[mo]), shell=True, cwd=t)))
        while sum(p.poll() is None for _, p in ps) >= 4: ps[[p.poll() is None for _, p in ps].index(True)][1].wait()
    for n, p in ps: assert p.wait() == 0, n
if __name__ == "__main__":
    if len(sys.argv) > 1: wavs(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 0)
    tam = escribe(); print(sum(tam.values()), "bytes; muestras", sum(v for k, v in tam.items() if k.startswith("mu")), "frases", sum(v for k, v in tam.items() if k[:2] in ("fr", "ol")), "efectos", sum(v for k, v in tam.items() if k[:2] == "ef"))
