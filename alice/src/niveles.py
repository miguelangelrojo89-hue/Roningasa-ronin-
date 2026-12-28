"""Los niveles, comprimidos para el Alice. Cada casilla es un numero (0-21) y cada fila ocupa 32 bytes.
Ficha rrrvvvvv: r+1 veces v (r de 0 a 5); 110vvvvv n: n+7 veces v; 111kkkkk n: copia n+2 bytes de k filas mas arriba, y con k=0 termina"""
import os, re
AQ = os.path.dirname(os.path.abspath(__file__))
ID = {" ": 0, "-": 1, "H": 2, "$": 3, "k": 4, "D": 5, "a": 7, "b": 8, "c": 9, "p": 10, "^": 11, "#": 12, "r": 13, "=": 14, "P": 19, "E": 20, "F": 21}
def niveles():
    t = open(os.path.join(AQ, "../../src/juego/data.h")).read(); t = t[t.index("LEVELS[19]"):t.index("static const char SP0")]
    f = re.findall(r'"([^"]*)"', t); assert len(f) == 19 * 15 and all(len(x) == 28 for x in f); return [f[15 * n:15 * n + 15] for n in range(19)]
def casillas(f):
    o = []
    for y in range(15):
        r = []
        for x in range(28):
            c = f[y][x]; v = ID[c]
            if c == "=": a = y > 0 and f[y - 1][x] == "="; b = y < 14 and f[y + 1][x] == "="; v = (16 if b else 17) if a else (15 if b else 14)
            r.append(v)
        o += r + [-1] * 4                       # las cuatro de relleno valen cualquier cosa
    return o
def comprime(d):
    n = len(d); m = [None] * (n + 1); m[n] = (0, None)
    # el relleno se resuelve sobre la marcha: aqui solo se copia o se repite lo que haya antes
    d = d[:]
    for p in range(n):
        if d[p] < 0: d[p] = d[p - 1]
    for p in range(n - 1, -1, -1):
        r = 1
        while p + r < n and d[p + r] == d[p]: r += 1
        best = None
        for l in range(1, min(r, 255) + 1):
            c = 1 if l <= 6 else 2; z = m[p + l][0] + c
            if best is None or z < best[0]: best = (z, ("r", l))
        for k in range(1, p // 32 + 1):
            l = 0
            while p + l < n and l < 255 and d[p + l] == d[p + l - 32 * k]: l += 1
            for j in range(2, l + 1):
                z = m[p + j][0] + 2
                if z < best[0]: best = (z, ("c", j, k))
        m[p] = best
    o = bytearray(); p = 0
    while p < n:
        e = m[p][1]
        if e[0] == "r":
            l = e[1]
            if l <= 6: o.append((l - 1) << 5 | d[p])
            else: o += bytes((0xC0 | d[p], l - 7))
        else: l = e[1]; o += bytes((0xE0 | e[2], l - 2))
        p += l
    return bytes(o) + b"\xE0", d
def abre(b):
    o = []; i = 0
    while b[i] != 0xE0:
        t = b[i]; i += 1
        if t < 0xC0: o += [t & 31] * ((t >> 5) + 1)
        elif t < 0xE0: o += [t & 31] * (b[i] + 7); i += 1
        else:
            for _ in range(b[i] + 2): o.append(o[-32 * (t & 31)])
            i += 1
    return o
def todos():
    r = []
    for f in niveles(): c, d = comprime(casillas(f)); assert abre(c) == d; r.append(c)
    return r
if __name__ == "__main__": z = [len(x) for x in todos()]; print(z, sum(z))
