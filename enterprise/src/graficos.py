"""Dibujos de El Roningasa Ronin para el Enterprise 128: los del Amstrad, pasados a los 16 colores de aqui.
Tintas 0-7: propias de cada linea de la pantalla (0 cielo, 1 blanco, 2 amarillo, 3 naranja, 4 piel, 5-7 suelo claro, medio y oscuro).
Tintas 8-15: fijas (oscuro, rojo, verde, paja, azul, malva, celeste, gris)."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); CPC = os.path.join(AQ, "../../cpc/src"); sys.path.insert(1, CPC)
import importlib.util
def cpc(n):
    s = importlib.util.spec_from_file_location("cpc_" + n, os.path.join(CPC, n + ".py")); m = importlib.util.module_from_spec(s); a = sys.path[:]; sys.path.insert(0, CPC); g = sys.modules.pop("graficos", None)
    s.loader.exec_module(m); sys.path[:] = a
    if g: sys.modules["graficos"] = g
    return m
G = cpc("graficos")
T = -1
CIE, BLA, AMA, NAR, PIE, CLA, MED, OSC, NEG, ROJ, VER, PAJ, AZU, MAL, CEL, GRI = range(16)
BIAS = 0x18
def color(r, g, b):
    """rojo y verde 0-7, azul 0-3 -> byte del chip"""
    return (r >> 2 & 1) | (g >> 2 & 1) << 1 | (b >> 1 & 1) << 2 | (r >> 1 & 1) << 3 | (g >> 1 & 1) << 4 | (b & 1) << 5 | (r & 1) << 6 | (g & 1) << 7
def rgb(c): r = (c & 1) << 2 | (c >> 3 & 1) << 1 | c >> 6 & 1; g = (c >> 1 & 1) << 2 | (c >> 4 & 1) << 1 | c >> 7 & 1; b = (c >> 2 & 1) << 1 | c >> 5 & 1; return r * 255 // 7, g * 255 // 7, b * 255 // 3
TODOS = [rgb(c) for c in range(256)]
def cerca(p, peso=(.6, 1, .45)): return min(range(256), key=lambda c: sum(k * (a - b) ** 2 for k, a, b in zip(peso, p, TODOS[c])))
MAPA = {T: T, G.NEG: NEG, G.BLA: BLA, G.AMA: AMA, G.NAR: NAR, G.ROJ: ROJ, G.AZU: AZU, G.CEL: CEL, G.MAG: MAL, G.VER: VER, G.PIE: PIE, G.GRI: GRI, G.LAM: MED, G.LAO: OSC, G.LAC: CLA, G.ESC: PAJ, G.CUE: OSC}
SHO = dict(MAPA); SHO.update({G.CUE: CLA, G.MAG: MED, G.VER: OSC})                 # el Shogun lleva los tres tonos del suelo, que en el combate son suyos
def pasa(s, m=MAPA): return [[m[c] for c in r] for r in s]
def hexa(t): return [[T if c == "." else int(c, 16) for c in r] for r in t.split()]
# los enemigos, a manchas lisas: sombrero y pantalon de su color (D), chaqueta blanca con sombra gris
_NC = "....DD.... ..DDDDDD.. .DDDDDDDD. ...4848... ...4444... "
NINJA = dict(n0=_NC + "..11111F.. .411111F4. ...111F... ...DDDD... ..DD..DD.. ..DD..DD..",
             n1=_NC + "..11111F.. 4111111F4. ...111F... ...DDDD... ..DD..DD.. .DD....DD.",
             n2=_NC + "..11111F.. ..41114F.. ...111F... ...DDDD... ...DDDD... ....DD....")
TREPA = "..22.. .22223 222223 4.33.. EEEEC. .EEECC .EEEC4 .9999. .EECC. .33.CC ....33"          # de espaldas, justo el ancho de la escalera
def dibujos():
    """(nombre, puntos, clase): solo mirando a la derecha; el otro lado lo saca el Enterprise. Clase 1 = ninja, 2 = Shogun, 3 = proyectil, que no se vuelve (el malva es el color de su sombrero)"""
    o = []
    for k in ("pie", "anda1", "anda2", "tira", "salta", "trepa1", "cuerda1", "cuerda2", "tumba"): o.append(("P_" + k, hexa(TREPA) if k == "trepa1" else pasa(G.lee(G.P[k])), 0))
    for k in ("n0", "n1", "n2"): o.append(("E_" + k, hexa(NINJA[k]), 1))
    for k, s in G.O.items(): o.append(("O_" + k, pasa(G.lee(s)), 3))
    for n in range(4): o.append(("S%d" % n, pasa(G.shogun(n), SHO), 2))
    return o
BALD = list(G.BALD) + ["puertaCI", "puertaAI"]           # la puerta es de dos hojas: la izquierda va en la casilla de al lado, si esta libre
PROPIAS = {}
def _hoja(k, der): PROPIAS[k] = hexa(der); PROPIAS[k + "I"] = [r[::-1] for r in PROPIAS[k]]
_hoja("puertaC", "222222 899992 893392 893392 899992 819992 819992 893392 893392 899992 222222")
_hoja("puertaA", "222222 AAAA92 AAAA92 AAAA92 AAAA92 AAAA92 AAAA92 AAAA92 AAAA92 AAAA92 222222")
_cartel = hexa("AAAAAAAAAAAAAAAAAA A8888888888888888A A8111818181118111A A8188818188188818A A8118881888188818A A8188818188188818A A8111818181118818A A8888888888888888A AAAAAAAAAAAAAAAAAA 1F000000000000001F 1F000000000000001F"); PROPIAS.update({"cartel%d" % i: [r[6 * i:6 * i + 6] for r in _cartel] for i in range(3)})
def baldosas():
    """0 = se ve el paisaje"""
    o = []
    for k in BALD:
        if k in PROPIAS: o.append(PROPIAS[k]); continue
        s = pasa(G.lee(G.B[k])); s = [[CIE if c == T else c for c in r] for r in s]
        if k == "cuerda": s = [[PAJ if c == OSC else c for c in r] for r in s]
        o.append(s)
    return o
def dos(a, b): return G_pix(a, 0) | G_pix(b, 1)
def G_pix(c, d): return ((c & 1) << 7 | (c >> 2 & 1) << 5 | (c >> 1 & 1) << 3 | (c >> 3 & 1) << 1) >> d
def crudo(s): return bytes(dos(max(int(r[i]), 0), max(int(r[i + 1]), 0)) for r in s for i in range(0, len(r), 2))
# tonos del suelo: claro, medio, oscuro
C = color
SUELO = [(C(4, 5, 3), C(2, 3, 3), C(1, 1, 2)), (C(7, 5, 2), C(5, 2, 1), C(3, 1, 0)), (C(7, 4, 3), C(5, 2, 3), C(2, 0, 1)), (C(4, 7, 1), C(1, 5, 1), C(0, 2, 1)),
         (C(4, 7, 3), C(1, 5, 2), C(0, 2, 2)), (C(7, 7, 1), C(5, 4, 0), C(3, 2, 0)), (C(6, 6, 3), C(4, 4, 2), C(2, 2, 1)), (C(7, 5, 1), C(6, 3, 0), C(3, 1, 0))]
FASES = [(C(1, 6, 3), C(1, 1, 3), C(6, 1, 1)), (C(7, 3, 1), C(5, 0, 2), C(7, 6, 0)), (C(7, 7, 0), C(6, 1, 0), C(6, 1, 3))]          # el Shogun: acento, armadura y detalle
