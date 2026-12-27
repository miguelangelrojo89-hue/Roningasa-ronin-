"""Compila juego.c para el PC (el motor, imitado en pc.c) junto al game.c del QL, para compararlos. Uso: python3 -B pc.py SALIDA [-DAUTO=n -DNIVEL0=n]"""
import os, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; sys.path.insert(0, SR)
import genera, dibujos as D, pantallas
sal = sys.argv[1]; T = sal + ".d"; os.makedirs(T, exist_ok=True); C = genera.C; ds = D.dibujos(); o = ["typedef unsigned char uc; struct Dib{ int h,w[4]; const uc*d[4]; };"]; tab = []
n = lambda b: "{%s}" % ",".join(map(str, b))
for j, (_, s, des) in enumerate(ds):
    r = {d: D.datos(s, d) for d in des}; e = [min(r, key=lambda x: (abs(x - d), x)) for d in (0, 2, 4, 6)]
    o += ["static const uc D%d_%d[]=%s;" % (j, d, n(b)) for d, (b, _) in r.items()]; tab.append("{%d,%s,{%s}}" % (len(s), n(r[x][1] for x in e), ",".join("D%d_%d" % (j, x) for x in e)))
o.append("static const struct Dib DIB[]={%s};" % ",\n".join(tab)); f = C.fuente(); F = genera.FINAS
o.append("static const uc BALD0[]=%s;" % n(b"".join(b"".join(D.bits(r) for r in D.B[k]).ljust(12, b"\0") for k in D.BALD)))
o.append("static const uc FINAS[]=%s;" % n(int(x.ljust(8, "0"), 2) for v in F.values() for x in v.replace(".", "0").replace("#", "1").split()))
o.append("const unsigned short FUENTE[59]=%s;" % n(f.get(chr(c), 0) for c in range(32, 91)))
bit, at = pantallas.menu(); a, b = C.lz("".join("".join(l) for l in C.niveles()).encode()), C.lz(pantallas.lineal(bit[:144]) + at[:18].tobytes())
o.append("static const uc NIV0[]=%s,MENU0[]=%s; unsigned char NIVELES[%d],MENU[%d],BALD[512];" % (n(a), n(b), len(a), len(b))); open(T + "/datos_pc.h", "w").write("\n".join(o))
j = open(SR + "/juego.c").read().replace("typedef unsigned int u16; typedef int s16;", "typedef unsigned short u16; typedef short s16;").replace("extern const u8 BALD[],NIVELES[],MENU[];", "")
j = j.replace("(u8*)(", "(u8*)PM(").replace("(u8*)TRAB", "(u8*)PM(TRAB)").replace("(u8*)FONDO", "(u8*)PM(FONDO)").replace("(u8*)lfin", "PM(lfin)").replace("(u8*)lis)", "PM(lis))")
j = re.sub(r"\(u16\)(\(BALD|NIVELES|MENU|g\b)", r"(u16)(unsigned long)\1", j).replace("void main(void){", "void principal(void){").replace("static const Sitio", "").replace('#include "datos.h"', '#include "datos.h"\n#define PM(a) (M+(u16)(a))')
j = j.replace("    teclas(); miraM(); t=(k&4", "    ronda(); teclas(); miraM(); t=(k&4"); assert "ronda()" in j; open(T + "/juego_pc.h", "w").write(j)
q = open(AQ + "/../../src/juego/game.c").read().replace("typedef unsigned long u32;", "typedef unsigned int u32;").replace("#define MB ((volatile u8*)0x1F000L)", "static volatile u8 MB[8];").replace("#define SCR ((volatile u8*)0x20000L)", "static volatile u8 SCRM[40000]={1};\n#define SCR (SCRM+64)")
q = q.replace("static void sync(void){ MB[4]=1; }", "void ql_cede(void);\nstatic void sync(void){ ql_cede(); }").replace("int main(void){", "int ql_main(void){").replace("u8 lvl=STARTLVL", "u8 lvl=0")
q += """
void ql_teclas(u8 k){ MB[0]=k; MB[1]=MB[2]=0; }
void ql_lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p.x; o[n++]=p.y; o[n++]=p.face; o[n++]=p.air; o[n++]=p.prone; o[n++]=p.swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=en[i].x; o[n++]=en[i].y; o[n++]=en[i].face; o[n++]=en[i].dir; o[n++]=en[i].dead; o[n++]=en[i].cd; }
  for(i=0;i<4;i++){ o[n++]=pb[i].on?pb[i].xf*2+(pb[i].d>0)+pb[i].y*4096:-1; o[n++]=eb[i].on?eb[i].xf*2+(eb[i].d>0)+eb[i].y*4096:-1; o[n++]=bp[i].on?bp[i].xf*4+(bp[i].d>0)*2+bp[i].kind:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
void ql_pon(int nl,int x,int y,int ll,int v){ if(nl>=0) lvl=nl; if(x>=0){ p.x=x; p.y=y; } if(ll>=0) haskey=ll; if(v>=0) lives=v; }
int ql_puerta(void){ return doorx|doory<<8; }
"""
open(T + "/ql.c", "w").write(q); C = ["-O1", "-g", "-w", "-fsanitize=address,undefined", "-fno-sanitize=shift,signed-integer-overflow,alignment", "-fno-sanitize-recover=undefined", "-fno-pie"]
a = subprocess.Popen(["gcc", *C, "-DTEST", "-I" + AQ + "/../../src/juego", "-c", T + "/ql.c", "-o", T + "/ql.o"]); subprocess.run(["gcc", *C, "-DSIMULA", "-DPC", *sys.argv[2:], "-I" + T, "-I" + SR, "-c", AQ + "/pc.c", "-o", T + "/pc.o"], check=True); assert a.wait() == 0
subprocess.run(["gcc", *C, "-no-pie", "-Wl,--section-start=.bss=0x20009000", T + "/pc.o", T + "/ql.o", "-o", sal], check=True)
