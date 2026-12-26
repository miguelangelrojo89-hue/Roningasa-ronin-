"""Musica (musica.py) y efectos para el AY del CPC: 1 MHz, tres canales, un cambio cada 1/50 s.
Cada canal lleva su musica y, por encima, su efecto. Un fotograma son 4 bytes:
  volumen | 16 ruido | 32 sin tono;  ruido;  semitonos;  ajuste de periodo   (musica)
  volumen | 16 ruido | 32 sin tono;  ruido;  periodo bajo;  periodo alto     (efectos)     255 = fin (musica: y adonde vuelve)"""
import os, sys, math
import os
import musica as M
BASE = 24                                            # nota 1 = do1
def periodo(m): return min(4095, max(1, round(1000000 / 16 / (440 * 2 ** ((m - 69) / 12)))))
def con_signo(v): return max(-127, min(127, v)) & 255
def fotogramas(q):
    fijo = max(len(q["vol"]), len(q["ruido"]) + 1, 9); rep = 1
    if len(q["arp"]) > 1: rep = len(q["arp"]) * (6 if q["vib"][0] else 1)
    elif q["vib"][0]: rep = 6; fijo = max(fijo, q["vib"][1] + 1)
    f = []
    for t in range(fijo + rep):
        v = q["vol"][min(t, len(q["vol"]) - 1)]; r = t < len(q["ruido"]); aj = q["cae"] * t * t
        h, ret = q["vib"]
        if h and t > ret: aj += (0, 1, 1, 0, -1, -1)[t % 6] * h
        f.append((v | (16 if r else 0) | (0 if q["tono"] else 32), q["ruido"][t] if r else 0, q["arp"][t % len(q["arp"])] & 255, con_signo(aj)))
    return f, fijo                                   # al acabar vuelve al fotograma "fijo"
# ---------------------------------------------------------------- efectos: (canal, prioridad, fotogramas)
def tono(vols, p0, p1, curva=1.0, ruido=None, mudo=False):
    n = len(vols); o = []
    for i, v in enumerate(vols):
        p = round(p0 + (p1 - p0) * (i / max(1, n - 1)) ** curva); r = None if ruido is None else (ruido[min(i, len(ruido) - 1)])
        o.append((v | (16 if r is not None else 0) | (32 if mudo else 0), r or 0, p & 255, p >> 8))
    return o
