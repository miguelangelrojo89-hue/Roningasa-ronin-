#!/usr/bin/env python3
"""Hace el juego para el Alice de 4 K / MC-10 con 16 K mas: datos, ensamblado (crasm) y cinta .c10, .k7 y .wav. build.py [--crasm RUTA]"""
import importlib.util, os, re, struct, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__))
def modulo(nom, f, *mas):
    p = sys.path[:]; sys.path[:0] = [os.path.dirname(f)]; s = importlib.util.spec_from_file_location(nom, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path[:] = p; return m
D = modulo("dibujos_mc10", os.path.join(AQ, "dibujos.py")); A = modulo("build_alice", os.path.join(AQ, "../../alice/src/build.py")); N = A.N       # la cinta, las melodias y los niveles son los del Alice 32
INI, TOPE, SEG = 0x5000, 0x6980, 0x8000                              # codigo; donde empieza la memoria de dibujo; y lo que solo se lee, que al arrancar se copia ahi
V, Y, R = 0, 0x55, 0xFF
EFECTOS = [("MUERTE", 500, 60, 16, 1), ("SALTO", 900, -70, 6, 0), ("ROCA", 1100, -140, 4, 0), ("TIRO", 350, 150, 4, 1), ("MONEDA", 420, -40, 4, 0), ("LLAVE", 800, -60, 9, 0), ("VIDA", 900, -45, 14, 0), ("NIVEL", 1100, -45, 18, 0), ("BALA", 500, 170, 3, 0), ("NINJA", 700, 250, 6, 1)]   # medio periodo en microsegundos, lo que cambia por cuadro, cuadros y si es ruido
def textos():
    L = {"T_MENU": [(4 | 128, 4, Y, "EL RONINGASA"), (17 | 128, 11, Y, "RONIN"), (52, 4, V, "Q: SALTAR Y SUBIR"), (58, 4, V, "A: AGACHARSE Y BAJAR"), (64, 4, V, "O - P: MOVERSE"), (70, 4, V, "ESPACIO: LANZAR ESTRELLA"), (76, 4, V, "M: MUSICA SI O NO"), (87, 6, Y, "ESPACIO PARA EMPEZAR")],
         "T_HUD": [(1, 1, V, "PTS"), (1, 10, V, "MON"), (1, 16, V, "VID"), (1, 21, V, "NIV")],
         "T_VE": [(1, 27, R, "LLAVE")], "T_SUPER": [(40 | 128, 2, Y, "NIVEL SUPERADO")], "T_FIN": [(40 | 128, 2, R, "FIN DE PARTIDA"), (56, 4, Y, "ESPACIO: VOLVER AL MENU")],
         "T_TODO": [(34 | 128, 8, Y, "VICTORIA"), (48, 4, V, "LOS 19 NIVELES SUPERADOS"), (56, 4, Y, "ESPACIO: VOLVER AL MENU")]}
    for v in L.values():
        for f, c, a, t in v: assert c + len(t) * (2 if f & 128 else 1) <= 32, t
    return L
def datos():
    o = ["; generado por build.py"]; z = ["FINCOD  = *", "        * = $%X" % SEG, "SEG     = *"]; db = lambda b: ["        db " + ",".join(map(str, b[i:i + 24])) for i in range(0, len(b), 24)]; E = A.ESCALA
    niv = N.todos(); o += ["NNIV    = %d" % len(niv), "CASILLAS"] + db(b"".join(D.casilla(a) for _, a in D.CAS)) + ["SUELOS"] + db(b"".join(D.casilla(D.CAS[12][1], c) for c in "RYG")) + ["ESTRELLAS"] + db(D.estrellas())
    z += ["FUENTE"] + db(D.fuente())
    o += ["E_%s = %d" % (e[0], i) for i, e in enumerate(EFECTOS)] + ["EFECTOS"] + db(b"".join(struct.pack(">HhB", p, d, c | r << 7) for _, p, d, c, r in EFECTOS))
    o += ["NOTAS"] + db(b"".join(struct.pack(">H", 2 * A.medio(n)) for n in E[1:]))                  # una octava mas abajo: sin interrupciones, lo grave sale mas limpio
    for i, m in enumerate(A.MUSICA): o += ["MUS%d" % (i + 1)] + db(bytes(((E.index(n) if n != "-" else 0) << 4 | int(d)) for n, d in (x.split(":") for x in m.split())) + b"\0")
    for k, v in textos().items(): z += [k] + db(b"".join(bytes((f, c, a)) + t.encode() + b"\0" for f, c, a, t in v) + b"\xff")
    return "\n".join(o + ["NIVELES"] + db(b"".join(niv)) + z + ["FIGURAS"] + db(D.figuras()) + ["FINSEG  = *"]) + "\n"
def ensambla(sim=0, mas="", nom="juego", n0=0):
    j = open(os.path.join(AQ, "juego.s")).read().replace('        include "datos.inc"\n', datos()); q = os.path.join(AQ, nom + ".tmp.s"); s = os.path.join(AQ, nom + ".srec")
    open(q, "w").write(re.sub(r"(?m)^(\w+)[ \t]*\n[ \t]+", r"\1 ", "SIM = %d\nNIVEL0 = %d\n" % (sim, n0) + j + mas)); r = subprocess.run([A.CRASM, "-o", s, q], capture_output=True, text=True, errors="replace"); t = r.stdout + r.stderr; e = [l for l in t.splitlines() if re.search(r">> ?\d+ (ERR|WARN)", l)]
    if not os.path.exists(s) or e: L = t.splitlines(); print("\n".join("\n".join(L[max(0, i - 1):i + 1]) for i, l in enumerate(L) if re.search(r">> ?\d+ (ERR|WARN)", l))[:6000]); sys.exit(1)
    m = A.srec(open(s).read()); os.remove(q); os.remove(s); return m, t
def imagen(m):
    fin = max(a for a in m if a < SEG) + 1; f2 = max(m) + 1; b = bytes(m.get(a, 0) for a in [*range(INI, fin), *range(SEG, f2)]); print("%d octetos: codigo hasta $%04X (quedan %d) y datos hasta $%04X" % (len(b), fin, TOPE - fin, f2)); assert min(m) == INI and fin <= TOPE and INI + len(b) <= SEG and f2 <= 0x9000; return b
def azerty(b):
    """el Alice de verdad: A arriba y Q abajo, como estan en su teclado"""
    for x, y in ((bytes((0xFD, 4, 4, 0xFD, 1, 128)), bytes((0xFD, 1, 4, 0xFD, 4, 128))), (b"Q: SALTAR Y SUBIR", b"A: SALTAR Y SUBIR"), (b"A: AGACHARSE Y BAJAR", b"Q: AGACHARSE Y BAJAR")): assert b.count(x) == 1; b = b.replace(x, y)
    return b
if __name__ == "__main__":
    m, t = ensambla(); b = imagen(m); d = os.path.join(AQ, "..")
    for nom, c in ("ronin_mister", b), ("ronin_alice4k", azerty(b)):
        k = A.k7(c, "RONIN", INI); w = A.onda(c, "RONIN", INI); assert k.find(b"\x55\x3C\xFF") == len(k) - 6         # el nucleo de MiSTer para la cinta al ver un bloque final
        for x, q in ((".k7", k), (".c10", A.c10(k)), (".wav", w)): open(os.path.join(d, nom + x), "wb").write(q)
    print("cintas de %d segundos" % (len(w) // 44100))
