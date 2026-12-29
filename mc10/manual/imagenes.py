"""Fotos de img/ para el manual: el programa, en el simulador de procesador de GDB (../pruebas/prueba.py), pinta cada escena en su memoria de pantalla; los dibujos sueltos salen de dibujos.py.
Uso: python3 -B imagenes.py SIMULADOR CARPETA"""
import os, sys
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + "/../pruebas"); import prueba as Q, ver
D = Q.B.D; os.makedirs(AQ + "/img", exist_ok=True)
PX, PY, AIR, PRONE, SWING, JA, FACE, MX, MY, STATE, COINS, LLAVE, HUD, LIVES, SCORE, FC, EC, NUEVO, BHP, BFASE, BST, BT1, BX0 = 0x83, 0x84, 0x87, 0x89, 0x8A, 0x8B, 0x8C, 0x8D, 0x8E, 0x90, 0x91, 0x92, 0x93, 0x96, 0x97, 0x9F, 0xA0, 0xA2, 0xBE, 0xBF, 0xC0, 0xC1, 0xCD
ENEM, ESTR, MODO = 0x4E00, 0x4E60, 16; NIV = [Q.B.N.casillas(f) for f in Q.B.N.niveles()]
def escena(x, y, cara=1, *mas):
    """el ronin quieto en (x, y) y todo parado"""
    o = [(PX, x), (PY, y), (FACE, cara), (NUEVO, 2), (STATE, 0), (LIVES, 3), (FC, 2), (EC, 9)] + [(a, 0) for a in (AIR, PRONE, SWING, JA, MX, MY)] + [(ESTR + 8 * i, 0) for i in range(8)]
    return o + [*mas]
def quietos(n): return [(ENEM + 16 * i + j, 0) for i in range(sum(c in (20, 21) for c in NIV[n - 1])) for j in (9, 10, 11)]
def guardia(n, x, cara): i = sum(c in (20, 21) for c in NIV[n - 1]) - 1; return [(ENEM + 16 * i, x), (ENEM + 16 * i + 1, 13), (ENEM + 16 * i + 7, cara)]
def estrella(i, x32, d): return [(ESTR + 8 * i, 1), (ESTR + 8 * i + 1, 13), (ESTR + 8 * i + 2, x32 >> 8), (ESTR + 8 * i + 3, x32 & 255), (ESTR + 8 * i + 4, d)]
def onda(clase, x32): return [(ENEM, 1), (ENEM + 1, clase), (ENEM + 2, x32 >> 8), (ENEM + 3, x32 & 255), (ENEM + 4, -1)]
def dos(a, v): return [(a, v >> 8), (a + 1, v & 255)]
def sale(im, n): im.convert("RGB").quantize(4, dither=0).save("%s/img/%s.png" % (AQ, n), optimize=True)
def dibujo(a, n):
    im = Image.new("RGB", (len(a[0]), len(a)), ver.P[2])
    for y, l in enumerate(a):
        for x, c in enumerate(l.replace("c", "R")): im.putpixel((x, y), ver.P[D.COL[c]])
    sale(im.resize((im.width * 12, im.height * 12), 0), n)
E_ = {"nivel%d" % n: (n, [e for e in escena(NIV[n - 1].index(19) % 32, NIV[n - 1].index(19) // 32) + quietos(n)]) for n in range(1, 20)}
E_["m_escalera"] = 4, escena(4, 6) + quietos(4); E_["m_cuerda"] = 10, escena(16, 9) + quietos(10); E_["m_rocas"] = 10, escena(5, 9, -1) + quietos(10)
E_["m_salto"] = 1, escena(21, 13, 1, (AIR, 3), (JA, 3)) + quietos(1) + guardia(1, 22, -1); E_["m_agacha"] = 1, escena(11, 13, 1, (PRONE, 1)) + quietos(1) + guardia(1, 15, -1) + estrella(4, 13 * 32 + 8, -1)
E_["m_disparo"] = 1, escena(10, 13, 1, (SWING, 3)) + quietos(1) + guardia(1, 14, -1) + estrella(0, 12 * 32 + 16, 1); E_["pantalla"] = 1, E_["m_disparo"][1] + dos(SCORE, 1500) + [(COINS, 7)]
for i in 1, 2, 3:
    e = escena(6, 13, 1, (BX0, 19 if i == 3 else 21), (BFASE, i), (BHP, (9, 5, 2)[i - 1]), (COINS, 24)) + dos(SCORE, (32900, 34100, 35000)[i - 1])
    e += [(AIR, 3), (JA, 3)] + onda(0, 14 * 32) if i == 1 else [(PRONE, 1)] + onda(1, 15 * 32) if i == 2 else [(BST, 3), (BT1, 60), (SWING, 2)] + estrella(0, 11 * 32, 1); E_["fase%d" % i] = 20, e
E_["victoria"] = 20, escena(6, 13, 1, (STATE, 4), (COINS, 24), (BHP, 0)) + dos(SCORE, 40300)
if __name__ == "__main__":
    r = [(k, Q.haz("man_" + k, n - 1, 9999, 0, MODO, e)) for k, (n, e) in E_.items()] + [("menu1", Q.haz("man_menu", 0, 1, 0, 0 or 32))]; V = {}
    for i in range(0, len(r), 8):
        p = [(k, d, Q.corre(d)) for k, d in r[i:i + 8]]
        for k, d, q in p: q.wait(60); z = open(d + "/sal", "rb").read(); assert len(z) >= Q.COLA, k; V[k] = ver.pinta(z[-Q.COLA:][:3072])
    for k, im in V.items():
        if k[:2] == "m_":
            n, e = E_[k]; x, y = dict(e)[PX], dict(e)[PY]; x0 = max(8, min(136 - 72, 16 + 4 * x - 32)); y0 = max(12, min(102 - 48, 12 + 6 * y - 18)); im = im.crop((x0, y0, x0 + 72, y0 + 48))
        elif k[:5] == "nivel": im = im.crop((8, 12, 136, 102))
        sale(im.resize((im.width * 6, im.height * 6), 0), k)
    m = V["menu1"]; f = lambda a: m.crop((8, a[0], 136, a[1])).resize((768, 6 * (a[1] - a[0])), 0); sale(f((6, 54)), "carga")
    for n, k in ("r_anda", "anda1"), ("r_pie", "pie"), ("r_trepa", "trepa1"), ("aka", "n0"), ("murasaki", "n1"), ("midori", "n2"): dibujo(D.P[k], n)
    dibujo([l[::-1] for l in D.P["n1"]], "ki"); C = dict(D.CAS)
    for k, j in enumerate((0, 2, 3)): dibujo(D.JEFE[j], "s%d" % (k + 1))
    for n, k in ("llave", ["llave"]), ("puerta", ["puertaC"]), ("moneda", ["moneda"]), ("cuerda", ["cuerda"] * 3), ("roca", ["roca"]), ("columna", ["col1"]), ("pinchos", ["pinchos"] * 3): dibujo(["".join(q) for q in zip(*(C[x] for x in k))], n)
    dibujo(C["escalera"] * 2, "escalera")
