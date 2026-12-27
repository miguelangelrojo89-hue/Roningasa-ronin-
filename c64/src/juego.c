/* El Roningasa Ronin, Commodore 64. La logica es la del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas (casillas de 8 x 12, 50 pasos
   por segundo): la misma del CPC, el Spectrum y el MSX, pero con los datos en tablas sueltas, que es como el 6502 va deprisa. Los personajes son sprites
   superpuestos (multiplexados por la interrupcion); el fondo solo se toca cuando cambia. Cada tres filas de casillas ocupan 32 lineas (12 + 12 + 8). */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s y sid.s ---------- */
extern volatile u16 tics; extern volatile u8 joy; extern u8 tec[8]; extern u8 tema; extern u8 g[],paleta[32],paletah[32],vx[40],vy[40],vp[40],vc[40],vn,zl[4],zv[4],nz,modo0;
#ifdef __CC65__
extern u8 ax,ay,px,pl,ph,pt,lx,ly,la,lw,lh,lv; extern const u8 *cs; extern u8 *cd;
#pragma zpsym("ax") 
#pragma zpsym("ay")
#pragma zpsym("px")
#pragma zpsym("pl")
#pragma zpsym("ph")
#pragma zpsym("pt")
#pragma zpsym("lx")
#pragma zpsym("ly")
#pragma zpsym("la")
#pragma zpsym("lw")
#pragma zpsym("lh")
#pragma zpsym("lv")
#pragma zpsym("cs")
#pragma zpsym("cd")
#pragma static-locals(on)
#define PUNT ((u8*)0xE000)
#define PANT ((u8*)0xC000)
#define COLO ((u8*)0xD800)
#else
extern u8 ax,ay,px,pl,ph,pt,lx,ly,la,lw,lh,lv; extern const u8 *cs; extern u8 *cd,PUNT[],PANT[],COLO[];
#define __fastcall__
#endif
extern const u8 NIVELES[],MENUP[],MENUM[],MENUK[],ARENP[],ARENM[],ARENK[],TEMAL[],FASE[]; extern const u16 FUENTE[];
u8 cell(void); u8 solid(void); u8 supp(void); void pieza(void); void __fastcall__ letra(u8 c); void llena(void); void deslz(void); void leetec(void); void __fastcall__ espera(u8 t); void monta(void); void apaga(void); void enciende(void); void ponfilas(void);
void __fastcall__ sid_tema(u8 n); void __fastcall__ sid_efecto(u8 n);
#define CELL(x,y) (ax=(x),ay=(y),cell())
#define SOLID(x,y) (ax=(x),ay=(y),solid())
#define SUPP(x,y) (ax=(x),ay=(y),supp())
#define SUENA(n) sid_efecto(n)
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define COL0 6                                   /* columna de pantalla de la primera casilla */
enum { FINO=0x08, ANCHO=0x18 };                  /* modos: letras finas o puntos anchos de colores */
enum { AZU=0xE0,ROJ=0xA0,MAG=0x40,VER=0xD0,CIA=0x30,AMA=0x70,BLA=0x10,GRI=0xF0,FROJ=0x02,FVER=0x05,BROJ=0x12 };
/* ---------- estado ---------- */
static u8 p_x,p_y,p_sx,p_sy,p_air,p_jl,p_prone,p_swing,p_ja; static s8 p_face,p_mx,p_my;      /* mx, my, ja: solo para dibujar suave */
static u8 e_x[8],e_y[8],e_sx[8],e_sy[8],e_cd[8],e_dead[8],e_hat[8],e_paso[8]; static s8 e_face[8],e_dir[8],e_mx[8],e_my[8]; static u8 nen;
static u8 a_on[8],a_y[8]; static s16 a_xf[8]; static s8 a_d[8];             /* estrellas: 0-3 del ronin, 4-7 de los guardias */
static u8 b_on[4],b_kind[4]; static s16 b_xf[4]; static s8 b_d[4];           /* ondas del Shogun */
static u8 h_x[4],h_y[4],h_t[4];                                              /* nubecillas: solo adorno */
static u8 rowof[GH*12+4],lin[GH*12+20];
static u8 state,coins,haskey,hud,msg,fireq,lvl,cheat; static s8 lives; static u16 score,rs,coinstot;
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow,bx0,btx; static s8 bhp,bdir;
static u8 doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadros;
static const u8 JY[5]={0,3,7,8,5}, JT[9]={0,6,11,15,16,15,11,6,0};
/* ---------- pantalla ---------- */
static u8 por8[32],suelo[16];                                                 /* tablas: x por 8, y altura de los pies en cada fila */
static u16 ultimo; static u8 nc,camx[4],camy[4],vio,nv; static char visto[40];
static const u8 ORO[5]={BLA,AMA,AMA,ROJ,0x80}, FUEGO[5]={AMA,AMA,ROJ,ROJ,0x20}, VERD[5]={BLA,VER,VER,0x50,0x50};
static void colores(const u8*t){ static u8 i,c; for(i=0;i<23;++i){ c=i<16?i:t[i-16]; paleta[i]=c; paletah[i]=c<<4; } }
static u8 __fastcall__ bal(u8 x,u8 y){                                       /* dibujo de una casilla segun lo que hay y la fila del piso */
  static u8 t,c,up,dn; static u8 vx_,vy_; vx_=x; vy_=y; t=y%3; c=CELL(x,y);
  switch(c){ case '$': return t?B_MONEDA1:B_MONEDA0; case '#': return B_LADRILLO; case 'H': return t==2?B_ESCALERAS:t?B_ESCALERAM:B_ESCALERA; case '-': return B_CUERDA; case 'D': return haskey?B_PUERTAA:B_PUERTAC;
    case 'k': return B_LLAVE; case 'a': return B_CARTEL0; case 'b': return B_CARTEL1; case 'c': return B_CARTEL2; case 'p': return B_POSTE; case '^': return B_PINCHOS; case 'r': return t==2?B_ROCAS:t?B_ROCAM:B_ROCA;
    case '=': up=vy_>0&&CELL(vx_,vy_-1)=='='; dn=vy_<GH-1&&CELL(vx_,vy_+1)=='='; up=up?(dn?2:3):(dn?1:0); return t==2?B_COL1S+up:t?B_COL1M+up:B_COL1+up; }
  return t==1?B_NADAM:B_NADA;
}
static void __fastcall__ casilla(u8 x,u8 y){ pt=bal(x,y); px=x+COL0; pl=lin[y*12]; ph=(y%3==2)?8:12; pieza(); }
static void __fastcall__ adorno(u8 c,u8 f,u8 b){ px=c; pl=f<<3; ph=8; pt=b; pieza(); }
static void __fastcall__ cambia(u8 x,u8 y){ if(nc<4){ camx[nc]=x; camy[nc]=y; ++nc; } }     /* se vera despues de los sprites */
static void __fastcall__ zona(u8 fila,u8 modo){ zl[nz]=49+(fila<<3); zv[nz]=modo; ++nz; }     /* desde esa fila de texto cambia el modo */
/* ---------- letras ---------- */
static void __fastcall__ txt(u8 c,u8 y,const char*s,u8 t){ static const char*q; q=s; ly=y; la=t; lx=c; while(*q){ letra(*q); ++q; } }
static u8 __fastcall__ largo(const char*s){ static u8 n; n=0; while(s[n]) ++n; return n; }
static void __fastcall__ centro(u8 y,const char*s,u8 t){ txt((41-largo(s))>>1,y,s,t); }
static void __fastcall__ cifras(u8 c,const char*s){ static const char*q; static u8 x; q=s; x=c; ly=21; la=AMA; while(*q){ if(visto[x]!=*q){ visto[x]=*q; lx=x; letra(*q); } ++q; ++x; } }       /* solo las que cambian */
static void __fastcall__ num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; static u8 i,c; static u16 v; static char*q; v=n; q=o; for(i=5-d;i<5;++i){ c='0'; while(v>=pw[i]){ v-=pw[i]; ++c; } *q=c; ++q; } *q=0; }
static void __fastcall__ caja(u8 c,u8 y,u8 w,u8 h,u8 v,u8 a){ lx=c; ly=y; lw=w; lh=h; lv=v; la=a; llena(); }
static void __fastcall__ grande(u8 y,const char*s,const u8*t){               /* letras de 16 x 40, un color por fila */
  static u8 r,q,c,yy; static u16 b; static const char*z; static const u8*w; z=s; w=t; yy=y; c=20-largo(s);
  while(*z){ if(*z!=' '){ b=FUENTE[*z-32]<<1; for(r=0;r<5;++r){ q=b>>13; b<<=3; caja(c,yy+r,1,1,(q&4?0xF0:0)|(q&2?0x0F:0),w[r]); caja(c+1,yy+r,1,1,q&1?0xF0:0,w[r]); } } ++z; c+=2; }
}
static void __fastcall__ marco(u8 y,u8 h,u8 c,u8 a){ caja(0,y,40,h,0,0); caja(c,y,40-2*c,h,0,a); caja(c+1,y+1,38-2*c,h-2,0,0); }
static void barra(void){ static u8 i,a; if(!boss||state) return; for(i=0;i<10;++i){ a=i<bhp?(bphase==1?BLA:bphase==2?AMA:ROJ):0xB0; caja(15+i*2,23,1,1,i<bhp?0x7E:0x18,a); } }   /* vida del Shogun */
static void marcador(void){
  static char t[8]; static u8 v;
  if(hud&2){ for(v=0;v<40;++v) visto[v]=0; caja(0,20,40,5,0,0); caja(0,20,40,1,0,BROJ); txt(4,20,"PUNTOS  MONEDAS  VIDAS  NIVEL",BROJ); }
  hud=0;
  num(t,score,5); cifras(4,t); num(t,coins,2); cifras(14,t);
  if(cheat) cifras(22,"++"); else { v=lives<0?0:lives; num(t,v,2); cifras(22,t); }
  if(lvl>=NLEV) cifras(28,"JEFE"); else { num(t,lvl+1,2); cifras(29,t); }
  barra();
}
static void mensaje(void){
  msg=0; caja(0,23,40,1,0,0); if(state) return;
  if(boss){ txt(7,23,"SHOGUN",BLA); barra(); }
  else if(haskey) centro(23,"LLAVE CONSEGUIDA. VE A LA PUERTA",VER); else centro(23,"COGE LA LLAVE Y VE A LA PUERTA",AMA);
}
/* ---------- reglas (iguales que en el QL) ---------- */
static u16 rnd(void){ rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return rs; }
static u8 btop(void){ return bjt?132-JT[bjt]:132; }
static void __fastcall__ suenaTema(u8 n){ static u8 m; m=musica?n:0; if(tema!=m) sid_tema(m); }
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
static void vacia(void){ static u8 x; for(x=0;x<8;++x) a_on[x]=0; for(x=0;x<4;++x) b_on[x]=h_t[x]=0; fc&=3; quietos(); }
static void __fastcall__ load(u8 full){
  static u8 x,y,c; static u8*q; static u8 todo; todo=full;
  boss=lvl>=NLEV; bshow=0; nen=0; haskey=boss; vacia();
  if(boss){
    q=g; for(y=0;y<GH;++y,q+=32) for(x=0;x<32;++x) q[x]=(x<3||x>=GW)?'x':(y==GH-1?'#':' ');
    p_x=p_sx=5; p_y=p_sy=13; bphase=1; bhp=10; bkind=0; bossReset(); state=3; wc=0;
  } else {
    apaga(); cs=NIVELES; cd=PUNT; deslz(); cs=PUNT+(u16)lvl*420; ponfilas();      /* se descomprimen en la memoria de pantalla, a oscuras */
    q=g; for(y=0;y<GH;++y,q+=32) for(x=0;x<GW;++x){ c=q[x];
      if(c=='P'){ p_x=p_sx=x; p_y=p_sy=y; q[x]=' '; }
      else if(c=='E'||c=='F'){ e_x[nen]=e_sx[nen]=x; e_y[nen]=e_sy[nen]=y; e_dir[nen]=e_face[nen]=(c=='E')?1:-1; e_cd[nen]=0; e_dead[nen]=0; e_paso[nen]=0; e_hat[nen]=nen&3; ++nen; q[x]=' '; }
      else if(c=='D'){ doorx=x; doory=y; } }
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
  if(c=='$'){ g[(u16)p_y*32+p_x]=' '; cambia(p_x,p_y); ++coins; if(coinstot<999) ++coinstot; score+=100; hud|=1; SUENA(S_MONEDA);
    if(coins>=50){ coins=0; if(lives<99) ++lives; SUENA(S_VIDA); } }
  else if(c=='k'){ g[(u16)p_y*32+p_x]=' '; cambia(p_x,p_y); haskey=1; SUENA(S_LLAVE); cambia(doorx,doory); hud|=1; msg=1; }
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
static void teclas(void){                                                 /* cursores y espacio, OPQA, o joystick en cualquiera de los dos puertos */
  static u8 d,i,may; k=0; leetec();
  may=(tec[1]&128)|(tec[6]&16);
  d=tec[0]; if(d&4) k|=may?2:16; if(d&128) k|=may?4:128; if(d&2) k|=1;
  if(tec[4]&64) k|=2; if(tec[5]&2) k|=16; if((tec[1]&4)&&!((tec[1]&128)&&(tec[0]&132)==132)) k|=128;
  d=tec[7]; if(d&64) k|=4; if(d&16) k|=64; if(d&130) k=8;
  d=joy; if(d){ if(d&1) k|=4; if(d&2) k|=128; if(d&4) k|=2; if(d&8) k|=16; if(d&16) k|=64; }
  for(i=1;i<8;++i){ d=tec[i]&~ant[i]; ant[i]=tec[i]; if(d) switch(i){ case 7: if(d&64) truco('Q'); break; case 1: if(d&2) truco('W'); if(d&64) truco('E'); break; case 2: if(d&2) truco('R'); if(d&64) truco('T'); break; case 3: if(d&2) truco('Y'); break; case 4: if((d&16)&&tec[4]==16) cambioM=1; break; } }                 /* O+Q+espacio hacen aparecer una M que nadie ha pulsado: solo vale si va sin la O */
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; suenaTema(temaDe()); } }
/* ---------- dibujo ---------- */
/* Lista de sprites: los tres primeros son el ronin (cuerpo, faja y sombrero). Una y de 0 = no se ve */
/* sin llamadas, que en el 6502 salen caras: nunca pasan de 3 + 12 + 8 + 4 + 4 = 31 */
#define PON(n,x,y,c) { vp[nv]=(n); vc[nv]=(c); vy[nv]=(y); vx[nv]=(x); ++nv; }
static void quita(void){ vy[0]=vy[1]=vy[2]=0; vn=3; monta(); }
static u8 ro_n,ro_x,ro_y;
static void ronin(void){ vp[0]=POSEB[ro_n]; vp[1]=POSEF[ro_n]; vp[2]=POSEH[ro_n]; vc[0]=0x80|3; vc[1]=2; vc[2]=7; vx[0]=vx[1]=vx[2]=ro_x; vy[0]=vy[1]=vy[2]=ro_y; }
static const u8 HAT[4]={2,4,5,8};
#define GUARDIA(n,x,y,h) { vp[nv]=GUARDH[n]; vc[nv]=HAT[h]; vp[nv+1]=GUARDB[n]; vc[nv+1]=0x81; vy[nv]=vy[nv+1]=(y); vx[nv]=vx[nv+1]=(x); nv+=2; }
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
  if(p_face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) ++n;
  x=por8[p_x]; f<<=1;
  if(p_mx>0) x-=f; else if(p_mx<0) x+=f; ro_n=n; ro_x=x;
  if(!p_my&&!p_air&&!p_ja) ro_y=suelo[p_y];
  else { y=p_y*12+12; h=p_air?JY[p_air]:0; f+=f>>1; if(p_my>0) y-=f; else if(p_my<0) y+=f;
    if(fc<3) h=(h*(fc+1)+(p_ja?JY[p_ja]:0)*(3-fc))>>2;
    ro_y=(y>h?lin[y-h]:0)+29; } ronin();
}
static void pintaShogun(void){
  static u8 n,i,x,y,b; static const u8*q; static const u8*f;
  n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0; b=(bflash&4)||(bst==1&&(bt1&4)); y=lin[btop()+36]+14; x=(bx0<<3)+8; q=JEFE+n*6; f=FASE+(bphase-1)*3;
  for(i=0;i<2;++i,y+=21){ if(q[2]) PON(q[2],x,y,b?1:f[2]); if(q[1]) PON(q[1],x,y,b?1:f[1]); PON(q[0],x,y,b?0x81:0x80|f[0]); q+=3; }
}
static const u8 FALTA[11]={7,7,6,5,5,4,3,2,2,1,0};                          /* puntos que le quedan al ninja para llegar a su casilla */
static void pinta(void){
  static u8 i,n,d,q,y,h; static s8 m;
  if(state==0){
    pintaJugador(); nv=3; if(boss&&bshow) pintaShogun(); d=FALTA[ec];
    for(i=0;i<nen;++i) if(!e_dead[i]){
      q=por8[e_x[i]]; m=e_mx[i]; n=0;
      if(m){ if(m>0) q-=d; else q+=d; if(d>3) n=2; else if(d<2&&(e_paso[i]&1)) n=4; } if(!e_my[i]) y=suelo[e_y[i]]; else y=lin[e_y[i]*12+12-d-(d>>1)]+29;
      if(e_face[i]<0) ++n; h=e_hat[i]; GUARDIA(n,q,y,h);
    }
    ++cuadros;
    for(i=0;i<8;++i) if(a_on[i]){ d=(u16)a_xf[i]>>2; n=(d&4)?SP_EST0:SP_EST1; y=lin[a_y[i]]+47; PON(n,d+7,y,i<4?1:10); }
    for(i=0;i<4;++i){
      if(h_t[i]){ if(cuadros&1) --h_t[i]; n=h_t[i]; if(n) PON(n>2?SP_HUMO0:SP_HUMO1,(h_x[i]<<3)+4,lin[h_y[i]*12+12]+29,n>2?7:8); }
      if(b_on[i]){ d=b_xf[i]>>2; if(b_kind[i]) PON(SP_BOLA,d+7,180,7) else PON(SP_OLA,d+4,197,3) }
    }
    vn=nv; monta();
  }
  espera((u8)ultimo);
  while(nc){ --nc; casilla(camx[nc],camy[nc]); }
  if(hud) marcador(); if(msg) mensaje();
}
static void negro(void){ caja(0,0,40,25,0,0); }
static void __fastcall__ cana(u8 c,u8 n){ static u8 y,x,m; x=c; m=n; for(y=0;y<20;++y,++m) adorno(x,y,(m&3)==3?B_CANA0:B_CANA1); }
static void __fastcall__ farol(u8 c,u8 f){ static u8 i,j,x,y; x=c; y=f; for(i=0;i<4;++i) for(j=0;j<3;++j) adorno(x+j,y+i,B_FAROL00+i*3+j); }
static void __fastcall__ imagen(const u8*p,const u8*m,const u8*c,u16 des){ cs=p; cd=PUNT+(des<<3); deslz(); cs=m; cd=PANT+des; deslz(); cs=c; cd=COLO+des; deslz(); }
static void entrada(void){                                                /* prepara la pantalla del nivel, a oscuras */
  static u8 x,y;
  apaga(); quita(); nc=0; modo0=ANCHO; nz=0; if(state==3) { zona(4,FINO); zona(16,ANCHO); } zona(20,FINO); negro(); colores(TEMAL+(lvl%10)*7);
  if(boss){ imagen(ARENP,ARENM,ARENK,40); for(x=3;x<GW;++x) casilla(x,GH-1); for(x=5;x<9;++x) cana(x,x*3); cana(34,2); }     /* la arena: la luna y los montes del menu; un bosquecillo hace de pared */
  else { for(y=0;y<GH;++y) for(x=0;x<GW;++x) if(CELL(x,y)!=' ') casilla(x,y); cana(5,lvl); cana(34,lvl+2); }
  cana(0,1); cana(39,3); for(y=1;y<20;y+=9){ if(y<12){ farol(1+(y>9),y); farol(36-(y>9),y+2); } }
  hud=3; msg=1;
  if(state==3){ marco(4,12,8,FROJ); grande(6,"FINAL",ORO); centro(12,"EL SHOGUN",CIA); centro(13,"PREPARATE",BLA); SUENA(S_GONG); }
  marcador(); mensaje(); quita(); enciende(); suenaTema(temaDe()); ultimo=tics;
}
static void __fastcall__ menupic(u8 con){ apaga(); quita(); negro(); nz=0; if(con){ imagen(MENUP,MENUM,MENUK,0); modo0=ANCHO; } else { imagen(ARENP,ARENM,ARENK,0); caja(0,0,40,7,0,0); modo0=FINO; zona(7,ANCHO); } zona(18,FINO); caja(0,18,40,7,0,0); quita(); }
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  static char t[14]="PUNTOS "; num(t+7,score,5);
  if(state==4){ menupic(0); grande(1,"VICTORIA",ORO); centro(19,"EL SHOGUN HA CAIDO",BLA); centro(21,t,AMA); centro(23,"PULSA DISPARO",VER); enciende(); hud=msg=0; suenaTema(7); }
  else {
    nz=0; zona(5,FINO); zona(16,ANCHO); zona(20,FINO); quita();
    if(state==1){ marco(5,11,4,FVER); grande(7,"NIVEL SUPERADO",VERD); centro(13,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",BLA); }
    else { marco(5,11,4,FROJ); grande(6,"FIN DE PARTIDA",FUEGO); centro(12,t,AMA); centro(14,"DISPARO: OTRA PARTIDA",VER); suenaTema(8); }
    marcador(); mensaje();
  }
  ultimo=tics;
}
/* ---------- menu y bucle ---------- */
static const char*const CON[]={"1CONTROLES","","2JOYSTICK EN CUALQUIER PUERTO","2O CURSORES Y ESPACIO","2O ESTAS TECLAS:","","3Q: SALTAR Y SUBIR","3A: AGACHARSE Y BAJAR","3O - P: IZQUIERDA Y DERECHA","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4RUN/STOP: VOLVER AL MENU","","1PULSA DISPARO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2COGE LA LLAVE Y VE A LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","4CON 50 MONEDAS GANAS UNA VIDA","","1PULSA DISPARO",0};
static void __fastcall__ hoja(const char*const*s){ static u8 y; static const char*const*q; static const u8 C[4]={AMA,CIA,BLA,VER}; q=s; y=4; apaga(); quita(); negro(); modo0=FINO; nz=0; marco(2,20,2,FROJ); while(*q){ if(**q) centro(y,*q+1,C[**q-'1']); ++q; ++y; } quita(); enciende(); }
static u8 pv;
static u8 pulsa(void){ static u8 t,i; teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~pv; pv=t; return i; }
static void paseo(void){                                                  /* en el menu, dos guardias persiguen al ronin por delante de los montes */
  static u8 x,t,i,q,o; ++t; if(t&1) ++x; if(x>=250) x=0; i=(t>>3)&3; if(x<224){ ro_n=(i&1)?D_P_PIE:i?D_P_ANDA2:D_P_ANDA1; ro_x=x; ro_y=173; ronin(); } else vy[0]=vy[1]=vy[2]=0; nv=3;
  for(i=0;i<2;++i){ q=x-36-i*24; if(q<224){ o=(((t>>3)+i)&1)?0:(((t>>4)+i)&1)?2:4; GUARDIA(o,q,173,i); } } vn=nv; monta();
}
static void menu(void){
  static const char*o; static u8 op,i,que,hojas; op=0; que=1; hojas=0;
  enMenu=1; state=0; menupic(1); enciende(); suenaTema(1);
  for(;;){
    i=pulsa();
    if(hojas){ if(i){ hojas=0; menupic(1); enciende(); que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(i&1)?(op?op-1:3):(op==3?0:op+1); que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); if(!op) break; if(op==3){ cambioM=1; miraM(); } else { hojas=1; hoja(op==1?CON:AYU); } }
    if(vio!=musica) que=1; vio=musica;
    if(que){ que=0; if(!hojas) for(i=0;i<4;++i){ o=i==0?"JUGAR":i==1?"CONTROLES":i==2?"COMO SE JUEGA":musica?"MUSICA: SI":"MUSICA: NO"; caja(11,19+i,18,1,0,i==op?BROJ:0); centro(19+i,o,i==op?BROJ:BLA); } }
    ultimo=tics; if(!hojas) paseo(); espera((u8)ultimo);
  }
  enMenu=0; escc=0; pk=k=65;
}
static u8 vuelta(void){                                                   /* un fotograma: pasos de juego y dibujo; 1 = al menu */
  static u16 a; static u8 n;
  teclas(); miraM(); a=tics; n=(u16)(a-ultimo)>5?5:a-ultimo; ultimo=a; if(!n) n=1;
  if(k&8){ escc+=n; if(escc>=15) return 1; } else escc=0; k&=~8;
  while(n){ --n; tick(); if(fin) return 1; if(nuevo) break; }
  if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } else pinta();
  return 0;
}
static void tablas(void){ static u8 i,r; for(i=0;i<GH*12;++i) rowof[i]=i/12; for(i=0;i<GH*12+20;++i){ r=i%36; lin[i]=i/36*32+(r<24?r:24+((r-24)*2+1)/3); } for(i=0;i<32;++i) por8[i]=i<<3; for(i=0;i<GH;++i) suelo[i]=lin[i*12+12]+29; rs=0xACE1; musica=1; }
#ifndef NIVEL0
#define NIVEL0 0
#endif
void main(void){
  static u16 t; tablas(); pv=255; enMenu=1; suenaTema(1);
  t=tics; while(tics-t<500&&!(pulsa()&4)) espera((u8)tics);
  for(;;){ menu(); cheat=0; fin=0; lvl=NIVEL0; load(1); nuevo=0; entrada(); while(!vuelta()); }
}
