"""Musica de El Roningasa Ronin para el SID: las ocho melodias del Amstrad con arreglos nuevos. Cada tema de los niveles y el del menu tienen dos vueltas:
la segunda cambia de instrumentos y lleva acordes rapidos (tres notas en una sola voz). El bajo, la percusion y los ecos comparten voces."""
import importlib.util, os
AQ = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location("muscpc", os.path.join(AQ, "../../cpc/src/musica.py")); C = importlib.util.module_from_spec(s); s.loader.exec_module(C)
une, rep = C.une, C.rep
# ondas: T triangulo, S sierra, P pulso, N ruido; con g la nota esta pulsada; R anillo con la voz anterior, Y sincronia con ella
T, S, P, N, R, Y, X = 0x11, 0x21, 0x41, 0x81, 0x04, 0x02, 0x51
A = lambda n: n + 1000                                 # nota fija (midi), no la de la partitura
def ins(onda, ad, sr, pulso=(0, 0, 1, 14), vib=(0, 0), corta=0, filtro=None, mues=0):
    """onda: [(forma, semitonos)...] y a que paso vuelve; pulso: ancho inicial (0 = sigue), velocidad, minimo, maximo; vib: hondura (1 mucho... 5 poco), retardo;
    filtro: (modo, resonancia, corte inicial, corte final, velocidad), con los cortes en semitonos midi"""
    pasos, vuelve = onda; return dict(onda=pasos, vuelve=vuelve, ad=ad, sr=sr, pulso=pulso, vib=vib, corta=corta, filtro=filtro, mues=mues)
BAJO, BANDA, ALTO = 1, 2, 4
I = {
 # cuerdas: el ataque lleva un golpe de ruido (la pua) y luego la cuerda
 "koto": ins(([(N, 36), (P, 12), (P, 0)], 2), 0x09, 0x09, (3, 40, 2, 8), (4, 14)),
 "kotoeco": ins(([(P, 0)], 0), 0x09, 0x05 << 4 | 7, (2, 30, 1, 6), corta=2),
 "shami": ins(([(N, 40), (S, 0), (P, 0)], 2), 0x08, 0x08, (6, 70, 3, 9), corta=0),
 "shamieco": ins(([(P, 0)], 0), 0x07, 0x48, (1, 20, 1, 4), corta=2),
 "shamif": ins(([(N, 40), (S, 12), (S, 0)], 2), 0x09, 0x18, filtro=(BAJO, 13, 100, 62, 220)),
 # vientos: soplo de ruido al empezar y vibrato que tarda en llegar
 "shaku": ins(([(N, 24), (T, 12), (T, 0)], 2), 0x48, 0xC9, vib=(2, 16)),
 "flauta": ins(([(N, 31), (X, 0), (T, 0)], 2), 0x37, 0xB8, (8, 0, 1, 14), (3, 12)),
 "campana": ins(([(P, 24), (T, 24), (T, 12), (T, 0)], 3), 0x0B, 0x0B, (8, 0, 1, 14), (4, 10)),
 "anillo": ins(([(P, 24), (T | R, 24), (T | R, 12)], 2), 0x0B, 0x0B, vib=(4, 10)),
 "metal": ins(([(S, 12), (P, 0)], 1), 0x28, 0xA9, (5, 55, 3, 11), (3, 14)),
 "filo": ins(([(S | Y, 19), (S | Y, 16), (S | Y, 12), (S | Y, 7), (S | Y, 4), (P, 0)], 5), 0x19, 0x99, (4, 60, 2, 10), (3, 12)),
 "sierra": ins(([(S, 12), (S, 0)], 1), 0x19, 0x8A, vib=(3, 12), filtro=(BAJO, 11, 72, 106, 200)),
 # bajos: sierra o pulso por el filtro resonante, que se cierra en cada nota
 "bajo": ins(([(S, 12), (S, 0)], 1), 0x09, 0x58, corta=9, filtro=(BAJO, 12, 88, 52, 255)),
 "bajop": ins(([(P, 12), (P, 0)], 1), 0x09, 0x68, (4, 90, 2, 11), corta=12, filtro=(BAJO, 13, 92, 55, 255)),
 "hondo": ins(([(S, 0)], 0), 0x8A, 0xAB, filtro=(BAJO, 14, 48, 84, 30)),
 "hondo2": ins(([(P, 0), (P, 0), (P, 12), (P, 12)], 0), 0x4A, 0x9B, (3, 25, 2, 12), filtro=(BAJO | BANDA, 14, 90, 50, 34)),
 # tambores: ruido, luego un triangulo que cae; los taikos llevan ademas su muestra
 "taiko": ins(([(N, A(84)), (P, A(50)), (T, A(46)), (T, A(43)), (T, A(40)), (T, A(37)), (T, A(34)), (T, A(32))], 7), 0x08, 0x08, (8, 0, 1, 14), corta=7, mues=1),
 "taikog": ins(([(N, A(76)), (P, A(48)), (N, A(64)), (T, A(43)), (T, A(39)), (T, A(36)), (T, A(33)), (T, A(30)), (T, A(28))], 8), 0x09, 0x0A, (8, 0, 1, 14), corta=11, mues=2),
 "caja": ins(([(N, A(92)), (P, A(58)), (N, A(88)), (N, A(94)), (N, A(90))], 4), 0x07, 0x07, (8, 0, 1, 14), corta=4),
 "palo": ins(([(N, A(98)), (P, A(86)), (T, A(81)), (T, A(79))], 3), 0x05, 0x05, (4, 0, 1, 14), corta=3),
 "chas": ins(([(N, A(106))], 0), 0x03, 0x03, corta=2),
}
def acorde(notas, base="ac"):
    """instrumento que recorre deprisa las notas del acorde; el ancho del pulso no para de moverse"""
    k = tuple(sorted({n - min(notas) for n in notas})); nom = base + "_" + "_".join(map(str, k))
    if nom not in I:
        if base == "ac": I[nom] = ins(([(P, x) for x in k], 0), 0x3A, 0x7A, (0, 75, 2, 12))
        else: I[nom] = ins(([(P, x) for x in k for _ in (0, 1)], 0), 0x09, 0x28, (0, 90, 2, 10), corta=5)
    return nom