def cae(a, n, m=0): return [round(a + (m - a) * i / (n - 1)) for i in range(n)]
def boom(n, fuerza=15, grave=31, p0=300, p1=2600): return tono(cae(fuerza, n), p0, p1, .8, [min(31, 6 + (grave - 6) * i // (n // 2 + 1)) for i in range(n)])
def crujido(n, r0, r1, f=14): return tono(cae(f, n), 0, 0, 1, [round(r0 + (r1 - r0) * i / n) for i in range(n)], True)
A, B, C = 0, 1, 2
def notas(l, f=4, v=14): return sum([tono(cae(v, f, v - 4), periodo(n), periodo(n)) for n in l[:-1]], []) + tono(cae(v, 14), periodo(l[-1]), periodo(l[-1]))
EFECTOS = [
 ("TIRO", [(B, 2, tono([13, 12, 10, 8, 6, 4, 2], 60, 170, .8, [3, 2, 1, 1]))]),
 ("BALA", [(B, 1, tono([9, 8, 6, 4, 2], 150, 260, 1, [5, 4, 3]))]),
 ("SALTO", [(B, 2, tono([10, 12, 12, 11, 10, 8, 6, 4], 420, 150, .7))]),
 ("ROCA", [(B, 2, tono([12, 10, 7, 4], 700, 420, 1, [14, 10, 8, 6]))]),
 ("MONEDA", [(B, 4, tono([14, 13, 11], periodo(88), periodo(88)) + tono(cae(14, 12), periodo(93), periodo(93)))]),
 ("LLAVE", [(B, 6, notas((74, 79, 81, 86, 91), 4))]),
 ("NINJA", [(B, 5, tono(cae(15, 12), 130, 900, 1.2, [2, 5, 9, 14, 18, 24]))]),
 ("MUERTE", [(B, 8, tono(cae(15, 40), 160, 2400, 1.5, [4, 10, 18, 26, 31])), (C, 8, boom(34, 15, 31, 500, 3600))]),
 ("VIDA", [(B, 9, notas((74, 76, 79, 81, 86, 88), 5))]),
 ("NIVEL", [(A, 9, notas((74, 79, 81, 83, 86, 91), 7)), (B, 9, notas((62, 67, 69, 71, 74, 79), 7, 12)), (C, 9, boom(8, 15, 20, 700, 2200) * 3 + boom(26, 15, 31, 700, 3400))]),
 ("OLA", [(B, 3, tono(cae(13, 14, 5), 700, 180, .8, [16, 12, 8, 5, 3]))]),
 ("AVISO", [(B, 5, sum([tono([14] * 3, 300, 260) + tono([14] * 3, 230, 200) for _ in range(5)], []))]),
 ("GOLPE", [(B, 7, tono(cae(15, 22), 90, 1500, 1.4, [3, 8, 14, 20, 28]))]),
 ("FASE", [(B, 8, tono([14] * 10 + cae(14, 16), 900, 130, .8)), (C, 8, boom(40, 15, 31, 500, 3400))]),
 ("CAE", [(A, 9, tono(cae(14, 70), 120, 3900, 1.3)), (B, 9, boom(90, 15, 31, 260, 4000)), (C, 9, boom(70, 15, 24, 700, 3800))]),
 ("GONG", [(C, 8, tono(cae(15, 70), 1500, 1540, 1)), (B, 8, tono(cae(12, 60), 1064, 1080, 1, [12, 8, 4]))]),
 ("MENU", [(B, 2, tono([13, 10, 7, 3], periodo(81), periodo(81)))]), ("ELIGE", [(B, 3, tono([13, 11, 9], periodo(74), periodo(74)) + tono(cae(14, 8), periodo(86), periodo(86)))]),
]
def banco(base):
    """bytes de la musica y los efectos colocados en base; devuelve (datos, simbolos)"""
    b = bytearray(); sim = {}
    aqui = lambda: base + len(b)
    w = lambda v: b.extend((v & 255, v >> 8))
    sim["PER"] = aqui(); w(0)
    for n in range(1, 100): w(periodo(n - 1 + BASE))
    temas = [t() for t in M.TEMAS]; usa = sorted({i for _, _, v in temas for s, _ in v for _, n, i, _ in s if n is not None}); dirs = {}
    for i in usa:
        f, fijo = fotogramas(M.I[i]); dirs[i] = aqui()
        for x in f: b.extend(x)
        b.append(255); w(dirs[i] + 4 * fijo)
    sim["INS"] = aqui()
    for i in usa: w(dirs[i])
    cab = []; frases = {}
    def frase(l):                                    # las frases iguales se guardan una vez
        d = bytearray()
        for dur, n, i, z in l: q = 0 if n is None else (n - BASE + 1) | (128 if z else 0); assert n is None or 1 <= n - BASE + 1 and n - BASE + 13 < 100, n; d.extend((dur, q, 0 if n is None else usa.index(i)))
        d = bytes(d) + b"\0"
        if d not in frases: frases[d] = aqui(); b.extend(d)
        return frases[d]
    for nom, tempo, voces in temas:
        ini = []
        for s, L in voces:
            s = sorted(s, key=lambda e: e[0]); assert L == voces[0][1], (nom, L)
            if s[0][0]: s = [(0, None, None, False)] + s
            l = [((s[k + 1][0] if k + 1 < len(s) else L) - t, n, i, d) for k, (t, n, i, d) in enumerate(s)]; assert all(0 < x[0] < 256 for x in l), (nom, l); mejor = None
            for largo in (16, 32, 64):
                tro = []; t = 0; a = []
                for x in l:
                    if a and t // largo != t0 // largo: tro.append(a); a = []
                    if not a: t0 = t
                    a.append(x); t += x[0]
                tro.append(a); cu = sum(3 * len(y) + 1 for y in {tuple(z) for z in tro}) + 2 * len(tro)
                if not mejor or cu < mejor[0]: mejor = cu, tro
            p = [frase(y) for y in mejor[1]]; ini.append(aqui())
            for x in p: w(x)
            w(0); w(ini[-1])                         # al acabar, vuelta a empezar
        cab.append((tempo, ini))
    sim["TEMAS"] = aqui()
    for tempo, ini in cab: b.append(tempo); [w(x) for x in ini]; b.append(0)          # 8 bytes por tema
    pt = []
    for nom, l in EFECTOS:
        e = []
        for c, p, f in l:
            e.append((c, p, aqui()))
            for x in f: assert all(0 <= y < 256 for y in x), (nom, x); b.extend(x)
            b.append(255)
        pt.append(e)
    dl = []
    for e in pt:
        dl.append(aqui())
        for c, p, d in e: b.extend((c, p)); w(d)
        b.append(255)
    sim["EFE"] = aqui()
    for d in dl: w(d)
    return b, sim
def fotos_tema(k, vueltas=1):
    """el tema k tal como lo toca el CPC: lista de (periodo, volumen, tono, ruido) por canal y fotograma"""
    nom, tempo, voces = M.TEMAS[k](); L = voces[0][1]; o = []; st = [dict(n=None, f=None, k=0, p=0, d=False) for _ in voces]; ev = [{e[0]: e[1:] for e in s} for s, _ in voces]; F = {i: fotogramas(q) for i, q in M.I.items()}
    for t in range(L * tempo * vueltas):
        fr = []
        for c, e in enumerate(st):
            x = ev[c].get(t // tempo % L) if t % tempo == 0 else None
            if x: e.update(n=x[0], f=F.get(x[1]), k=8 if x[2] else 0, d=x[2])
            if e["n"] is None: fr.append((1, 0, False, None)); continue
            f, fijo = e["f"]; v, r, s, aj = f[e["k"]]; e["k"] += 1
            if e["k"] == len(f): e["k"] = fijo
            p = periodo(min(127, e["n"] + (s - 256 if s > 127 else s))) + (aj - 256 if aj > 127 else aj)
            if e["d"]: q = (p - e["p"]) >> 2; e["d"] = q != 0; p = e["p"] + q if e["d"] else p
            e["p"] = p; fr.append((max(1, int(p) & 4095), v & 15, not v & 32, r if v & 16 else None))
        o.append(fr)
    return nom, o
def fotos_efecto(k):
    l = EFECTOS[k][1]; n = max(len(f) for _, _, f in l); o = [[(1, 0, False, None)] * 3 for _ in range(n + 10)]
    for c, _, f in l:
        for t, (v, r, a, b) in enumerate(f): o[t][c] = (max(1, a | b << 8), v & 15, not v & 32, r if v & 16 else None)
    return o
def onda(o, hz=44100):
    import numpy as np
    NIVEL = np.array([0] + [2 ** ((i - 15) / 2) for i in range(1, 16)]); N = 125000 // 50; x = np.arange(N); tot = np.empty(N * len(o), np.float32); fa = [0.] * 3; ru = np.random.default_rng(1).integers(0, 2, 1 << 17); fr = 0.
    for j, f in enumerate(o):
        m = np.zeros(N); rs = [r for *_, r in f if r is not None]; pr = 2 * max(1, rs[-1]) if rs else 0
        if pr: s = ru[((fr + x / pr).astype(int)) & 131071]; fr = (fr + N / pr) % 131072
        for c, (p, v, t, r) in enumerate(f):
            on = ((fa[c] + x / p).astype(int) & 1).astype(float) if t else np.ones(N)
            fa[c] = (fa[c] + N / p) % 2
            if r is not None: on = on * s
            m += on * NIVEL[v]
        tot[j * N:(j + 1) * N] = m
    F = np.fft.rfft(tot); n = len(tot) * hz // 125000; f = np.fft.rfftfreq(len(tot), 1 / 125000); F *= (f > 25) / np.sqrt(1 + (f / 9000) ** 4); return np.fft.irfft(F[:n // 2 + 1], n) * n / len(tot)
def guarda(nom, s):
    import wave, numpy as np
    with wave.open(nom, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes((s / max(1.6, abs(s).max()) * 30000).astype("<i2").tobytes())
def wavs(car, cuales=()):
    os.makedirs(car, exist_ok=True)
    for k in cuales or range(1, len(M.TEMAS) + 1): nom, o = fotos_tema(k - 1); guarda("%s/%d_%s.wav" % (car, k, nom.lower().replace(" ", "_")), onda(o)); print(k, nom, "%.0f s" % (len(o) / 50))
    if not cuales: guarda(car + "/efectos.wav", onda(sum([fotos_efecto(k) for k in range(len(EFECTOS))], [])))
if __name__ == "__main__": d, s = banco(0x4000); print(len(d), {k: hex(v) for k, v in s.items()})
