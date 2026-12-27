"""Sonido del Spectrum. 48 K: dos voces por el altavoz, sacadas de la melodia y el bajo de la musica del AY. 128 K: la musica y los efectos del CPC, con los periodos de este AY (1,77 MHz)."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, os.path.join(AQ, "../../cpc/src"))
import sonido as S
VUELTA = 119; HZ = 3500000 / VUELTA                      # ciclos por vuelta del bucle de motor.s
RELOJ = 1773400
def inc(f): return min(0x7EFF, max(1, round(f * 65536 / HZ)))
def nota(m): return 440 * 2 ** ((m - 69) / 12)
BASE = 24
def efecto(l):
    """el canal que manda, sin las colas flojas: (prioridad, una palabra por cincuentavo)"""
    c, p, f = max(l, key=lambda x: (sum(1 for v in x[2] if not v[0] & 32 and v[0] & 15 > 4), len(x[2]))); o = []
    for k, (v, r, a, b) in enumerate(f):
        if v & 15 < 5: break
        per = a | b << 8
        if v & 32 or (v & 16 and k % 2): o.append(0x8000 | 4 + r)           # ruido, o ruido y tono a turnos
        else: o.append(inc(62500 / max(1, per)))
    return p, o
def altavoz():
    """lineas de ensamblador con INC, TEMAS y EFE"""
    o = ["INC:\t.dw " + ",".join("0" if not n else str(inc(nota(n - 1 + BASE))) for n in range(100))]; frases = {}; tam = 200; cab = []
    for nom, tempo, voces in [t() for t in S.M.TEMAS]:
        ini = []
        for k, (s, L) in ((0, voces[0]), (1, voces[2])):
            ev = []
            for t, n, i, _ in sorted(s, key=lambda e: e[0]):
                if n is not None and i in ("caja", "palo", "chas"): continue                          # la percusion aguda no cabe: sigue el bajo
                if n is not None and i in ("taiko", "taikog"): n = 38 if i == "taiko" else 33
                ev.append((t, 0 if n is None else n - BASE + 1))
            if not ev or ev[0][0]: ev = [(0, 0)] + ev
            l = [((ev[j + 1][0] if j + 1 < len(ev) else L) - t, n) for j, (t, n) in enumerate(ev)]; mejor = None; assert all(0 < d < 256 for d, _ in l)
            for largo in (16, 32, 64, 128):
                tro = []; t = 0; a = []
                for x in l:
                    if a and t // largo != t0 // largo: tro.append(a); a = []
                    if not a: t0 = t
                    a.append(x); t += x[0]
                tro.append(a); cu = sum(2 * len(y) + 1 for y in {tuple(z) for z in tro}) + 2 * len(tro)
                if not mejor or cu < mejor[0]: mejor = cu, tro
            for y in mejor[1]: frases.setdefault(tuple(y), "fr%d" % len(frases))
            ini.append([frases[tuple(y)] for y in mejor[1]])
        cab.append((tempo, ini))
    for y, n in frases.items(): o.append("%s:\t.db %s,0" % (n, ",".join("%d,%d" % x for x in y))); tam += 2 * len(y) + 1
    for k, (_, ini) in enumerate(cab):
        for v in (0, 1): o.append("li%d%d:\t.dw %s,0,li%d%d" % (k, v, ",".join(ini[v]), k, v)); tam += 2 * len(ini[v]) + 4
    o.append("TEMAS:"); tam += 5 * len(cab)
    for k, (tempo, _) in enumerate(cab): o.append("\t.db %d\n\t.dw li%d0,li%d1" % (tempo, k, k))
    for k, (nom, l) in enumerate(S.EFECTOS): p, f = efecto(l); o.append("ef%d:\t.db %d\t; %s\n\t.dw %s" % (k, p, nom, ",".join(map(str, f + [0xFFFF])))); tam += 5 + 2 * len(f)
    o.append("EFE:\t.dw " + ",".join("ef%d" % k for k in range(len(S.EFECTOS)))); return o, tam
def ay(base):
    k = RELOJ / 1e6; p0, s0, e0 = S.periodo, S.con_signo, S.EFECTOS
    S.periodo = lambda m: min(4095, max(1, round(RELOJ / 16 / nota(m)))); S.con_signo = lambda v: s0(round(v * k))
    def esc(f): v, r, a, b = f; q = min(4095, round((a | b << 8) * k)); return v, r, q & 255, q >> 8
    S.EFECTOS = [(n, [(c, p, [esc(x) for x in f]) for c, p, f in l]) for n, l in e0]
    try: return S.banco(base)
    finally: S.periodo, S.con_signo, S.EFECTOS = p0, s0, e0
if __name__ == "__main__": print("altavoz", altavoz()[1], "AY", len(ay(0xC200)[0]))
