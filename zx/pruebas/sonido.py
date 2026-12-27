"""Compara, cincuentavo a cincuentavo, lo que toca el Z80 con lo escrito en Python: las dos voces del altavoz (48 K) y los registros del AY (128 K). Uso: sonido.py CINTA"""
from z80 import *
from concurrent.futures import ThreadPoolExecutor
import pitidos as Q
tap = sys.argv[1]; S, m0, (ay, sy), _ = carga(tap); N = 900
def altavoz(t):
    nom, tempo, voces = Q.S.M.TEMAS[t](); o = []
    for v in (voces[0], voces[2]):
        s, L = v; ev = []
        for a, n, i, _ in sorted(s, key=lambda e: e[0]):
            if n is not None and i in ("caja", "palo", "chas"): continue
            ev.append((a, None if n is None else {"taiko": 38, "taikog": 33}.get(i, n)))
        x = []
        for f in range(N + 1):
            p, r = divmod(f, tempo); p %= L; q = [e for e in ev if e[0] <= p]; sig = min([e[0] for e in ev if e[0] > p] + [L]); n = q[-1][1] if q else None
            # las frases se cortan en trozos: el silencio final solo va donde acaba una nota
            x.append(0 if n is None or (r == tempo - 1 and sig == p + 1) else Q.inc(Q.nota(n)))
        o.append(x)
    return list(zip(*o))[:N]
def corre_tema(t):
    m = bytearray(m0); m[0x100:0x120] = (b"\x31\x00\x5d\x3e" + bytes([t + 1]) + b"\xcd" + w(S["_pontema"]) + b"\xf3\xcd" + w(S["_altavoz"]) + b"\x18\xfb").ljust(32, b"\0")
    ia = S["_tics"] + 2; r = corre(m, "break 0x%x\npc 0x100\nrun\n" % S["_altavoz"] + "run\ndump /h rom 0x%x 0x%x 32\n" % (ia, ia + 3) * N, "%s.a%d" % (tap, t)); z = [(b[0] | b[1] << 8, b[2] | b[3] << 8) for b in trozos(r, ia, 4)]
    e = altavoz(t); mal = [k for k, (a, b) in enumerate(zip(z, e)) if a != b]; return "altavoz tema %d: %d pasos, distintos %d %s" % (t + 1, len(z), len(mal), [(k, z[k], e[k]) for k in mal[:2]])
def corre_ay(t, efecto=None):
    m = bytearray(m0); m[0xC000:0xC000 + len(ay)] = ay; a = b"\x31\x00\x5d\x3e" + (bytes([t + 1]) + b"\xcd\x06\xc0" if efecto is None else bytes([efecto]) + b"\xcd\x03\xc0"); m[0x100:0x120] = (a + b"\xcd\x00\xc0\x18\xfb").ljust(32, b"\0")
    R = sy["regs"] if "regs" in sy else AYREGS; n = N if efecto is None else 100
    r = corre(m, "break 0xc000\npc 0x100\nrun\n" + "run\ndump /h rom 0x%x 0x%x 32\n" % (R, R + 10) * n, "%s.y%s%s" % (tap, t, efecto)); z = trozos(r, R, 11)
    k = Q.RELOJ / 1e6; Q.S.periodo = lambda q: min(4095, max(1, round(Q.RELOJ / 16 / Q.nota(q)))); mal = []
    f = Q.S.fotos_tema(t, 3)[1] if efecto is None else Q.S.fotos_efecto(efecto)
    for j, (g, e) in enumerate(zip(z, f)):
        for c, (p, v, tono, ru) in enumerate(e):
            if v == 0: ok = g[8 + c] & 15 == 0 or efecto is not None
            else: ok = g[8 + c] == v and bool(g[7] >> c & 1) == (not tono) and bool(g[7] >> 3 + c & 1) == (ru is None) and (not tono or abs((g[2 * c] | g[2 * c + 1] << 8) - (p if efecto is None else min(4095, round(p * k)))) <= (0 if efecto is None else 1))
            if not ok: mal.append((j, c, e[c], g.hex()))
    return "AY %s: %d pasos, distintos %d %s" % ("tema %d" % (t + 1) if efecto is None else "efecto %d" % efecto, len(z), len(mal), mal[:1])
sg = Q.S.con_signo; Q.S.con_signo = lambda v: sg(round(v * Q.RELOJ / 1e6)); AYREGS = 0xC009 + 48
F = {i: Q.S.fotogramas(q) for i, q in Q.S.M.I.items()}
with ThreadPoolExecutor(4) as e: v = list(e.map(corre_tema, range(8))) + list(e.map(corre_ay, range(8))) + list(e.map(lambda k: corre_ay(0, k), range(18)))
[print(x) for x in v if "distintos 0" not in x or "tema 1" in x]; print(sum("distintos 0" in x for x in v), "de", len(v), "bien")
