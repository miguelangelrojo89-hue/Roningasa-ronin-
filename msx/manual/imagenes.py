"""Fotos de img/ para el manual: pantallas del juego en openMSX (una copia del cartucho que ensena escenas preparadas) y los dibujos sueltos. Uso: imagenes.py"""
import os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
AQ = os.path.dirname(os.path.abspath(__file__)); RA = AQ + "/../.."; sys.path[:0] = [AQ + "/../src", AQ + "/../pruebas"]
import dibujos as D, omsx
T = tempfile.mkdtemp(); PAL = D.PAL.astype(np.uint8)
def sale(im, n): im.convert("RGB").quantize(32, dither=0).save("%s/img/%s.png" % (AQ, n), optimize=True)
def pinta(a, z=8): return Image.fromarray(PAL[np.array(a)]).resize((len(a[0]) * z, len(a) * z), 0)
def foto(n, c=(0, 0, 256, 192)):                                                         # alguna foto sale en negro: por eso hay dos
    im = max((Image.open(f).convert("RGB") for f in ("%s/%s.png" % (T, n), "%s/%s.2.png" % (T, n)) if os.path.exists(f)), key=lambda i: sum(i.convert("L").histogram()[60:])); assert sum(im.convert("L").histogram()[60:]) > 2000, n; assert im.size == (320, 240); return im.crop((32 + c[0], 24 + c[1], 32 + c[2], 24 + c[3])).resize((2 * (c[2] - c[0]), 2 * (c[3] - c[1])), 0)
# ---------- la copia con las escenas
for f in os.listdir(RA):
    if f not in ("msx", ".git"): os.symlink(os.path.abspath(RA + "/" + f), T + "/" + f)
shutil.copytree(AQ + "/../src", T + "/msx/src", ignore=shutil.ignore_patterns("__pycache__")); s = open(T + "/msx/src/juego.c").read(); a = s.index("static const char*const CON[]"); b = s.index("#ifndef NIVEL0"); N = []
def E(n): N.append(n); return "para(%d);" % len(N)
def F(n): return "quietos(); fc=2; ec=9; pinta(); " + E(n)
P = lambda n, x, y, f: "pon(%d,%d,%d,%d);" % (n, x, y, f)
esc = ["for(i=1;i<20;i++){ lvl=i-1; load(1); nuevo=0; entrada(); quietos(); fc=2; ec=9; pinta(); para(i); }"]; N += ["nivel%d" % i for i in range(1, 20)]
esc += [P(4, 4, 6, 1) + F("escalera"), P(10, 16, 9, 1) + F("cuerda"), P(10, 5, 9, -1) + F("rocas"), P(1, 21, 13, 1) + "en[nen-1].x=22; quietos(); p.air=3; p.ja=3; fc=2; ec=9; pinta();" + E("salto"),
 P(1, 11, 13, 1) + "p.prone=1; en[nen-1].x=15; en[nen-1].face=-1; eb[0].on=1; eb[0].d=-1; eb[0].xf=(13*8+2)*4; eb[0].y=13*12+5;" + F("agacha"),
 P(1, 10, 13, 1) + "p.swing=3; en[nen-1].x=14; en[nen-1].face=-1; pb[0].on=1; pb[0].d=1; pb[0].xf=(12*8+4)*4; pb[0].y=13*12+5;" + F("disparo"),
 "for(i=1;i<4;i++){ pon(20,6,13,1); state=0; bshow=1; entrada(); bx0=i==3?19:21; bphase=i; bhp=i==1?9:i==2?5:2; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1; if(i==1){ bp[0].on=1; bp[0].kind=0; bp[0].d=-1; bp[0].xf=14*32; p.air=3; } if(i==2){ bp[0].on=1; bp[0].kind=1; bp[0].d=-1; bp[0].xf=15*32; p.prone=1; bjt=4; } if(i==3){ bst=3; bt1=60; p.swing=2; pb[0].on=1; pb[0].d=1; pb[0].xf=11*32; pb[0].y=13*12+5; } quietos(); fc=2; ec=9; pinta(); para(%d+i); }" % len(N)]
