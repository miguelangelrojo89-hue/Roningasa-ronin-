"""Compila juego.c para el PC (el motor, imitado en pc.c) junto al game.c del QL, para compararlos. Uso: python3 -B pc.py SALIDA"""
import os, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; sys.path.insert(0, SR)
import genera
sal = os.path.abspath(sys.argv[1]); T = sal + ".d"; os.makedirs(T, exist_ok=True); b, h, spr = genera.bloques(); F = b.pop("FUENTE"); L = b.pop("LARGOS"); b["LETRAS"] = genera.letras(); lis = lambda v: ",".join(map(str, v))
o = ["const unsigned char %s[]={%s};" % (k, lis(v)) for k, v in b.items()] + ["const unsigned short %s[]={%s};" % (n, lis(v[i] | v[i + 1] << 8 for i in range(0, len(v), 2))) for n, v in (("FUENTE", F), ("LARGOS", L))]
o += ["static const unsigned char spr%d[]={%s};" % (i, lis(x)) for i, (_, _, x) in enumerate(spr)] + ["static const unsigned char*const SPRP[]={%s};" % ",".join("spr%d" % i for i in range(len(spr))), "static const unsigned char SPRW[]={%s},SPRA[]={%s};" % (lis(x[0] for x in spr), lis(x[1] for x in spr)), "const unsigned char rowof[192]={%s};" % lis(i // 12 for i in range(192))]
open(T + "/datos_pc.h", "w").write("#define NBAL %d\n#define NSPR %d\n" % (len(genera.D.BALD), len(spr)) + "\n".join(o)); open(T + "/datos.h", "w").write("\n".join(h) + "\n")
j = open(SR + "/juego.c").read().replace("typedef unsigned int u16; typedef int s16;", "typedef unsigned short u16; typedef short s16;").replace("void main(void){", "void principal(void){"); open(T + "/juego_pc.h", "w").write(j)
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
open(T + "/ql.c", "w").write(q); C = ["-O1", "-g", "-w", "-fsanitize=address,undefined", "-fno-sanitize=shift,signed-integer-overflow,alignment", "-fno-sanitize-recover=undefined"]
a = subprocess.Popen(["gcc", *C, "-DTEST", "-I" + AQ + "/../../src/juego", "-c", T + "/ql.c", "-o", T + "/ql.o"]); subprocess.run(["gcc", *C, "-I" + T, "-I" + AQ, "-c", AQ + "/pc.c", "-o", T + "/pc.o"], check=True); assert a.wait() == 0
subprocess.run(["gcc", *C, T + "/pc.o", T + "/ql.o", "-o", sal], check=True)
