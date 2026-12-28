/* El Roningasa Ronin, Oric-1 de 48 K y Atmos. Las reglas son las del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas (casillas de 8 x 12, 50 pasos
   por segundo): el mismo codigo del C64. En pantalla la casilla es de 6 x 12, una columna del Oric. Los colores van por lineas: a la izquierda de cada una hay un cambio de tinta. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s ---------- */
extern volatile u16 tics; extern u8 joy,joyt,tec[8],tema,baja,g[],vn[25],vx[25],vy[25],buf[];
#ifdef __CC65__
extern u8 ax,ay,px,pl,pt,lx,ly,lw,lh,lv; extern const u8*cs; extern u8*cd;
#pragma zpsym("ax")
#pragma zpsym("ay")
#pragma zpsym("px")
#pragma zpsym("pl")
#pragma zpsym("pt")
#pragma zpsym("lx")
#pragma zpsym("ly")
#pragma zpsym("lw")
#pragma zpsym("lh")
#pragma zpsym("lv")
#pragma zpsym("cs")
#pragma zpsym("cd")
#pragma static-locals(on)
#define PANT ((u8*)0xA000)
#define TEXTO ((u8*)0xBF68)
#else
extern u8 ax,ay,px,pl,pt,lx,ly,lw,lh,lv; extern const u8*cs; extern u8*cd,PANT[],TEXTO[];
#define __fastcall__
#endif
extern const u8 rowof[],NIVELES[],TITULO[],PAISAJE[],CARS[]; extern const u16 FUENTE[],LARGOS[];
u8 cell(void); u8 solid(void); u8 supp(void); void pieza(void); void __fastcall__ letra(u8 c); void llena(void); void deslz(void); void leetec(void); void __fastcall__ espera(u8 t); void cambia(void); void dibuja(void); void vaciad(void);
void __fastcall__ pontema(u8 n); void __fastcall__ sonido(u8 n);
#define CELL(x,y) (ax=(x),ay=(y),cell())
#define SOLID(x,y) (ax=(x),ay=(y),solid())
#define SUPP(x,y) (ax=(x),ay=(y),supp())
#define SUENA(n) sonido(n)
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define COL0 6                                   /* columna de pantalla de la primera casilla */
#define Y0 10                                    /* linea de la primera fila */
enum { ROJ=1,VER,AMA,AZU,MAG,CIA,BLA };          /* tintas; con 16 mas, papel */
enum { S_RONIN=0,S_JEFE=1,S_GUARDIA=1,S_ESTRELLA=9,S_ONDA=17,S_HUMO=21 };      /* sitio de cada uno en la lista de dibujos */
/* ---------- estado: lo que mas se usa, en la pagina cero (motor.s) ---------- */
#ifdef __CC65__
#define E_ extern
E_ u8 p_x,p_y,p_sx,p_sy,p_air,p_jl,p_prone,p_swing,p_ja,nen,state,coins,haskey,hud,msg,fireq,lvl,cheat,boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow,bx0,btx,doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadros; E_ s8 p_face,p_mx,p_my,lives,bhp,bdir; E_ u16 score,rs,coinstot;
#pragma zpsym("p_x")
#pragma zpsym("p_y")
#pragma zpsym("p_sx")
#pragma zpsym("p_sy")
#pragma zpsym("p_air")
#pragma zpsym("p_jl")
#pragma zpsym("p_prone")
#pragma zpsym("p_swing")
#pragma zpsym("p_ja")
#pragma zpsym("p_face")
#pragma zpsym("p_mx")
#pragma zpsym("p_my")
#pragma zpsym("nen")
#pragma zpsym("state")
#pragma zpsym("coins")
#pragma zpsym("haskey")
#pragma zpsym("hud")
#pragma zpsym("msg")
#pragma zpsym("fireq")
#pragma zpsym("lvl")
#pragma zpsym("cheat")
#pragma zpsym("lives")
#pragma zpsym("score")
#pragma zpsym("rs")
#pragma zpsym("coinstot")
#pragma zpsym("boss")
#pragma zpsym("bphase")
#pragma zpsym("bst")
#pragma zpsym("bt1")
#pragma zpsym("bjt")
#pragma zpsym("bjf")
#pragma zpsym("batk")
#pragma zpsym("bq")
#pragma zpsym("bqt")
#pragma zpsym("bmvc")
#pragma zpsym("bwalk")
#pragma zpsym("bflash")
#pragma zpsym("bkind")
#pragma zpsym("bshow")
#pragma zpsym("bx0")
#pragma zpsym("btx")
#pragma zpsym("bhp")
#pragma zpsym("bdir")
#pragma zpsym("doorx")
#pragma zpsym("doory")
#pragma zpsym("fc")
#pragma zpsym("ec")
#pragma zpsym("wc")
#pragma zpsym("escc")
#pragma zpsym("pk")
#pragma zpsym("nuevo")
#pragma zpsym("enMenu")
#pragma zpsym("musica")
#pragma zpsym("cambioM")
#pragma zpsym("k")
#pragma zpsym("fin")
#pragma zpsym("cuadros")
#else
#define E_ static
E_ u8 p_x,p_y,p_sx,p_sy,p_air,p_jl,p_prone,p_swing,p_ja,nen,state,coins,haskey,hud,msg,fireq,lvl,cheat,boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow,bx0,btx,doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadros; E_ s8 p_face,p_mx,p_my,lives,bhp,bdir; E_ u16 score,rs,coinstot;
#endif
       /* mx, my, ja: solo para dibujar suave */
