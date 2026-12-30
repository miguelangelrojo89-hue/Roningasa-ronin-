"""Compila juego.c para el PC (lo del Z80 y la memoria a trozos, imitado en pc.c) junto al game.c del QL, para compararlos. Uso: python3 -B pc.py SALIDA"""
import os, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; sys.path.insert(0, SR)
import build, genera, graficos as G
sal = sys.argv[1]; T = sal + ".d"; os.makedirs(T, exist_ok=True); mus, ff, fd = build.datos(); ds = G.dibujos()
nums = lambda b: ",".join(map(str, b)); o = []
esp = lambda s: [r[::-1] for r in s]; H = []                      # en el orden de los numeros de dibujo: los que se vuelven, de dos en dos
for k, s, c in ds: s = [[max(0, int(v)) for v in r] for r in s]; H += [(k, s, c)] + ([(k + "<", esp(s), c)] if c != 3 else [])
o += ["static const signed char H%d[]={%s};" % (i, ",".join(str(v) for r in s for v in r)) for i, (_, s, _) in enumerate(H)]
o.append("static const struct{ const signed char*d; int w,h,c; } HOJA[]={%s};" % ",".join("{H%d,%d,%d,%d}" % (i, len(s[0]), len(s), c) for i, (_, s, c) in enumerate(H)))
o.append("static const u8 SFF[]={%s},SFD[]={%s};" % (nums(ff), nums(fd)))
inc = open(SR + "/datos.inc").read(); trozo = lambda a: re.split(r"\n_\w+::|\n\t\.area", inc.split("\n" + a + "::")[1])[0]
byt = lambda t: [int(x) for l in re.findall(r"\.db ([\d,]+)", t) for x in l.split(",")]
o.append("static const u8 BALD0[]={%s},DIB0[]={%s},FINA0[]={%s};" % (nums(byt(trozo("_BALD"))), nums(byt(trozo("_DIB"))), nums(byt(trozo("_fina")))))
niv = [byt(x) for x in re.split(r"\nnv\d+:", trozo("_NIVEL"))[1:]]; assert len(niv) == 19; o += ["static const u8 NV%d[]={%s};" % (i, nums(x)) for i, x in enumerate(niv)]
o.append("static const struct{ const u8*d; int n; } NV[19]={%s};" % ",".join("{NV%d,%d}" % (i, len(x)) for i, x in enumerate(niv)))
o.append("static const u8 TRUENO0[]={%s};" % nums(byt(trozo("_TRUENO"))))
o.append("static const u8 NEGRO0[]={%s};" % nums(byt(open(SR + "/negro.inc").read())))
open(T + "/hoja.h", "w").write("\n".join(o))
j = open(SR + "/juego.c").read().replace("typedef unsigned int u16; typedef int s16;", "typedef unsigned short u16; typedef short s16;").replace("void main(void){", "void principal(void){")
j = j.replace("    teclas(); miraM(); t=(k&4", "    ronda(); teclas(); miraM(); t=(k&4"); assert "ronda()" in j
open(T + "/juego_pc.h", "w").write(j)
s = open(AQ + "/../../cpc/pruebas/pc.py").read(); i = s.index("q = open(AQ"); f = s.index("C = [\"-O1\""); exec(s[i:f].rsplit(";", 1)[0].replace('open(T + "/ql.c", "w").write(q)', ""))   # el del QL, preparado igual que para el CPC
open(T + "/ql.c", "w").write(q); C = ["-O1", "-g", "-w", "-fsanitize=address,undefined", "-fno-sanitize=shift,signed-integer-overflow,alignment", "-fno-sanitize-recover=undefined", "-fno-pie"]
a = subprocess.Popen(["gcc", *C, "-DTEST", "-I" + AQ + "/../../src/juego", "-c", T + "/ql.c", "-o", T + "/ql.o"]); subprocess.run(["gcc", *C, "-DPC", *sys.argv[2:], "-I" + T, "-I" + SR, "-c", AQ + "/pc.c", "-o", T + "/pc.o"], check=True); assert a.wait() == 0
subprocess.run(["gcc", *C, "-no-pie", "-Wl,--section-start=.bss=0x20000000", T + "/pc.o", T + "/ql.o", "-o", sal], check=True)
