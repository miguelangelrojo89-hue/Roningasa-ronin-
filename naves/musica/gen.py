"""Musica espacial para la QSound: seis temas propios y un simulador del chip AY-3-8910 que los pasa a WAV.
Uso: python3 gen.py CARPETA [numero...]
Tres canales, un solo generador de ruido, volumen de 4 bits y un cambio de registros cada 1/50 s: nada que el chip no haga.
Notas: "A4:4" = la4 durante 4 pasos (semicorcheas), "-:4" = silencio, "~C5:4" = llega deslizando."""
import os, re, sys, wave
import numpy as np
RELOJ = 750000
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(n):
    m = re.fullmatch(r"([A-G])([#b]?)(\d)", n); return SEMI[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * int(m[3]) + 12
def periodo(m): return min(4095, max(1, round(RELOJ / 16 / (440 * 2 ** ((m - 69) / 12)))))
# instrumento: volumen por fotograma (el ultimo se mantiene), arpegio en semitonos (se repite), vibrato (hondo, retardo), ruido, caida de tono
def ins(vol, arp=(0,), vib=(0, 0), ruido=(), cae=0, tono=True): return dict(vol=vol, arp=arp, vib=vib, ruido=ruido, cae=cae, tono=tono)
baja = lambda a, b, n: [round(a + (b - a) * i / (n - 1)) for i in range(n)]
I = {
 "campana": ins([14, 13] + baja(12, 0, 30)), "eco": ins([8, 7] + baja(7, 0, 24)),
 "arp": ins([13, 12, 11, 10, 9, 8, 7, 6, 6, 5, 5, 4]), "arpeco": ins([7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2]),
 "bajo": ins([14, 14, 13, 12, 12, 11, 11, 10, 10, 9]), "bajoc": ins([14, 13, 12, 10, 8, 6, 4, 2, 0]),
 "colchon": ins(baja(3, 10, 24) + [10]), "hondo": ins(baja(6, 12, 14) + [12]),
 "voz": ins([10, 12, 13, 13, 13, 12], vib=(1, 14)), "flauta": ins(baja(5, 12, 8) + [12], vib=(2, 12)),
 "metal": ins([11, 14, 14, 13, 13, 12], vib=(1, 20)), "koto": ins([15, 13, 12, 11, 10, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]),
 "menor": ins(baja(5, 10, 10) + [10], arp=(0, 3, 7)), "mayor": ins(baja(5, 10, 10) + [10], arp=(0, 4, 7)),
 "menorc": ins([12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0], arp=(0, 3, 7)), "mayorc": ins([12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0], arp=(0, 4, 7)),
 "bombo": ins([15, 15, 14, 12, 9, 5, 0], cae=5), "caja": ins([14, 12, 10, 8, 6, 4, 2, 0], ruido=(9,) * 7, cae=2),
 "plato": ins([9, 5, 2, 0], ruido=(2,) * 3, tono=False), "viento": ins(baja(1, 7, 40) + baja(7, 0, 40), ruido=tuple(baja(28, 10, 40) + baja(10, 28, 40)), tono=False),
}
def linea(inst, txt):
    """texto -> [(paso, nota|None, instrumento, desliza)], largo"""
    s, t = [], 0
    for w in txt.replace("|", " ").split():
        n, d = w.split(":"); d = int(d); des = n[0] == "~"; n = n.lstrip("~"); i = inst
        if "@" in n: n, i = n.split("@")
        s.append((t, None if n == "-" else midi(n), i, des)); t += d
    return s, t
def une(*ps):
    s, t = [], 0
    for e, l in ps: s += [(a + t, *r) for a, *r in e]; t += l
    return s, t
def rep(p, n): return une(*[p] * n)
def sube(p, k, inst=None): return [(a, n if n is None else n + k, inst or i, d) for a, n, i, d in p[0]], p[1]
def eco(p, r, inst, oct=0):                          # mismo dibujo, r pasos tarde y mas flojo: da profundidad con un solo canal
    s, l = p; return [(0, None, inst, False)] + sorted([((a + r), n if n is None else n + oct, inst, d) for a, n, _, d in s if a + r < l], key=lambda x: x[0]), l
def dibuja(notas, orden, inst, paso=2):              # arpegio: notas del acorde en un orden dado
    n = notas.split(); return [(i * paso, midi(n[int(c)]), inst, False) for i, c in enumerate(orden)], len(orden) * paso
def bat(txt):                                        # B bombo, C caja, P plato, . sigue sonando lo anterior; o nota de bajo entre medias
    s, t = [], 0
    for w in txt.split():
        if w == ".": pass
        elif w == "B": s.append((t, midi("C3"), "bombo", False))
        elif w == "C": s.append((t, midi("G3"), "caja", False))
        elif w == "P": s.append((t, midi("C4"), "plato", False))
        elif w == "-": s.append((t, None, "bajoc", False))
        else: s.append((t, midi(w), "bajoc", False))
        t += 1
    return s, t
# ------------------------------------------------------------------ los temas
def orbita():
    ac = ["A3 E4 B4 C5 E5", "F3 C4 A4 C5 E5", "D3 A3 F4 A4 E5", "E3 B3 G4 B4 D5"]
    a = une(*[rep(dibuja(x, "01234321", "arp"), 2) for x in ac]); a = rep(a, 2)
    mel = linea("campana", "E5:12 B5:4 | A5:16 | C6:12 A5:4 | G5:16 | A5:12 E5:4 | F5:8 D5:8 | G5:8 F#5:8 | E5:16")
    b = une(eco((a[0][:len(a[0]) // 2], 128), 3, "arpeco"), sube(mel, 0))
    c = rep(linea("hondo", "A2:32 F2:32 D2:32 E2:32"), 2)
    return "Orbita", "tranquila, flotando", 7, (a, b, c)
def hiper():
    def bajo(n): o = n[:-1] + str(int(n[-1]) + 1); return bat(f"B {n} {o} {n} C {n} {o} {n} B {n} {o} {n} C {n} {o} {o}")
    c = rep(une(*[rep(bajo(n), 2) for n in ("E2", "C2", "G2", "D2")]), 2)
    pa = "02132313" * 1
    a1 = une(*[rep(dibuja(x, "0213231302132313", "arp", 1), 2) for x in ("E4 G4 B4 E5", "E4 G4 C5 E5", "D4 G4 B4 D5", "D4 F#4 A4 D5")])
    m = linea("metal", "E5:6 B5:6 A5:4 | G5:4 F#5:4 E5:8 | G5:6 C6:6 B5:4 | A5:4 G5:4 E5:8 | D5:6 G5:6 B5:4 | D6:12 B5:4 | A5:6 F#5:6 D5:4 | F#5:8 A5:8")
    m2 = linea("metal", "B5:6 E6:6 D6:4 | B5:4 A5:4 G5:8 | C6:6 E6:6 D6:4 | C6:4 B5:4 G5:8 | B5:6 D6:6 G6:4 | D6:12 B5:4 | A5:6 D6:6 F#6:4 | E6:4 D6:4 A5:8")
    return "Hiperespacio", "rapida y heroica", 6, (une(m, m2), rep(a1, 2), c)
def nebulosa():
    a = linea("flauta", "-:8 A4:8 | ~E5:16 | ~D#5:8 ~C#5:8 | ~B4:16 | -:8 B4:8 | ~F#5:16 | ~E5:8 ~C#5:8 | ~D5:16 | -:4 A5:12 | ~G#5:8 ~E5:8 | ~F#5:16 | ~D#5:8 ~B4:8 | C#5:8 ~D5:8 | ~F5:16 | ~E5:16 | ~E5:16")
    b = linea("mayor", "A3:32 B3:32 A3:32 D4@mayor:32 A3:32 B3:32 D4:16 D4@menor:16 A3:32")
    c = linea("hondo", "A2:32 A2:32 A2:32 D2:32 A2:32 B2:32 D2:16 D2:16 A2:24 -:2 C4@viento:6")
    return "Nebulosa", "misteriosa, voz de ciencia ficcion antigua", 6, (a, b, c)
def flota():
    r1 = "C . . C C . C . C . . C C C C ."
    def ba(n): q = n[:-1] + str(int(n[-1]) + 1); return bat(f"{n} . {n} C {n} . C . {n} . {q} C {n} C C C")
    c = une(*[rep(ba(n), 2) for n in ("D2", "Bb2", "G2", "A2", "D2", "Bb2", "C2", "A2")])
    a = linea("metal", "D4:6 D4:2 A4:8 | F4:4 E4:4 D4:8 | Bb4:6 Bb4:2 D5:8 | C5:4 Bb4:4 F4:8 | G4:6 G4:2 Bb4:8 | D5:8 Bb4:8 | A4:12 C#5:4 | E5:16 | F5:6 E5:2 D5:8 | A4:4 D5:4 F5:8 | D5:6 F5:2 Bb5:8 | A5:4 F5:4 D5:8 | G5:6 F5:2 E5:8 | C5:4 E5:4 G5:8 | A5:12 G5:4 | E5:8 C#5:8")
    b = linea("metal", "A3:8 F4:8 | D4:8 A3:8 | F4:8 Bb4:8 | F4:8 D4:8 | D4:8 G4:8 | Bb4:8 G4:8 | E4:12 A4:4 | C#5:16 | D5:8 A4:8 | F4:8 D5:8 | Bb4:8 D5:8 | F5:8 Bb4:8 | E5:8 C5:8 | G4:8 E5:8 | E5:12 C#5:4 | A4:16")
    return "Flota de combate", "marcial, con redobles", 6, (a, (([(t, n, i, d) for t, n, i, d in b[0]]), b[1]), c)
def pulsar():
    def ri(n): o = n[:-1] + str(int(n[-1]) + 1); return bat(f"B . {n} {o} B P {n} {o} B . {n} {o} B P C {o}")
    c = rep(une(*[rep(ri(n), 2) for n in ("C2", "Ab2", "F2", "G2")]), 2)
    ac = linea("menorc", "-:2 C4:3 C4:3 C4:4 C4:4 " * 2 + ("-:2 Ab3@mayorc:3 Ab3@mayorc:3 Ab3@mayorc:4 Ab3@mayorc:4 " * 2) + "-:2 F4:3 F4:3 F4:4 F4:4 " * 2 + "-:2 G4@mayorc:3 G4@mayorc:3 G4@mayorc:4 G4@mayorc:4 " * 2)
    s = une(*[rep(dibuja(x, "0120312001203123", "arp", 1), 2) for x in ("C4 G4 C5 Eb5", "C4 Ab4 C5 Eb5", "C4 F4 Ab4 C5", "B3 D4 G4 B4")])
    m = linea("voz", "G5:12 F5:4 | Eb5:8 C5:8 | Eb5:12 F5:4 | Ab5:16 | C6:12 Ab5:4 | G5:8 F5:8 | D5:8 G5:8 | B5:16")
    return "Pulsar", "electronica, para bailar", 6, (une(s, m), une(ac, s), c)
def ronin():
    # escala hirajoshi de la: la si do mi fa
    a = linea("koto", "A4:4 B4:2 C5:2 E5:8 | F5:4 E5:4 C5:4 B4:4 | A4:4 C5:4 B4:4 E4:4 | A4:16 | E5:4 F5:2 A5:2 B5:8 | C6:4 B5:4 A5:4 F5:4 | E5:4 F5:4 E5:4 C5:4 | B4:16")
    f = linea("flauta", "A5:12 B5:4 | ~C6:12 B5:4 | A5:8 ~F5:8 | ~E5:16 | F5:8 ~A5:8 | E5:8 C5:8 | B4:8 ~C5:4 ~B4:4 | A4:16")
    d = une(*[rep(dibuja(x, "01232123", "arp"), 2) for x in ("A3 E4 A4 C5", "F3 C4 F4 A4", "A3 E4 A4 C5", "E3 B3 E4 B4")][:4])
    b = une(eco(a, 3, "eco"), d)
    c1 = lambda n: bat(f"B . . {n} . . B . {n} . . . C . P .")
    c = une(*[c1(n) for n in ("A2", "F2", "A2", "A2", "E2", "F2", "A2", "E2", "A2", "A2", "F2", "F2", "A2", "A2", "E2", "A2")])
    return "Ronin de las estrellas", "aire japones en el espacio", 7, (une(a, f), b, c)
TEMAS = [orbita, hiper, nebulosa, flota, pulsar, ronin]
# ------------------------------------------------------------------ reproductor: tema -> 14 registros por fotograma
def registros(tempo, voces, vueltas=1):
    L = voces[0][1]; assert all(v[1] == L for v in voces), [v[1] for v in voces]
    st = [dict(n=None, i=None, t=0, p=0.) for _ in voces]; out = []
    ev = [{} for _ in voces]
    for k, (s, _) in enumerate(voces):
        for a, n, i, d in s: ev[k][a] = (n, i, d)
    for f in range(L * tempo * vueltas):
        r = [0] * 11; mez = 0; rui = None
        for k, e in enumerate(st):
            if f % tempo == 0 and (x := ev[k].get(f // tempo % L)):
                e.update(n=x[0], i=x[1], t=0 if not x[2] else 8, d=x[2])
                if x[0] is not None and not x[2]: e["p"] = float(periodo(x[0]))
            v, ton, rd = 0, 0, 0
            if e["n"] is not None:
                q = I[e["i"]]; t = e["t"]; v = q["vol"][min(t, len(q["vol"]) - 1)]; fin = periodo(e["n"])
                if e.get("d"): e["p"] += (fin - e["p"]) / 5; p = e["p"]                                   # deslizamiento
                else: p = periodo(e["n"] + q["arp"][t % len(q["arp"])]) + q["cae"] * t * t
                h, ret = q["vib"]
                if h and t > ret: p += max(1, p * h / 220) * (0, 1, 1, 0, -1, -1)[t % 6]
                p = min(4095, max(1, round(p))); r[2 * k], r[2 * k + 1] = p & 255, p >> 8; ton = q["tono"]
                if t < len(q["ruido"]): rd = 1; rui = q["ruido"][t]
                e["t"] += 1
            r[8 + k] = v; mez |= (0 if ton else 1 << k) | (0 if rd else 8 << k)
        r[7] = mez; r[6] = rui if rui is not None else 0; out.append(r)
    return out
# ------------------------------------------------------------------ el chip
NIVEL = np.array([0] + [2 ** ((i - 15) / 2) for i in range(1, 16)])
def chip(regs, hz=44100):
    N = RELOJ // 8 // 50; tot = np.empty(N * len(regs), np.float32); fase = [0.] * 3; lfsr = 1; fr = 0.; bit = 1
    x = np.arange(N)
    for j, r in enumerate(regs):
        m = np.zeros(N); ru = None
        if ~r[7] & 0x38:
            pr = 2 * max(1, r[6]); u = fr + x / pr; k = u.astype(int); bits = [bit]
            for _ in range(k[-1] + 1): lfsr = (lfsr >> 1) | (((lfsr ^ lfsr >> 3) & 1) << 16); bits.append(lfsr & 1)
            ru = np.array(bits)[k]; fr = (fr + N / pr) % 1; bit = bits[-1]
        for c in range(3):
            p = max(1, r[2 * c] | r[2 * c + 1] << 8); on = np.ones(N)
            if not r[7] >> c & 1: on = ((fase[c] + x / p).astype(int) & 1).astype(float)
            fase[c] = (fase[c] + N / p) % 2
            if not r[7] >> c & 8: on = on * ru
            m += on * NIVEL[r[8 + c]]
        tot[j * N:(j + 1) * N] = m
    F = np.fft.rfft(tot); n = len(tot) * hz // (RELOJ // 8); f = np.fft.rfftfreq(len(tot), 8 / RELOJ)
    F *= (f > 25) / np.sqrt(1 + (f / 9000) ** 4); return np.fft.irfft(F[:n // 2 + 1], n) * n / len(tot)
if __name__ == "__main__":
    car = sys.argv[1]; os.makedirs(car, exist_ok=True); cuales = [int(x) for x in sys.argv[2:]] or range(1, 7)
    for i in cuales:
        nom, des, tempo, voces = TEMAS[i - 1](); R = registros(tempo, voces); s = chip(R)
        fin = 44100 * 2; s[-fin:] *= np.linspace(1, 0, fin); s = s * min(.16 / np.sqrt((s * s).mean()), .95 / np.abs(s).max())     # todos igual de fuertes
        a = "%s/%d_%s.wav" % (car, i, nom.lower().replace(" ", "_"))
        with wave.open(a, "wb") as w: w.setparams((1, 2, 44100, 0, "NONE", "")); w.writeframes((s * 32767).astype("<i2").tobytes())
        print(i, nom, "-", des, "%.1f s" % (len(s) / 44100), "notas", sum(len(v[0]) for v in voces), "rms %.3f" % np.sqrt((s * s).mean()))