def cambia(p, d): return [(t, n, d.get(i, i), z) for t, n, i, z in p[0]], p[1]
def compases(p):
    s, l = p; return [[e for e in s if a <= e[0] < a + 16] for a in range(0, l, 16)]
def acordes(p, ritmo=(0,), base="ac"):
    """un acorde por compas con las tres primeras notas distintas de la voz, repetido en los pasos que diga el ritmo"""
    o = []
    for k, c in enumerate(compases(p)):
        q = []
        for _, n, _, _ in c:
            if n is not None and n not in q and len(q) < 3: q.append(n)
        if not q: o.append((16 * k, None, "koto", False)); continue
        nom = acorde(q, base)
        for r in ritmo: o.append((16 * k + r, min(q), nom, False))
    return o, p[1]
def rellena(p, inst, menos=0):
    """en los silencios largos de la melodia contesta un eco de sus ultimas notas"""
    s, l = p; o = []; ult = []
    for j, (t, n, i, z) in enumerate(s):
        fin = s[j + 1][0] if j + 1 < len(s) else l; o.append((t, n, i, z))
        if n is None and fin - t >= 4 and len(ult) > 1: o.pop(); o += [(t + 2 * k, m + menos, inst, False) for k, m in enumerate(ult[-((fin - t) // 2):][:(fin - t) // 2])]; 
        elif n is not None: ult = (ult + [n])[-3:]
    return o, l
def dobla(tema, f):
    nom, tempo, v = tema; w = f(*v); assert len({x[1] for x in w}) == 1, (nom, [x[1] for x in w]); return nom, tempo, tuple(une(a, b) for a, b in zip(v, w))
def toca(tema, f): nom, tempo, v = tema; return nom, tempo, f(*v)
def luna():
    t = toca(C.luna(), lambda a, b, c: (rellena(a, "kotoeco"), b, c))
    return dobla(t, lambda a, b, c: (cambia(a, {"shaku": "campana"}), acordes(b, (0, 6, 8, 14)), cambia(c, {"hondo": "hondo2"})))
def camino():                                          # la melodia repite dos veces cada mitad: la segunda vez cambian los timbres
    def f(a, b, c):
        s, l = a; h = l // 4; r = lambda k: ([(t - k * h, *x) for t, *x in s if k * h <= t < (k + 1) * h], h); q = lambda k: ([(t - k * h, *x) for t, *x in b[0] if k * h <= t < (k + 1) * h], h)
        return une(r(0), cambia(r(1), {"shami": "filo"}), rellena(r(2), "kotoeco"), cambia(r(3), {"flauta": "campana"})), une(q(0), acordes(q(3), (2, 6, 10, 14), "gol"), q(2), acordes(q(3), (0, 6, 12))), c
    return toca(C.camino(), f)
def tejados():
    def f(a, b, c):
        s, l = a; h = l // 4; r = lambda v, k: ([(t - k * h, *x) for t, *x in v[0] if k * h <= t < (k + 1) * h], h)
        return une(r(a, 0), cambia(r(a, 1), {"koto": "shamif"}), r(a, 2), cambia(r(a, 3), {"koto": "metal"})), une(r(b, 0), r(b, 1), acordes(r(b, 1), (0, 8)), r(b, 3)), cambia(c, {"bajo": "bajop"})
    return toca(C.tejados(), f)
def tormenta(): return dobla(C.tormenta(), lambda a, b, c: (cambia(a, {"metal": "filo", "shaku": "sierra"}), acordes(b, (0, 3, 6, 8, 11, 14), "gol"), c))
def templo(): return dobla(toca(C.templo(), lambda a, b, c: (cambia(a, {"campana": "anillo"}), b, cambia(c, {"bajo": "bajop"}))), lambda a, b, c: (cambia(a, {"anillo": "shaku", "flauta": "metal"}), acordes(b), c))
def shogun(): return toca(C.shogun(), lambda a, b, c: (cambia(a, {}), b, c))
def victoria(): return dobla(toca(C.victoria(), lambda a, b, c: (rellena(a, "kotoeco"), b, cambia(c, {"bajo": "bajop"}))), lambda a, b, c: (cambia(a, {"metal": "filo"}), acordes(b, (0, 6, 8, 14)), c))
def derrota(): return toca(C.derrota(), lambda a, b, c: (a, b, c))
TEMAS = [luna, camino, tejados, tormenta, templo, shogun, victoria, derrota]
