#!/usr/bin/env python3
"""Hace el juego del Alice: datos.inc, ensamblado (crasm), cinta .k7 y .wav. build.py [--crasm RUTA]"""
import os, re, struct, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
import dibujos as D, niveles as N
CRASM = sys.argv[sys.argv.index("--crasm") + 1] if "--crasm" in sys.argv else os.environ.get("CRASM", "crasm")
NIVELES = 11                                                        # los que caben en una sola carga
INI, TOPE = 0x3400, 0x4E68                                          # detras van las figuras giradas (280) y, desde $4FFF hacia abajo, la pila
EFECTOS = [("MUERTE", 150, 22, 16, 1), ("SALTO", 150, -11, 6, 0), ("ROCA", 330, -40, 4, 0), ("TIRO", 90, 40, 4, 1), ("MONEDA", 48, -4, 4, 0), ("LLAVE", 110, -9, 9, 0), ("VIDA", 140, -7, 14, 0), ("NIVEL", 200, -9, 18, 0), ("BALA", 160, 60, 3, 0), ("NINJA", 200, 90, 6, 1)]   # medio periodo en microsegundos, lo que cambia por cuadro, cuadros y si es ruido
ESCALA = ["", "D4", "Eb4", "G4", "A4", "Bb4", "D5", "Eb5", "G5", "A5", "Bb5", "D6"]
SEM = dict(D=2, Eb=3, G=7, A=9, Bb=10)
def medio(n): m = 12 * (int(n[-1]) + 1) + SEM[n[:-1]]; return round(1e6 / (440 * 2 ** ((m - 69) / 12)) / 2)
# melodias propias, en la escala japonesa: nota y lo que dura (en octavas de segundo escasas)
MUSICA = ["A4:6 Bb4:2 A4:4 G4:4 Eb4:6 G4:2 D4:8 D4:2 Eb4:2 G4:4 A4:4 D5:4 Bb4:4 A4:12 D5:6 Eb5:2 D5:4 Bb4:4 A4:6 Bb4:2 G4:8 Eb4:4 G4:2 Eb4:2 D4:12 -:4",
          "D4:2 D5:2 A4:2 Bb4:2 A4:2 G4:2 Eb4:2 G4:2 D4:2 A4:2 G4:2 A4:2 Bb4:4 A4:4 D5:2 Eb5:2 D5:2 Bb4:2 A4:2 Bb4:2 G4:2 A4:2 Eb4:2 G4:2 A4:2 G4:2 Eb4:4 D4:4 G4:2 G5:2 Eb5:2 D5:2 Bb4:2 D5:2 A4:4 Bb4:2 A4:2 G4:2 Eb4:2 D4:6 -:2"]
SUELOS = [1, 3, 2, 5, 6, 3, 1]                                      # tinta del suelo de cada nivel, en rueda
def textos():
    L = {"T_MENU": [(8, 2, 0x38, "EL RONINGASA RONIN"), (11, 8, 0x60, "PRUEBA PARA EL ALICE 32"), (20, 9, 0x30, "A O ARRIBA: SALTAR Y SUBIR"), (21, 9, 0x30, "Q O ABAJO: AGACHARSE"), (22, 9, 0x30, "O - P O FLECHAS: MOVERSE"), (23, 9, 0x30, "ESPACIO: LANZAR ESTRELLA"), (24, 9, 0x20, "M: MUSICA SI O NO"), (27, 10, 0x70, "ESPACIO PARA EMPEZAR")],
         "T_HUD": [(8, 3, 0x10, "PUNTOS"), (8, 13, 0x10, "MONEDAS"), (8, 24, 0x10, "VIDAS"), (8, 32, 0x10, "NIVEL")],
         "T_COGE": [(28, 5, 0x60, "COGE LA LLAVE Y VE A LA PUERTA")], "T_VE": [(28, 5, 0x20, "LLAVE CONSEGUIDA: A LA PUERTA ")],
         "T_SUPER": [(16, 6, 0x28, "NIVEL SUPERADO")], "T_FIN": [(16, 6, 0x18, "FIN DE PARTIDA"), (19, 9, 0x20, "ESPACIO: VOLVER AL MENU")],
         "T_TODO": [(14, 12, 0x38, "VICTORIA"), (17, 7, 0x70, "LOS %d NIVELES SUPERADOS" % NIVELES), (19, 9, 0x20, "ESPACIO: VOLVER AL MENU")]}
    for v in L.values():
        for f, c, a, t in v: assert c + len(t) * (2 if a & 8 else 1) <= 40, t
    return L
