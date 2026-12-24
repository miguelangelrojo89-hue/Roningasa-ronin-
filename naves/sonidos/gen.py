"""Genera sonidos_bas: probador de efectos para el QL. Paso: duracion, tono1, tono2, intervalo, salto, vueltas, difuso, azar, espera (1/50 s)."""
import os
L = [("PIUM CLASICO", [(2700, 1, 90, 60, 2, 0, 0, 0, 7)]),
     ("ZAP CORTO", [(1000, 1, 45, 70, 4, 0, 0, 0, 4)]),
     ("LASER TRIPLE", [(2400, 2, 40, 60, 3, 15, 0, 0, 6)]),
     ("CANON GRAVE", [(2300, 20, 180, 100, 7, 0, 0, 0, 6)]),
     ("RAYO QUE SUBE", [(1600, 3, 60, 80, -3, 0, 0, 0, 5)]),
     ("TRINO METAL", [(2400, 3, 14, 110, 5, 0, 0, 0, 6)]),
     ("PLASMA SUCIO", [(2300, 5, 90, 110, 4, 0, 10, 0, 6)]),
     ("ZUMBIDO", [(2300, 1, 110, 25, 7, 15, 0, 0, 6)]),
     ("AGUJA", [(700, 1, 12, 80, 1, 0, 0, 0, 3)]),
     ("DOBLE GOLPE", [(420, 1, 20, 60, 3, 0, 0, 0, 2), (1700, 8, 110, 70, 4, 0, 0, 0, 5)])]
D = [("CRUJIDO", [(4600, 40, 90, 60, 3, 0, 15, 15, 12)]),
     ("RUIDO QUE CAE", [(6500, 12, 250, 200, 7, 0, 12, 13, 15)]),
     ("POP SECO", [(1900, 20, 200, 70, 7, 0, 13, 0, 5)]),
     ("TRUENO", [(9500, 150, 250, 300, 3, 0, 14, 14, 22)]),
     ("CHATARRA", [(5200, 6, 120, 90, 7, 15, 11, 12, 13)]),
     ("SILBIDO Y BUM", [(2300, 1, 100, 60, 3, 0, 0, 0, 5), (4600, 90, 250, 150, 5, 0, 14, 13, 11)]),
     ("DOBLE ESTALLIDO", [(1600, 30, 200, 80, 7, 0, 14, 0, 5), (3800, 70, 250, 120, 6, 0, 14, 13, 10)]),
     ("DESPLOME", [(6500, 2, 250, 60, 2, 0, 0, 0, 15)]),
     ("CHISPAS", [(5200, 2, 60, 350, 7, 0, 0, 15, 13)]),
     ("GRAN EXPLOSION", [(1500, 10, 160, 60, 7, 0, 13, 0, 4), (4200, 60, 220, 120, 5, 0, 15, 14, 10), (9000, 150, 250, 350, 4, 0, 15, 14, 21)])]
def orden(p):
    """Los 8 bytes que BEEP manda al 8049 (comprobados con el emulador) y la espera en fotogramas de 1/25 s."""
    d, a, b, gx, gy, w, f, r, t = p
    return [(a + 1) & 255, (b + 1) & 255, gx & 255, gx >> 8, d & 255, d >> 8, (gy & 15) << 4 | w, r << 4 | f, (t + 1) // 2]
def cabecera():
    ini, pasos = [0, 0], []                               # el numero 0 no existe
    for l, d in zip(L, D):
        for _, ps in (l, d): pasos += map(orden, ps); ini.append(len(pasos))
    return ("static const u8 SON_INI[22]={%s};\nstatic const u8 SON_PASO[%d][9]={%s};\n" % (",".join(map(str, ini)), len(pasos), ",".join("{%s}" % ",".join(map(str, p)) for p in pasos)))
if __name__ == "__main__":
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonidos_bas.txt")).read().rstrip("\n").split("\n")
    n = 3000
    for l, d in zip(L, D):
        for nom, pasos in (l, d):
            t.append('%d DATA "%s",%d' % (n, nom, len(pasos))); n += 10
            for p in pasos: assert len(p) == 9; t.append("%d DATA %s" % (n, ",".join(map(str, p)))); n += 10
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonidos_bas"), "w", newline="\n").write("\n".join(t) + "\n")
