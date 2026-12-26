"""Compila juego.c para el PC (lo del Z80, imitado en pc.c) junto al game.c del QL, para compararlos. Uso: python3 -B pc.py SALIDA"""
import os, re, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); SR = AQ + "/../src"; sys.path.insert(0, SR)
import build, genera, graficos as G
sal = sys.argv[1]; T = sal + ".d"; os.makedirs(T, exist_ok=True); (ban, ds, bal, f), _ = build.datos()
o = ["static const signed char H%d[]={%s};" % (i, ",".join(str(int(c)) for r in s for c in r)) for i, (_, s) in enumerate(ds)]
o.append("static const struct{ const signed char*d; int w,h; } HOJA[]={%s};" % ",".join("{H%d,%d,%d}" % (i, len(s[0]), len(s)) for i, (_, s) in enumerate(ds)))
for b in (4, 5, 7): o.append("static const u8 B%d[16384]={%s};" % (b, ",".join(map(str, ban[b]))))
o.append("static const u8 BALD0[]={%s};" % ",".join(str(x) for s in bal for x in genera.crudo(s))); o.append("static const u16 FUENTE0[59]={%s};" % ",".join(str(f.get(chr(c), 0)) for c in range(32, 91)))
hw = [0x14, 0x04, 0x15, 0x1C, 0x18, 0x1D, 0x0C, 0x05, 0x0D, 0x16, 0x06, 0x17, 0x1E, 0x00, 0x1F, 0x0E, 0x07, 0x0F, 0x12, 0x02, 0x13, 0x1A, 0x19, 0x1B, 0x0A, 0x03, 0x0B]
o.append("static const u8 CHIP[32][3]={%s};" % ",".join("{%d,%d,%d}" % (G.rgb27(hw.index(c)) if c in hw else (255, 0, 255)) for c in range(32)))
open(T + "/hoja.h", "w").write("\n".join(o))
j = open(SR + "/juego.c").read().replace("typedef unsigned int u16; typedef int s16;", "typedef unsigned short u16; typedef short s16;")
j = re.sub(r"\(u16\)(lista\[\w\]|g\b|\(BALD|\(b\?|\(\(b\?)", r"(u16)(unsigned long)\1", j); j = j.replace("(u8*)lfin[b]", "(u8*)(BASE|lfin[b])").replace("ts=(u16)(b?tr1:tr0)", "ts=(u16)(unsigned long)(b?tr1:tr0)")
j = j.replace("extern const u8 BALD[]; extern const u16 FUENTE[59];", "extern u8 BALD[2048]; extern u16 FUENTE[59];").replace("void main(void){", "void principal(void){")
j = j.replace("    teclas(); miraM(); t=(k&4", "    ronda(); teclas(); miraM(); t=(k&4"); assert "ronda()" in j
open(T + "/juego_pc.h", "w").write(j)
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
a = subprocess.Popen(["gcc", *C, "-DTEST", "-I" + AQ + "/../../src/juego", "-c", T + "/ql.c", "-o", T + "/ql.o"]); subprocess.run(["gcc", *C, "-DSIMULA", *sys.argv[2:], "-I" + T, "-I" + SR, "-c", AQ + "/pc.c", "-o", T + "/pc.o"], check=True); assert a.wait() == 0
subprocess.run(["gcc", *C, "-no-pie", "-Wl,--section-start=.bss=0x20000000", T + "/pc.o", T + "/ql.o", "-o", sal], check=True)