def datos(nn):
    o = ["; generado por build.py"]; db = lambda b: ["        db " + ",".join(map(str, b[i:i + 24])) for i in range(0, len(b), 24)]
    niv = N.todos()[:nn]; o += ["NNIV    = %d" % len(niv), "NFORMAS = %d" % len(D.CAS), "SUELOS"] + db(SUELOS and [c << 4 for c in SUELOS])
    o += ["COLORES"] + db(([c << 4 for _, c, _ in D.CAS] + [0] * 20)[:20]) + ["FORMAS"] + db(b"".join(D.casilla(a) for _, _, a in D.CAS)) + ["ESTRA"] + db(D.estrella(D.ESTR[0])) + ["ESTRB"] + db(D.estrella(D.ESTR[1]))
    o += ["FIGURAS"] + db(b"".join(D.figura(a) for _, a in D.figuras()))
    o += ["E_%s = %d" % (e[0], i) for i, e in enumerate(EFECTOS)] + ["EFECTOS"] + db(b"".join(struct.pack(">HhB", p, d, c | r << 7) for _, p, d, c, r in EFECTOS))
    o += ["NOTAS"] + db(b"".join(struct.pack(">H", medio(n)) for n in ESCALA[1:]))
    for i, m in enumerate(MUSICA): o += ["MUS%d" % (i + 1)] + db(bytes(((ESCALA.index(n) if n != "-" else 0) << 4 | int(d)) for n, d in (x.split(":") for x in m.split())) + b"\0")
    for k, v in textos().items(): o += [k] + db(b"".join(bytes((f, c, a)) + t.encode() + b"\0" for f, c, a, t in v) + b"\xff")
    o += ["NIVELES"] + db(b"".join(niv)); return "\n".join(o) + "\n"
def srec(t):
    m = {}
    for l in t.split():
        if l[:2] == "S1":
            b = bytes.fromhex(l[2:]); a = b[1] << 8 | b[2]
            for i, v in enumerate(b[3:-1]): m[a + i] = v
    return m
def ensambla(sim=0, mas="", nom="juego", nn=NIVELES, n0=0):
    j = open(os.path.join(AQ, "juego.s")).read().replace('        include "datos.inc"\n', datos(nn)); q = os.path.join(AQ, nom + ".tmp.s"); s = os.path.join(AQ, nom + ".srec")
    open(q, "w").write(re.sub(r"(?m)^(\w+)[ \t]*\n[ \t]+", r"\1 ", "SIM = %d\nNIVEL0 = %d\n" % (sim, n0) + j + mas)); r = subprocess.run([CRASM, "-o", s, q], capture_output=True, text=True, errors="replace"); t = r.stdout + r.stderr; e = [l for l in t.splitlines() if re.search(r">> ?\d+ (ERR|WARN)", l)]
    if not os.path.exists(s) or e: L = t.splitlines(); print("\n".join("\n".join(L[max(0, i - 1):i + 1]) for i, l in enumerate(L) if re.search(r">> ?\d+ (ERR|WARN)", l))[:6000]); sys.exit(1)
    sim_ = {}
    for l in t.splitlines():
        for a, b in re.findall(r"\b([A-Za-z_][\w.]*)\s+(?:[A-Z]+\s+)?([0-9A-F]{4})\b", l): sim_.setdefault(a.upper(), int(b, 16))
    m = srec(open(s).read()); os.remove(q); os.remove(s); return m, sim_, t
def bloque(t, d): return bytes((0x55, 0x3C, t, len(d))) + d + bytes(((t + len(d) + sum(d)) & 255, 0x55))
def k7(b, nom, ini):
    o = bloque(0, nom.encode().ljust(8)[:8] + bytes((2, 0, 0)) + struct.pack(">HH", ini, ini))
    for i in range(0, len(b), 255): o += bloque(1, b[i:i + 255])
    return o + bloque(255, b"")
def c10(k):
    """la misma cinta con las guias puestas: 128 veces $55 delante del nombre y delante de los datos"""
    n = k[3] + 6; return b"\x55" * 128 + k[:n] + b"\x55" * 128 + k[n:]
def onda(b, nom, ini, hz=44100):
    """la misma cinta en sonido: un 1 es una onda corta y un 0 una larga, primero el bit bajo"""
    uno = bytes([240] * 10 + [16] * 10); cero = bytes([240] * 20 + [16] * 20); oc = [b"".join(uno if v >> i & 1 else cero for i in range(8)) for v in range(256)]
    guia = oc[0x55] * 128; o = [bytes([128]) * hz * 2, guia]; q = k7(b, nom, ini); i = 0; n = 0
    while i < len(q):
        l = q[i + 3] + 6
        if n == 1: o += [bytes([128]) * (hz // 2), guia]
        o += [oc[v] for v in q[i:i + l]]; i += l; n += 1
    o.append(bytes([128]) * hz); d = b"".join(o); return b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, hz, hz, 1, 8) + b"data" + struct.pack("<I", len(d)) + d
if __name__ == "__main__":
    m, s, t = ensambla(); fin = max(m) + 1; assert min(m) == INI; b = bytes(m.get(a, 0) for a in range(INI, fin)); print("%d octetos, de $%04X a $%04X; quedan %d" % (len(b), INI, fin, TOPE - fin)); assert fin <= TOPE
    d = os.path.join(AQ, ".."); open(os.path.join(d, "ronin_alice32.k7"), "wb").write(k7(b, "RONIN", INI)); open(os.path.join(d, "ronin_alice32.c10"), "wb").write(c10(k7(b, "RONIN", INI))); w = onda(b, "RONIN", INI); open(os.path.join(d, "ronin_alice32.wav"), "wb").write(w); print("cinta de %d segundos" % (len(w) // 44100))