N += ["fase1", "fase2", "fase3"]; esc += ["boss=0; score=40300; state=4; aviso();" + E("victoria")]
s = s[:a] + """void para(u8 n){ u8 i; n; for(i=0;i<32;i++) espera(tics); }
static void pon(u8 n,s8 a,s8 b,s8 f){ lvl=n-1; load(1); nuevo=0; entrada(); p.x=a; p.y=b; p.face=f; }
void main(void){ u8 i,r; for(i=0;i<GH*12;i++) rowof[i]=i/12; for(i=0;i<GH*12+20;i++){ r=i%36; lin[i]=i/36*32+(r<24?r:24+((r-24)*2+1)/3); }
  rs=0xACE1; musica=1; tope=0xFFFF; vdp(); lives=3; for(i=0;i<60;i++) espera(tics);
  """ + "\n  ".join(esc) + "\n  for(;;); }\n"
open(T + "/msx/src/juego.c", "w").write(s); rom = T + "/escenas.rom"; r = subprocess.run([sys.executable, "-B", "build.py", rom], cwd=T + "/msx/src", env=dict(os.environ, ALLOCS="2000"), capture_output=True, text=True); assert os.path.exists(rom), r.stdout + r.stderr
S = omsx.simbolos(rom); g = [(.1, "set ::N {%s}; debug set_bp %d {} {set n [lindex $::N [expr {[reg A]-1}]]; after time .3 [list foto %s/$n.png]; after time .55 [list foto %s/$n.2.png]; di $n}" % (" ".join(N), S["_para"], T, T)), (90, "exit")]
v = omsx.corre(rom, g, vel=400); assert v == N, (v, N)
omsx.corre(AQ + "/../roningasa_ronin_msx.rom", [(6, "foto %s/carga.png" % T), (8, "baja 8 1"), (8.2, "sube 8 1"), (10, "foto %s/menu1.png" % T), (10.2, "exit")])
for i in range(1, 20): sale(foto("nivel%d" % i, (0, 0, 256, 160)), "nivel%d" % i)
for n in ("carga", "menu1", "victoria", "fase1", "fase2", "fase3"): sale(foto(n), n)
sale(foto("disparo"), "pantalla"); sale(foto("menu1", (0, 57, 256, 137)), "paisaje")
for n, x, y in (("escalera", 16, 40), ("cuerda", 96, 72), ("salto", 136, 96), ("agacha", 88, 96), ("disparo", 80, 96), ("rocas", 24, 64)): sale(foto(n, (x, y, x + 96, y + 64)), "m_" + n)
# ---------- dibujos sueltos
L = dict(H=10, S=11, B=7, R=8)
for n, k in (("r_anda", "anda1"), ("r_pie", "pie"), ("r_trepa", "trepa1")): sale(pinta([[L.get(c, 1) for c in r] for r in D.P[k]]), n)
for n, c in (("aka", 8), ("murasaki", 13), ("midori", 3), ("ki", 10)): sale(pinta([[(c if j < 3 else 15) if q == "#" else 1 for q in r] for j, r in enumerate(D.E["n0"])]), n)
co = lambda l: D.MAPA0.get(l, D.LET[l])
for n, f in (("llave", ["llave"]), ("puerta", ["puertaC"]), ("moneda", ["moneda0"]), ("cuerda", ["cuerda"] * 4), ("roca", ["roca"]), ("columna", ["col1"]), ("pinchos", ["pinchos"] * 3)):
    s = ["".join(r) for r in zip(*(D.B[k] for k in f))]; sale(pinta([[co(c) for c in r] for r in (s[:8] if n == "moneda" else s)]), n)
sale(pinta([[co(c) for c in r] for r in D.B["escalera"] * 2]), "escalera")
for k, (n, X, x, A, a) in enumerate(((0, 9, 8, 7, 5), (2, 11, 10, 3, 2), (3, 13, 13, 9, 6))):                             # el Shogun, con dos colores por cada ocho puntos, como en el juego
    D.MAPA0.update(X=X, x=x, A=A, a=a); o = []
    for r in D.shogun(n): q = [D.pareja(r[i:i + 8], False) for i in (0, 8, 16)]; o.append([co(t) if v >> 7 - i & 1 else co(p) for v, t, p in q for i in range(8)])
    sale(pinta(o), "s%d" % (k + 1))
shutil.rmtree(T)
