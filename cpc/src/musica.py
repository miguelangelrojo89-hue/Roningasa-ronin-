"""Musica de El Roningasa Ronin para el AY del CPC: ocho temas propios en escalas japonesas, tres canales y un cambio cada 1/50 s.
Uso: python3 musica.py CARPETA [numero...]   (los pasa a WAV con un simulador del chip)
Notas: "A4:4" = la4 durante 4 semicorcheas, "-:4" = silencio, "~C5:4" = llega deslizando, "A4@koto:4" = con otro instrumento."""
import os, re, sys, wave
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(n): m = re.fullmatch(r"([A-G])([#b]?)(\d)", n); return SEMI[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * int(m[3]) + 12
# instrumento: volumen por fotograma (el ultimo se mantiene), arpegio (se repite), vibrato (hondo, retardo), ruido, caida de tono
def ins(vol, arp=(0,), vib=(0, 0), ruido=(), cae=0, tono=True): return dict(vol=vol, arp=arp, vib=vib, ruido=ruido, cae=cae, tono=tono)
baja = lambda a, b, n: [round(a + (b - a) * i / (n - 1)) for i in range(n)]
I = {
 "koto": ins([15, 13, 12, 11, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]), "kotoeco": ins([8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]),
 "shami": ins([15, 14, 11, 9, 7, 6, 5, 4, 3, 2, 2, 1, 0], ruido=(1,)), "shamieco": ins([8, 7, 6, 5, 4, 3, 2, 1, 0]),
 "shaku": ins([4, 7, 9, 11, 12, 13, 13, 12, 12], vib=(3, 13), ruido=(6, 4)), "flauta": ins([8, 11, 12, 12, 11], vib=(1, 11)),
 "campana": ins([12, 13, 11, 10] + baja(10, 0, 26), arp=(0,)), "coro": ins(baja(3, 9, 14) + [9]), "bajo": ins([14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0]),
 "hondo": ins(baja(7, 12, 8) + [12]), "taiko": ins([15, 15, 14, 13, 11, 9, 6, 3, 0], cae=7, ruido=(12, 16)), "taikog": ins([15, 15, 15, 14, 13, 12, 10, 8, 6, 4, 2, 0], cae=9, ruido=(20, 26, 30)),
 "palo": ins([13, 9, 4, 0], ruido=(3, 3), cae=30), "chas": ins([9, 6, 3, 1, 0], ruido=(2,) * 4, tono=False), "caja": ins([14, 11, 8, 6, 4, 2, 0], ruido=(7,) * 6, cae=3),
 "metal": ins([12, 14, 14, 13, 13, 12], vib=(1, 16)),
}
def linea(inst, *compases):
    s, t = [], 0
    for k, c in enumerate(compases):
        t0 = t
        for w in c.split():
            n, d = w.split(":"); d = int(d); des = n[0] == "~"; n = n.lstrip("~"); i = inst
            if "@" in n: n, i = n.split("@")
            s.append((t, None if n == "-" else midi(n), i, des)); t += d
        assert (t - t0) % 16 == 0, (inst, k, c, t - t0)
    return s, t
def une(*ps):
    s, t = [], 0
    for e, l in ps: s += [(a + t, *r) for a, *r in e]; t += l
    return s, t
def rep(p, n): return une(*[p] * n)
def trans(p, k): return [(a, n if n is None else n + k, i, d) for a, n, i, d in p[0]], p[1]
def eco(p, r, inst, oct=0): s, l = p; return [(0, None, inst, False)] + [(a + r, n if n is None else n + oct, inst, d) for a, n, _, d in s if a + r < l], l
def punteo(notas, orden, inst, paso=2):             # orden: numero de nota, "." = deja sonar
    n = notas.split(); return [(i * paso, midi(n[int(c)]), inst, False) for i, c in enumerate(orden) if c != "."], len(orden) * paso
def bat(txt):                                        # T taiko, G taiko grande, K caja, P palo, S chasquido, . sigue, - calla; o nota de bajo
    q = dict(T=("D3", "taiko"), G=("A2", "taikog"), K=("E3", "caja"), P=("C5", "palo"), S=("C4", "chas")); s = []; w = txt.split()
    for t, x in enumerate(w):
        if x == "-": s.append((t, None, "bajo", False))
        elif x != ".": s.append((t, midi(q[x][0]), q[x][1], False) if x in q else (t, midi(x), "bajo", False))
    assert len(w) % 16 == 0, (txt, len(w)); return s, len(w)
# ------------------------------------------------------------------ los temas
def luna():                                          # menu. Escala miyako-bushi de re: re mib sol la sib
    a = linea("shaku", "D5:12 Eb5:4", "~D5:14 -:2", "A4:6 Bb4:2 ~A4:4 G4:4", "~A4:14 -:2", "D5:8 G5:8", "~A5:6 Bb5:2 ~A5:8", "G5:4 ~Eb5:4 D5:8", "~D5:12 -:4",
              "A5:12 Bb5:4", "~A5:6 G5:2 ~Eb5:8", "D5:6 Eb5:2 ~G5:8", "~A5:14 -:2", "D6:8 ~Bb5:4 A5:4", "G5:6 ~A5:2 G5:4 Eb5:4", "D5:8 ~Bb4:4 ~A4:4", "~D5:12 -:4")
    k = lambda x, o="0.123.21": punteo(x, o, "koto")
    b = une(*[k(x) for x in ("D4 A4 D5 Eb5", "D4 A4 D5 G5", "G3 D4 G4 Bb4", "A3 D4 A4 Bb4", "G3 D4 G4 Bb4", "D4 A4 Bb4 D5", "Eb4 G4 Bb4 D5", "D4 G4 A4 D5")])
    c = linea("hondo", "D2:16", "D2:12 A2@taiko:4", "G2:16", "A2:12 A2@taiko:4", "G2:16", "D2:12 A2@taiko:4", "Eb2:16", "D2:8 A2@taiko:4 A2@taiko:2 A2@taiko:2")
    return "Luna roja", 7, (a, rep(b, 2), rep(c, 2))
def camino():                                        # niveles. Pentatonica yo de la: la do re mi sol
    a1 = linea("shami", "A4:2 C5:2 D5:2 E5:4 D5:2 C5:2 D5:2", "A4:4 G4:2 A4:2 C5:4 A4:4", "A4:2 C5:2 D5:2 E5:4 G5:2 E5:2 D5:2", "E5:4 D5:2 C5:2 D5:4 -:4",
               "A5:2 G5:2 E5:2 G5:4 E5:2 D5:2 C5:2", "D5:4 C5:2 D5:2 E5:4 A4:4", "C5:2 D5:2 E5:2 D5:4 C5:2 A4:2 G4:2", "A4:8 -:2 A4:2 A4:2 G4:2")
    a2 = linea("flauta", "E5:6 ~G5:2 A5:8", "G5:4 E5:4 ~D5:8", "C5:4 D5:4 E5:4 G5:4", "~E5:14 -:2", "A5:6 ~C6:2 A5:4 G5:4", "E5:4 G5:4 ~D5:8", "C5:4 D5:2 ~E5:2 D5:4 C5:4", "~A4:12 -:4")
    b2 = une(*[rep(punteo(x, ".1.2.1.3", "koto"), 1) for x in ("A3 E4 A4 C5", "A3 E4 G4 C5", "C4 E4 G4 C5", "A3 E4 A4 E5", "D4 A4 C5 D5", "G3 D4 G4 B4", "C4 E4 G4 C5", "A3 E4 A4 C5")])
    r = lambda n, m: bat(f"{n} . S . K . {n} {m} {n} . {n} S K . S {m}")
    c = une(*[r(*x.split()) for x in ("A2 E3", "A2 G2", "A2 E3", "D2 E2", "A2 E3", "D2 A2", "C2 G2", "A2 G2")])
    return "El camino del ronin", 6, (une(a1, a1, a2, a2), une(eco(a1, 3, "shamieco"), trans(eco(a1, 3, "shamieco"), 0), b2, b2), rep(c, 4))
def tejados():                                       # niveles. Hirajoshi de mi: mi fa# sol si do
    a = linea("koto", "E4:3 -:1 B4:2 C5:2 B4:4 G4:4", "F#4:3 -:1 G4:2 F#4:2 E4:8", "E4:3 -:1 B4:2 C5:2 E5:4 C5:4", "B4:8 -:2 C5:2 B4:2 G4:2",
              "E5:3 -:1 F#5:2 G5:2 F#5:4 E5:4", "C5:3 -:1 B4:2 C5:2 E5:8", "B4:2 C5:2 B4:2 G4:2 F#4:2 G4:2 F#4:2 E4:2", "E4:12 -:4")
    d = linea("shaku", "-:4 B5:8 ~C6:4", "~B5:12 G5:4", "~F#5:8 ~E5:8", "~E5:12 -:4", "-:4 G5:8 ~F#5:4", "~E5:6 ~C5:2 ~B4:8", "C5:4 ~E5:4 ~F#5:4 ~G5:4", "~E5:12 -:4")
    b1 = linea("shami", *["-:2 G3:2 -:2 B3:2 -:2 G3:2 B3:4", "-:2 F#3:2 -:2 B3:2 -:2 G3:2 B3:4", "-:2 G3:2 -:2 C4:2 -:2 G3:2 C4:4", "-:2 G3:2 -:2 B3:2 -:2 F#3:2 B3:4"] * 2)
    r = lambda n: bat(f"{n} . . P . . {n} . . P {n} . T . S .")
    c = une(*[r(n) for n in ("E2", "B2", "C2", "E2", "E2", "C2", "B2", "E2")])
    return "Tejados de noche", 7, (une(a, a, d, a), une(eco(a, 2, "kotoeco"), b1, b1, eco(a, 2, "kotoeco", 12)), rep(c, 4))
def tormenta():                                      # niveles. Escala in de re, deprisa
    p = lambda x, o="0121321201213212": punteo(x, o, "shami", 1)
    b = une(*[rep(p(x), 2) for x in ("D4 A4 D5 Eb5", "D4 G4 Bb4 D5", "Eb4 G4 Bb4 D5", "A3 D4 A4 Bb4")])
    a = linea("metal", "D5:6 Eb5:2 D5:4 A4:4", "Bb4:4 A4:4 ~D5:8", "G5:6 A5:2 G5:4 Eb5:4", "~D5:12 -:4", "Bb5:6 A5:2 G5:4 A5:4", "G5:4 Eb5:4 ~D5:4 Bb4:4", "A4:4 Bb4:4 D5:4 Eb5:4", "~D5:12 -:4")
    a2 = linea("shaku", "A5:8 ~Bb5:8", "~A5:12 G5:4", "D6:8 ~Bb5:4 ~A5:4", "~G5:12 -:4", "G5:8 ~A5:4 ~Bb5:4", "~D6:8 ~Eb6:8", "~D6:6 ~Bb5:2 ~A5:4 ~G5:4", "~A5:12 -:4")
    r = lambda n: bat(f"T . {n} {n} K . {n} T {n} T {n} . K . {n} {n}")
    c = une(*[rep(r(n), 2) for n in ("D2", "G2", "Eb2", "A2")])
    return "Tormenta en el paso", 6, (une(a, a2), rep(b, 2), rep(c, 2))
def templo():                                        # niveles. Iwato de la: la sib re mi sol
    k = lambda x: punteo(x, "0213021302130231", "koto", 2)
    b = une(*[k(x) for x in ("A3 E4 A4 Bb4", "G3 D4 G4 Bb4", "D4 A4 Bb4 D5", "A3 E4 G4 A4")])
    a = linea("campana", "A5:8 E5:8", "G5:4 A5:4 Bb5:8", "~A5:12 G5:4", "E5:16", "D5:8 G5:8", "Bb5:4 A5:4 G5:8", "~E5:8 D5:8", "E5:16")
    a2 = linea("flauta", "E5:12 ~G5:4", "~A5:16", "Bb5:6 ~A5:2 ~G5:8", "~E5:12 -:4", "D5:6 ~E5:2 G5:4 A5:4", "~Bb5:8 ~D6:8", "~A5:12 ~G5:4", "~A5:12 -:4")
    r = lambda n, m: bat(f"{n} . . . P . {n} . {m} . . P T . P .")
    c = une(*[r(*x.split()) for x in ("A2 E2", "A2 E2", "G2 D2", "G2 D2", "D2 A2", "D2 A2", "A2 E2", "A2 G2")])
    return "El templo del bambu", 6, (une(a, a2), rep(b, 2), rep(c, 2))
def shogun():                                        # jefe. Mi frigio, tambores de guerra
    r1 = "G . E2 E2 T . E2 T G . E2 E2 K . K ."; r2 = "G . F2 F2 T . F2 T G . E2 E2 K K K K"
    c = rep(une(bat(r1), bat(r1), bat(r1), bat(r2)), 4)
    b = rep(une(*[punteo(x, o, "shami", 1) for x, o in (("E4 F4 B4 E5", "0.0010.10.0023.2"), ("E4 F4 B4 E5", "0.0010.10.0032.1"), ("E4 G4 C5 E5", "0.0010.10.0023.2"), ("F4 A4 C5 F5", "0.0010.13.3222.1"))]), 4)
    a = linea("metal", "E5:8 F5:8", "~E5:12 B4:4", "C5:6 B4:2 A4:4 C5:4", "~B4:16", "E5:8 G5:8", "A5:6 ~G5:2 F5:8", "E5:4 F5:4 E5:4 C5:4", "~E5:14 -:2",
              "B5:8 C6:8", "~B5:10 A5:2 G5:4", "F5:4 A5:4 C6:4 ~B5:4", "~B5:16", "E6:6 ~C6:2 B5:8", "A5:4 G5:4 F5:8", "E5:4 F5:4 A5:4 ~B5:4", "~E5:8 E4:2 E4:2 F4:2 E4:2")
    return "El Shogun", 5, (a, b, c)
def victoria():                                      # pentatonica yo de sol
    a = linea("metal", "D5:4 G5:4 A5:4 B5:4", "D6:12 B5:4", "A5:6 B5:2 A5:4 G5:4", "~A5:12 -:4", "B5:4 D6:4 E6:4 ~D6:4", "B5:8 A5:4 G5:4", "E5:4 G5:4 A5:4 B5:4", "~G5:14 -:2")
    b = une(*[punteo(x, "01232132", "koto") for x in ("G4 B4 D5 G5", "G4 B4 D5 G5", "D4 A4 D5 E5", "D4 A4 D5 E5", "G4 B4 D5 G5", "E4 G4 B4 E5", "C4 E4 G4 A4", "G4 B4 D5 G5")])
    r = lambda n: bat(f"{n} . . . T . {n} . {n} . T . K . T T"); c = une(*[r(n) for n in ("G2", "G2", "D2", "D2", "G2", "E2", "C2", "G2")])
    return "El ronin descansa", 6, (a, b, c)
def derrota():
    a = linea("shaku", "D5:8 ~Eb5:4 ~D5:4", "~Bb4:8 ~A4:8", "G4:6 ~A4:2 ~G4:4 ~Eb4:4", "~D4:16", "-:64")
    b = linea("koto", "D4:4 A4:4 Bb4:4 A4:4", "G3:4 D4:4 G4:8", "Eb4:4 G4:4 Bb4:8", "D4:2 A4:2 D5:2 Eb5:2 D5:8", "-:64")
    c = linea("hondo", "D2:16", "G2:16", "Eb2:16", "D2:14 -:2", "-:4 A2@taiko:12", "-:48")
    return "Camino cortado", 8, (a, b, c)
TEMAS = [luna, camino, tejados, tormenta, templo, shogun, victoria, derrota]
if __name__ == "__main__":
    import sonido; sonido.wavs(sys.argv[1], [int(x) for x in sys.argv[2:]])