static u8 e_x[8],e_y[8],e_sx[8],e_sy[8],e_cd[8],e_dead[8],e_paso[8]; static s8 e_face[8],e_dir[8],e_mx[8],e_my[8]; 
static u8 a_on[8],a_y[8]; static s16 a_xf[8]; static s8 a_d[8];             /* estrellas: 0-3 del ronin, 4-7 de los guardias */
static u8 b_on[4],b_kind[4]; static s16 b_xf[4]; static s8 b_d[4];           /* ondas del Shogun */
static u8 h_x[4],h_y[4],h_t[4];                                              /* nubecillas: solo adorno */

static const u8 JY[5]={0,3,7,8,5}, JT[9]={0,6,11,15,16,15,11,6,0};
/* ---------- pantalla ---------- */
static u16 ultimo; static u8 vio,tinte; 
#define X6(x) ((u8)(x)-((u8)(x)>>2))            /* de los 8 puntos por casilla del QL a los 6 de aqui */
static const u8 ORO[5]={BLA,AMA,AMA,ROJ,ROJ}, FUEGO[5]={AMA,AMA,ROJ,ROJ,MAG}, VERD[5]={BLA,CIA,VER,VER,VER};
static const u8 SUELO[10]={CIA,AMA,VER,CIA,MAG,AMA,CIA,VER,AMA,CIA}, AIRE[10]={CIA,VER,CIA,BLA,CIA,CIA,VER,BLA,CIA,VER};   /* tintas de cada nivel; el ladrillo sale con la contraria */
static void __fastcall__ caja(u8 c,u8 y,u8 w,u8 h,u8 v){ lx=c; ly=y; lw=w; lh=h; lv=v; llena(); }
static void __fastcall__ casilla(u8 c,u8 l,u8 b){ px=c; pl=l; pt=b; pieza(); }
/* ---------- letras: en los puntos (y = linea) y en las tres filas de abajo ---------- */
static u8 __fastcall__ largo(const char*s){ static u8 n; n=0; while(s[n]) ++n; return n; }
static void __fastcall__ centro(u8 y,const char*s,u8 t){ static const char*q; q=s; ly=y; lx=(40-largo(s))>>1; lw=1; lh=8; lv=t; --lx; llena(); ++lx; while(*q){ letra(*q); ++q; } }
static void __fastcall__ pie(u8 f,u8 c,const char*s){ static u8*o; static const char*q; q=s; o=TEXTO+f*40+c; while(*q){ *o=*q; ++o; ++q; } }
static void __fastcall__ borra(u8 f){ static u8*o; static u8 i; o=TEXTO+f*40; for(i=0;i<39;++i) o[i]=' '; }
static void __fastcall__ num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; static u8 i,c; static u16 v; static char*q; v=n; q=o; for(i=5-d;i<5;++i){ c='0'; while(v>=pw[i]){ v-=pw[i]; ++c; } *q=c; ++q; } *q=0; }
static void __fastcall__ grande(u8 y,const char*s,const u8*t){               /* letras de 12 x 30, una tinta por fila */
  static u8 r,q,c,yy; static u16 b; static const char*z; static const u8*w; z=s; w=t; yy=y; c=20-largo(s);
  for(r=0;r<5;++r) caja(c-1,yy+r*6,1,6,w[r]);
  while(*z){ if(*z!=' '){ b=FUENTE[*z-32]<<1; for(r=0;r<5;++r){ q=b>>13; b<<=3; caja(c,yy+r*6,1,6,0x40|(q&4?0x38:0)|(q&2?7:0)); caja(c+1,yy+r*6,1,6,q&1?0x78:0x40); } } ++z; c+=2; }
}
static void __fastcall__ marco(u8 y,u8 h,u8 a){ caja(3,y,1,h,a); caja(4,y,32,h,0x40); caja(35,y+2,1,h-4,0x70); caja(34,y+2,1,h-4,a); caja(4,y+2,1,h-4,0x43); caja(5,y+2,30,2,0x7F); caja(5,y+h-4,30,2,0x7F); }
static void barra(void){ static u8 i; if(!boss||state) return; for(i=0;i<10;++i) TEXTO[95+i]=i<bhp?'_':'^'; }      /* vida del Shogun */
static void marcador(void){
  static char t[8]; static u8 v;
  if(hud&2){ borra(0); borra(1); TEXTO[0]=16+ROJ; TEXTO[1]=AMA; pie(0,5,"PUNTOS  MONEDAS  VIDAS  NIVEL"); TEXTO[40]=AMA; }
  hud=0;
  num(t,score,5); pie(1,5,t); num(t,coins,2); pie(1,15,t);
  if(cheat) pie(1,23,"++"); else { v=lives<0?0:lives; num(t,v,2); pie(1,23,t); }
  if(lvl>=NLEV) pie(1,29,"JEFE"); else { num(t,lvl+1,2); pie(1,30,t); }
  barra();
}
static void mensaje(void){
  msg=0; borra(2); if(state) return;
  if(boss){ TEXTO[80]=BLA; pie(2,8,"SHOGUN"); TEXTO[94]=bphase==1?CIA:bphase==2?VER:ROJ; barra(); }
  else if(haskey){ TEXTO[80]=VER; pie(2,3,"LLAVE CONSEGUIDA. VE A LA PUERTA"); } else { TEXTO[80]=CIA; pie(2,5,"COGE LA LLAVE Y VE A LA PUERTA"); }
}
/* ---------- reglas (iguales que en el QL) ---------- */
static u16 rnd(void){ rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return rs; }
static u8 btop(void){ return bjt?132-JT[bjt]:132; }
static void __fastcall__ suenaTema(u8 n){ static u8 m; m=musica?n:0; if(tema!=m) pontema(m); }
static u8 temaDe(void){ return enMenu?1:state==2?8:state==4?7:boss?6:2+(lvl&3); }
static void bossReset(void){ bx0=22; bdir=-1; bst=0; bjt=bjf=0; batk=75; bq=0; bmvc=0; bflash=0; b_on[0]=b_on[1]=b_on[2]=b_on[3]=0; }
static void quietos(void){ static u8 i; p_mx=p_my=0; p_ja=0; for(i=0;i<8;++i) e_mx[i]=e_my[i]=0; }
static void die(void){
  static u8 i;
  if(state) return;
  if(cheat&&!(p_y>=GH-1||CELL(p_x,p_y)=='^')) return;
  SUENA(S_MUERTE);
  if(!cheat){ --lives; hud|=1; if(lives<=0){ state=2; msg=nuevo=1; wc=0; return; } }
  p_x=p_sx; p_y=p_sy; p_air=0; p_prone=0;
  for(i=0;i<8;++i) a_on[i]=0;
  for(i=0;i<nen;++i){ e_x[i]=e_sx[i]; e_y[i]=e_sy[i]; }
  quietos(); if(boss) bossReset();
}
static void hit(void){
  static u8 i;
  if(state||p_air) return;
  for(i=0;i<nen;++i) if(e_x[i]==p_x&&e_y[i]==p_y&&!e_dead[i]){ die(); return; }
}
static void __fastcall__ coge(void){ ax=p_x; ay=p_y; pt=B_NADA; cambia(); }
static void vacia(void){ static u8 x; for(x=0;x<8;++x) a_on[x]=0; for(x=0;x<4;++x) b_on[x]=h_t[x]=0; fc&=3; quietos(); }
static u8 __fastcall__ bal(u8 c){                                            /* dibujo de una casilla segun su letra; las columnas, segun lo que tengan arriba y abajo */
  static u8 i,m; m=c;
  if(m=='D') return haskey?B_PUERTAA:B_PUERTAC;
  for(i=0;i<B_CANA+1;++i) if(CARS[i]==m) return i;
  return B_NADA;
}
static void __fastcall__ load(u8 full){
  static u8 x,y,c,t; static u8*q; static const u8*o; static u8 todo; todo=full;
  boss=lvl>=NLEV; bshow=0; nen=0; haskey=boss; vaciad(); vacia();
  if(boss){
    q=g; for(y=0;y<GH;++y,q+=32) for(x=0;x<32;++x) q[x]=(x<3||x>=GW)?B_CANA:(y==GH-1?B_LADRILLO:B_NADA);
    p_x=p_sx=5; p_y=p_sy=13; bphase=1; bhp=10; bkind=0; bossReset(); state=3; wc=0;
  } else {
    cs=NIVELES; for(x=0;x<lvl;++x) cs+=LARGOS[x]; cd=buf; deslz();                 /* se abre donde luego se componen los dibujos */
    o=buf; q=g; for(y=0;y<GH;++y,q+=32) for(x=0;x<GW;++x,++o){ c=*o; t=B_NADA;
      if(c==' ') ;
      else if(c=='P'){ p_x=p_sx=x; p_y=p_sy=y; }
      else if(c=='E'||c=='F'){ e_x[nen]=e_sx[nen]=x; e_y[nen]=e_sy[nen]=y; e_dir[nen]=e_face[nen]=(c=='E')?1:-1; e_cd[nen]=0; e_dead[nen]=0; e_paso[nen]=0; ++nen; }
      else if(c=='='){ t=y<GH-1&&o[28]=='='; t=y&&*(o-28)=='='?(t?B_COLM:B_COLB):(t?B_COLA:B_COL1); }
      else { if(c=='D'){ doorx=x; doory=y; } t=bal(c); }
      q[x]=t; }
    state=0;
  }
  p_face=1; p_air=p_jl=p_prone=p_swing=0; fireq=0;
  if(todo){ score=0; lives=3; coins=0; coinstot=0; }
  nuevo=2; hud=3; msg=1;
}
static u8 r_y,r_w,r_h; static s16 r_x;
static u8 toca(void){                                                        /* el rectangulo r_ toca al ronin */
  static s16 qx; static u8 qy,y0,y1;
  qx=(u16)p_x<<3; if(r_x>qx+7||r_x+r_w-1<qx) return 0;
  qy=p_y*12; if(p_air) qy-=JY[p_air]; if(p_prone){ y0=qy+8; y1=qy+10; } else { y0=qy; y1=qy+11; }
  return r_y<=y1&&(u8)(r_y+r_h-1)>=y0;
}
static void bossDamage(void){
  static u8 np;
  --bhp; SUENA(S_GOLPE); score+=300; hud|=1; msg=1; bflash=30;
  if(bhp<=0){ score+=5000; SUENA(S_CAE); state=4; nuevo=1; wc=0; return; }
  np=(bhp>=6)?1:((bhp>=3)?2:3);
  if(np!=bphase){ bphase=np; bst=0; batk=60; bq=0; b_on[0]=b_on[1]=b_on[2]=b_on[3]=0; SUENA(S_FASE); }
  else if(bphase==3){ bst=0; batk=60; }
}
static void __fastcall__ bossFire(u8 kind){
  static u8 i,z; z=kind;
  for(i=0;i<4;++i) if(!b_on[i]){ b_kind[i]=z; if(p_x<bx0){ b_d[i]=-1; b_xf[i]=(s16)(((u16)bx0<<3)-6)<<2; } else { b_d[i]=1; b_xf[i]=(s16)(((u16)bx0<<3)+24)<<2; } b_on[i]=1; SUENA(S_OLA); return; }
}
static u8 __fastcall__ choca(u8 nx){ return nx<=(u8)(p_x+1)&&(u8)(nx+2)>=p_x; }
static void bossTick(void){
  static u8 nx,tgt,r;
  if(bflash) --bflash;
  if(bjt){ if(++bjf>=4){ bjf=0; if(++bjt>=9) bjt=0; } }
  if(bst==0){
    if(++bmvc>=(bphase==1?6:4)){ bmvc=0; nx=bx0+bdir;
      if(nx<3||nx>25||choca(nx)){ bdir=-bdir; nx=bx0+bdir; }
      if(nx>=3&&nx<=25&&!choca(nx)){ bx0=nx; bwalk^=1; } }
    if(bphase<3){
      if(batk) --batk;
      if(!batk&&!bjt){
        if(bphase==1){ bossFire(bkind); bkind^=1; batk=80; }
        else { r=rnd()&3; if(r<2) bossFire(r); else { bossFire(r-2); bq=((r-2)^1)+1; bqt=16; } batk=50; } }
      if(bq){ if(bqt) --bqt; else { bossFire(bq-1); bq=0; } }
      if(!bjt&&(u8)rnd()<(bphase==1?2:4)){ bjt=1; bjf=0; }
    } else { if(batk) --batk; else { bst=1; bt1=40; btx=p_x; SUENA(S_AVISO); } }
  } else if(bst==1){ if(--bt1==0){ bst=2; bmvc=0; } }
  else if(bst==2){ if(++bmvc>=2){ bmvc=0; bwalk^=1; tgt=btx<4?3:btx-1; if(tgt>25) tgt=25;
      if(bx0<tgt) ++bx0; else if(bx0>tgt) --bx0; else { bst=3; bt1=70; } } }
  else { if(--bt1==0){ bst=0; batk=80; } }
}
static void __fastcall__ saleHumo(u8 n){ static u8 i,z; z=n; for(i=0;i<4;++i) if(!h_t[i]){ h_x[i]=e_x[z]; h_y[i]=e_y[z]; h_t[i]=6; return; } }
static void playerTick(void){
  static u8 l,r,u,d,i,c,nx,ox,oy; static s8 dx;
  l=k&2; r=k&16; u=k&4; d=k&128; ox=p_x; oy=p_y;
  p_ja=p_air; if(p_swing) --p_swing; if(p_air) --p_air;
  if(!p_air&&!SUPP(p_x,p_y)){ ++p_y; p_prone=0; fireq=0; }
  else {
    if(!u) p_jl=0; else { if(!p_jl&&!p_air&&CELL(p_x,p_y)!='H'&&SOLID(p_x,p_y+1)){ dx=l?-1:(r?1:p_face); nx=p_x+dx;
      if(CELL(p_x,p_y-1)=='-') --p_y;
      else if(CELL(nx,p_y)=='r'&&!SOLID(p_x,p_y-1)&&!SOLID(nx,p_y-1)){ p_x=nx; --p_y; p_face=dx; p_air=2; l=r=u=d=0; SUENA(S_ROCA); }
      else { p_air=4; SUENA(S_SALTO); }
    } p_jl=1; }
    p_prone=d&&!p_air&&CELL(p_x,p_y)!='H'&&SOLID(p_x,p_y+1);
    if(fireq){
      dx=l?-1:(r?1:p_face);
      if(p_air||p_prone||SOLID(p_x+dx,p_y)) fireq=0;
      else { for(i=0;i<NPB;++i) if(!a_on[i]) break;
        if(i<NPB){ nx=p_x<<3; if(dx>0) nx+=7; a_xf[i]=(u16)nx<<2; a_y[i]=p_y*12+5; a_d[i]=dx; a_on[i]=1; p_face=dx; p_swing=3; fireq=0; SUENA(S_TIRO); }
        else --fireq; }
    }
    if(l||r){ dx=r?1:-1; p_face=dx; if(!p_prone&&!SOLID(p_x+dx,p_y)) p_x+=dx; }
    else if(u){ if(CELL(p_x,p_y)=='H'&&CELL(p_x,p_y-1)=='H') --p_y; }
    else if(d){ if(!SOLID(p_x,p_y+1)) ++p_y; }
  }
  p_mx=p_x-ox; p_my=p_y-oy;
  if(p_y>=GH-1||CELL(p_x,p_y)=='^') die();
  c=CELL(p_x,p_y);
  if(c=='$'){ coge(); ++coins; if(coinstot<999) ++coinstot; score+=100; hud|=1; SUENA(S_MONEDA);
    if(coins>=50){ coins=0; if(lives<99) ++lives; SUENA(S_VIDA); } }
  else if(c=='k'){ coge(); haskey=1; SUENA(S_LLAVE); ax=doorx; ay=doory; pt=B_PUERTAA; cambia(); hud|=1; msg=1; }
  if(state==0&&haskey&&c=='D'){ state=1; wc=0; SUENA(S_NIVEL); score+=500; hud|=1; msg=nuevo=1; }
  hit();
}
static void enemyTick(void){
  static u8 i,j,clear,c,x,y,nx; static s8 dr;
  for(i=0;i<nen;++i){ if(e_dead[i]) continue; e_mx[i]=e_my[i]=0; ++e_paso[i]; x=e_x[i]; y=e_y[i];
    if(e_cd[i]) --e_cd[i];
    else if(y==p_y&&x!=p_x){ dr=p_x>x?1:-1; clear=1;
      for(c=x+dr;clear&&c!=p_x;c+=dr) if(SOLID(c,y)) clear=0;
      if(clear) for(j=4;j<8;++j) if(!a_on[j]){ e_face[i]=dr; nx=x<<3; if(dr>0) nx+=7; a_xf[j]=(u16)nx<<2; a_y[j]=y*12+5; a_d[j]=dr; a_on[j]=1; e_cd[i]=12+((u8)rnd()&7); SUENA(S_BALA); break; } }
    if(!SUPP(x,y)){ ++e_y[i]; e_my[i]=1; continue; }
    nx=x+e_dir[i];
    if(SOLID(nx,y)||!SUPP(nx,y)){ e_dir[i]=-e_dir[i]; nx=x+e_dir[i]; if(SOLID(nx,y)||!SUPP(nx,y)) continue; }
    e_x[i]=nx; e_face[i]=e_dir[i]; e_mx[i]=e_dir[i];
  }
  hit();
}
static void bulletTick(void){
  static u8 i,j,hitp,cx,cy; static s16 bx; hitp=0;
  for(i=0;i<8;++i) if(a_on[i]){
    if(i<4){ if(a_d[i]>0) a_xf[i]+=10; else a_xf[i]-=10; } else if(a_d[i]>0) a_xf[i]+=5; else a_xf[i]-=5;
    bx=a_xf[i]; if(bx<0||bx>=896){ a_on[i]=0; continue; }
    bx>>=2; cx=(u8)bx>>3; cy=rowof[a_y[i]];
    if(SOLID(cx,cy)){ a_on[i]=0; continue; }
    if(i<4){
      if(boss){ if(bshow&&!bflash&&(u8)bx+2>=(bx0<<3)&&(u8)bx<=(bx0<<3)+23&&a_y[i]+1>=btop()&&a_y[i]-1<=btop()+35){
        a_on[i]=0; if(bphase==3&&bst!=3) continue;
        bossDamage(); } continue; }
      for(j=0;j<nen;++j) if(e_x[j]==cx&&e_y[j]==cy&&!e_dead[j]){ e_dead[j]=1; saleHumo(j); SUENA(S_NINJA); score+=200; hud|=1; a_on[i]=0; break; }
    } else if(cx==p_x&&cy==p_y&&!p_air&&!p_prone){ hitp=1; a_on[i]=0; }
  }
  if(boss) for(i=0;i<4;++i) if(b_on[i]){
    j=bphase==1?6:9; if(b_d[i]>0) b_xf[i]+=j; else b_xf[i]-=j; bx=b_xf[i]>>2;
    if(bx<0||bx>=218){ b_on[i]=0; continue; }
    if(SOLID((u8)(bx+3)>>3,b_kind[i]?12:13)){ b_on[i]=0; continue; }
    r_x=bx; if(b_kind[i]){ r_y=148; r_w=r_h=4; } else { r_y=164; r_w=6; r_h=3; }
    if(toca()){ hitp=1; b_on[i]=0; }
  }
  if(hitp) die();
}
static void tick(void){                                                   /* 1/50 de segundo, en el mismo orden que el QL */
  if((k&64)&&!(pk&64)) fireq=6;
  if(state==0){
    bulletTick();
    if(boss){ bossTick(); if(state==0&&bshow){ r_x=(u16)bx0<<3; r_y=btop(); r_w=24; r_h=36; if(toca()) die(); } }
    if(++fc>=4){ fc=0; playerTick(); }
    if(++ec>=11){ ec=0; enemyTick(); }
  } else if(state==3){ if(++wc>=150){ wc=0; state=0; bshow=1; nuevo=2; msg=1; hud=3; } }
  else if(state==1){ if(++wc>=75||((k&1)&&!(pk&1))){ wc=0; ++lvl; load(0); } }
  else { if(wc<100) ++wc; if(((k&1)&&!(pk&1))||(wc>60&&(k&64)&&!(pk&64))){ if(state==4) fin=1; else { lvl=0; load(1); } } }
  pk=k;
}
/* ---------- teclado y joystick ---------- */
static u8 ant[8];
static void __fastcall__ truco(char c){ static const char q[7]="QWERTY"; static u8 n; if(cheat) return; if(c==q[n]){ if(++n==6){ cheat=1; n=0; hud|=1; } } else n=c=='Q'; }
static void teclas(void){                                                 /* cursores y espacio, OPQA, y el joystick elegido */
  static u8 d,i; k=0; leetec();
  d=tec[4]; if(d&8) k|=4; if(d&64) k|=128; if(d&32) k|=2; if(d&128) k|=16; if(d&1) k|=64;
  d=tec[5]; if(d&4) k|=2; if(d&8) k|=16;
  d=tec[1]; if(d&64) k|=4; if(tec[6]&32) k|=128; if(tec[7]&32) k|=1; if(d&32) k|=8;
  d=joy; if(joyt==1){ if(d&1) k|=2; if(d&2) k|=16; if(d&8) k|=128; if(d&16) k|=4; if(d&32) k|=64; }
  else if(joyt){ if(d&1) k|=16; if(d&2) k|=2; if(d&4) k|=64; if(d&8) k|=128; if(d&16) k|=4; }
  for(i=1;i<7;++i){ d=tec[i]&~ant[i]; ant[i]=tec[i]; if(d) switch(i){ case 1: if(d&64) truco('Q'); if(d&4) truco('R'); if(d&2) truco('T'); break; case 2: if(d&1) cambioM=1; break; case 6: if(d&128) truco('W'); if(d&8) truco('E'); if(d&1) truco('Y'); break; } }
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; suenaTema(temaDe()); } }
/* ---------- dibujo ---------- */
static void pintaJugador(void){
  static u8 n,c,x,mitad,f,h,y;
  c=CELL(p_x,p_y); mitad=fc<2; f=3-fc;
  if(p_prone) n=D_P_TUMBA;
  else if(p_my<0&&c!='H'&&p_ja==0) n=D_P_SALTA;
  else if(c=='-') n=((p_x^p_y)&1)?D_P_CUERDA1:D_P_CUERDA2;
  else if(c=='H'&&!((p_mx||!p_my)&&SOLID(p_x,p_y+1))) n=((p_y<<1)+mitad+p_x)&1?D_P_TREPA1:D_P_TREPA2;
  else if(p_air||(!p_mx&&p_my>0)) n=D_P_SALTA;
  else if(p_swing) n=D_P_TIRA;
  else if(p_mx) n=mitad?((p_x&1)?D_P_ANDA1:D_P_ANDA2):D_P_PIE;
  else n=D_P_PIE;
  if(p_face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) n+=3;
  x=p_x*6+3; if(mitad){ if(p_mx>0) x-=3; else if(p_mx<0) x+=3; }
  y=p_y*12;
  if(p_my||p_air||p_ja){ h=p_air?JY[p_air]:0; if(fc<3) h=(h*(fc+1)+(p_ja?JY[p_ja]:0)*(3-fc))>>2; f*=3; if(p_my>0) y-=f; else if(p_my<0) y+=f; y=y>h?y-h:0; }
  vn[0]=n; vx[0]=x; vy[0]=y;
}
static void __fastcall__ tintaJefe(u8 c){ if(tinte!=c){ tinte=c; caja(8,Y0+144,1,24,c); caja(8,Y0+156,1,3,AMA); } }       /* la armadura cambia de color con cada fase: basta cambiar la tinta de sus lineas */
static void pintaShogun(void){
  static u8 n; n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0;
  vn[S_JEFE]=D_S0+n*3; vx[S_JEFE]=bx0*6+6; vy[S_JEFE]=btop();
  tintaJefe((bflash&4)||(bst==1&&(bt1&4))?BLA:bphase==1?CIA:bphase==2?VER:ROJ);
}
static const u8 FALTA[11]={4,4,4,4,2,2,2,2,0,0,0};                           /* puntos que le quedan al ninja para llegar a su casilla */
static void pinta(void){
  static u8 i,n,d,q,x; static s8 m;
  if(state==0){
    pintaJugador(); d=FALTA[ec];
    if(boss){ if(bshow) pintaShogun(); }
    else for(i=0;i<nen;++i) if(e_dead[i]) vn[S_GUARDIA+i]=255; else {
      q=e_x[i]*6+3; m=e_mx[i]; n=0;
      if(m){ if(m>0) q-=d; else q+=d; if(d>3) n=6; else if(!d&&(e_paso[i]&1)) n=12; }
      if(e_face[i]<0) n+=3; vn[S_GUARDIA+i]=D_E_N0+n; vx[S_GUARDIA+i]=q; q=e_y[i]*12; if(e_my[i]) q-=d<<1; vy[S_GUARDIA+i]=q;
    }
    ++cuadros;
    for(i=0;i<8;++i) if(a_on[i]){ x=X6((u16)a_xf[i]>>2); vn[S_ESTRELLA+i]=(x&8)?D_O_EST0:D_O_EST1; vx[S_ESTRELLA+i]=(x&254)+4; vy[S_ESTRELLA+i]=a_y[i]-2; } else vn[S_ESTRELLA+i]=255;
    for(i=0;i<4;++i){
      n=255; if(h_t[i]){ --h_t[i]; if(h_t[i]){ n=h_t[i]>2?D_O_HUMO0:D_O_HUMO1; vx[S_HUMO+i]=h_x[i]*6+3; vy[S_HUMO+i]=h_y[i]*12; } } vn[S_HUMO+i]=n;
      n=255; if(b_on[i]){ vx[S_ONDA+i]=(X6(b_xf[i]>>2)&254)+6; if(b_kind[i]){ n=D_O_BOLA; vy[S_ONDA+i]=148; } else { n=D_O_OLA; vy[S_ONDA+i]=165; } } vn[S_ONDA+i]=n;
    }
    dibuja();
  }
  if(hud) marcador(); if(msg) mensaje();
}
static void negro(void){ static u8 i; vaciad(); caja(0,0,40,200,0x40); for(i=0;i<3;++i) borra(i); }
static void __fastcall__ farol(u8 c,u8 l){ static u8 x,y; x=c; y=l; casilla(x+1,y,B_FAROL00); casilla(x+2,y,B_FAROL01); casilla(x+1,y+12,B_FAROL10); casilla(x+2,y+12,B_FAROL11); caja(x,y+8,1,1,AMA); caja(x,y+3,1,1,AMA); caja(x,y+13,1,1,AMA); caja(x,y+18,1,6,AMA); }
static void __fastcall__ paisaje(u8 l){ cs=PAISAJE; cd=PANT+(u16)l*40; deslz(); }
static void entrada(void){                                                /* pinta el nivel */
  static u8 x,y,l,n,t; static u8*q;
  negro();
  if(boss){                                                               /* la arena: la luna y los montes del menu; un bosquecillo hace de pared */
    tinte=0; caja(5,Y0+96,1,72,VER); caja(8,Y0+96,1,36,CIA); caja(8,Y0+132,1,12,AMA); tintaJefe(CIA); caja(5,Y0+168,1,12,CIA);
    for(y=8;y<14;++y){ l=y*12+Y0; casilla(6,l,B_CANA); casilla(7,l,B_CANA); casilla(34,l,B_CANA); } caja(33,Y0+96,1,72,VER); for(x=6;x<34;++x) casilla(x,Y0+168,B_LADRILLO);
  } else {
    for(x=1;x<40;++x){ casilla(x,0,B_TEJA); casilla(x,188,B_PIEDRA); }
    caja(0,Y0,40,180,0x40); caja(0,0,1,200,ROJ); caja(36,Y0,1,180,ROJ); caja(3,Y0,1,180,VER); caja(34,Y0,1,180,VER); q=g; n=lvl%10;
    for(y=0,l=Y0;y<GH;++y,l+=12,q+=32){ casilla(4,l,B_CANA); casilla(35,l,B_CANA); t=0; for(x=0;x<GW;++x) if(q[x]){ casilla(x+COL0,l,q[x]); if(q[x]==B_LADRILLO) ++t; }
      if(t>5) caja(5,l,1,12,SUELO[n]); else { caja(5,l,1,3,AMA); caja(5,l+3,1,9,AIRE[n]); } }
    farol(0,22); farol(36,40); farol(0,118); farol(36,136);
  }
  hud=3; msg=1;
  if(state==3){ marco(22,82,ROJ); grande(30,"FINAL",ORO); centro(68,"EL SHOGUN",CIA); centro(82,"PREPARATE",BLA); SUENA(S_GONG); }
  marcador(); mensaje(); suenaTema(temaDe()); ultimo=tics;
}
static void quitacartel(void){ caja(0,8,40,Y0+96-8,0x40); paisaje(8); caja(5,Y0+96,1,72,VER); }
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  static char t[14]="PUNTOS "; num(t+7,score,5);
  if(state==4){ negro(); paisaje(44); grande(8,"VICTORIA",ORO); centro(146,"EL SHOGUN HA CAIDO",BLA); centro(162,t,AMA); centro(178,"PULSA DISPARO",VER); hud=msg=0; suenaTema(7); }
  else {
    if(state==1){ marco(56,82,VER); grande(66,"NIVEL SUPERADO",VERD); centro(110,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",BLA); }
    else { marco(50,96,ROJ); grande(60,"FIN DE PARTIDA",FUEGO); centro(102,t,AMA); centro(118,"DISPARO: OTRA PARTIDA",VER); suenaTema(8); }
    marcador(); mensaje();
  }
  ultimo=tics;
}
/* ---------- menu y bucle ---------- */
static const char*const CON[]={"1CONTROLES","","3Q O ARRIBA: SALTAR Y SUBIR","3A O ABAJO: AGACHARSE Y BAJAR","3O - P O CURSORES: MOVERSE","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4ESC: VOLVER AL MENU","","2EL JOYSTICK, EN EL MENU:","2PASE (O ALTAI) E IJK","","1PULSA ESPACIO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2LA LLAVE ABRE LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","450 MONEDAS DAN UNA VIDA","","1PULSA ESPACIO",0};
static void __fastcall__ hoja(const char*const*s){ static u8 y; static const char*const*q; static const u8 C[4]={AMA,CIA,BLA,VER}; q=s; y=24; negro(); marco(8,176,ROJ); while(*q){ if(**q) centro(y,*q+1,C[**q-'1']); ++q; y+=10; } }
static u8 pv;
static u8 pulsa(void){ static u8 t,i; teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~pv; pv=t; return i; }
#define FM 11                                    /* por esta fila pasean los del menu */
static void paseo(void){                                                  /* dos guardias persiguen al ronin por delante de los montes */
  static u16 x,q; static u8 t,i,o; ++t; if(++x>=280) x=0; i=(t>>2)&3; vn[0]=255; if(x<220){ vn[0]=(i&1)?D_P_PIE:i?D_P_ANDA2:D_P_ANDA1; vx[0]=X6(x)/3*3; vy[0]=FM*12; }
  for(i=0;i<2;++i){ q=x-36-i*24; vn[S_GUARDIA+i]=255; if(q<218){ o=(((t>>2)+i)&1)?0:(((t>>3)+i)&1)?6:12; vn[S_GUARDIA+i]=D_E_N0+o; vx[S_GUARDIA+i]=X6(q)/2*2+1; vy[S_GUARDIA+i]=FM*12; } } dibuja();
}
static void menupic(void){ static u16 i; negro(); for(i=0;i<480;++i) g[i]=B_NADA; cs=TITULO; cd=PANT; deslz(); paisaje(48); caja(5,Y0+FM*12,1,3,AMA); caja(5,Y0+FM*12+3,1,9,CIA); TEXTO[40]=VER; pie(1,4,"Q, A Y ESPACIO, O EL JOYSTICK"); }
static void menu(void){
  static const char*o; static u8 op,i,que,hojas; op=0; que=1; hojas=0;
  enMenu=1; state=0; baja=0; menupic(); suenaTema(1);
  for(;;){
    i=pulsa();
    if(hojas){ if(i){ hojas=0; menupic(); que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(i&1)?(op?op-1:4):(op==4?0:op+1); que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); que=1; if(!op) break; if(op==4){ cambioM=1; miraM(); } else if(op==3){ if(++joyt>2) joyt=0; } else { hojas=1; hoja(op==1?CON:AYU); } }
    if(vio!=musica) que=1; vio=musica;
    if(que){ que=0; if(!hojas) for(i=0;i<5;++i){ o=i==0?"JUGAR":i==1?"CONTROLES":i==2?"COMO SE JUEGA":i==3?(joyt==0?"JOYSTICK: NO":joyt==1?"JOYSTICK: PASE":"JOYSTICK: IJK"):musica?"MUSICA: SI":"MUSICA: NO"; caja(10,158+i*8,20,8,0x40); caja(9,158+i*8,1,8,i==op?16+ROJ:16); centro(158+i*8,o,i==op?AMA:BLA); caja(30,158+i*8,1,8,16); } }
    if(!hojas) paseo(); espera((u8)ultimo); ultimo=tics; espera((u8)ultimo); ultimo=tics;
  }
  enMenu=0; escc=0; pk=k=65;
}
static u8 vuelta(void){                                                   /* un cuadro: pasos de juego y dibujo; 1 = al menu */
  static u16 a; static u8 n;
  teclas(); miraM(); do a=tics; while((u16)(a-ultimo)<2); n=(u16)(a-ultimo)>5?5:a-ultimo; ultimo=a;
  if(k&8){ escc+=n; if(escc>=15) return 1; } else escc=0; k&=~8;
  while(n){ --n; tick(); if(fin) return 1; if(nuevo) break; }
  if(nuevo==2){ nuevo=0; if(boss&&bshow){ quitacartel(); marcador(); mensaje(); ultimo=tics; } else entrada(); } else if(nuevo){ nuevo=0; aviso(); } else pinta();
  return 0;
}
static void tablas(void){ rs=0xACE1; musica=1; joyt=0; }
#ifndef NIVEL0
#define NIVEL0 0
#endif
void main(void){
  tablas(); pv=255;
  for(;;){ menu(); cheat=0; fin=0; baja=2; lvl=NIVEL0; load(1); nuevo=0; entrada(); while(!vuelta()); }
}
