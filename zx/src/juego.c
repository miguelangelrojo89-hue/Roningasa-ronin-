/* El Roningasa Ronin, ZX Spectrum 48K. La logica es la del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas
   (casillas de 8 x 12, 50 pasos por segundo); esa parte es la misma que en el CPC. Aqui se dibuja 25 veces por segundo. Cada tres filas de casillas ocupan
   32 lineas (12 + 12 + 8): asi los suelos casan con los cuadros de color. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s ---------- */
extern volatile u16 tics; extern volatile u8 tec[9]; extern volatile u8 tema,baja,ay;
extern u8 px,py,t1,t2,uno,rc,ry,rw,rh,rv,ra,lx,ly,lt; extern u16 cs,cd,lis,lis0,lis1,lisn,ult;
extern const u8 BALD[],NIVELES[],MENU[];
void sonido(u8 n); void pontema(u8 n); void espera(u8 n); void leetec(void); void pon(u8 n); void repon(void); void copia(void); void ensena(void); void apaga(void); void vuelca(u8 n);
void baldosa(void); void rect(void); void letra(u8 c); void deslz(void);
#ifndef FONDO
#define FONDO 0x5D00
#define TRAB 0x7100
#define ATF ((u8*)0x8500)
#define ATT ((u8*)0x8780)
#define LISTA(n) ((n)?0x5B80:0x5B00)                  /* 25 rectangulos cada una; debajo de la pila */
#define PATR ((volatile u8*)0x5800)
#endif
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define SUENA(n) sonido(n)
/* colores: tinta + 8 x papel + 64 si es brillante */
enum { AZU=65,ROJ,MAG,VER,CIA,AMA,BLA }; enum { NEG=0 };
#ifdef SIMULA
#define ESPERA (tics=ult+2)
#else
#define ESPERA espera(2)
#endif
/* ---------- estado ---------- */
typedef struct{ s8 x,y,sx,sy,face; u8 air,jl,prone,swing,moving; s8 mx,my; u8 ja; } Pl;      /* mx,my,ja: solo para dibujar suave */
typedef struct{ s8 x,y,sx,sy,face,dir; u8 cd,dead,hat; s8 mx,my; u8 paso; } En;
typedef struct{ s16 xf; u8 y; s8 d; u8 on; } Bu;
typedef struct{ s16 xf; s8 d; u8 on,kind; } BP;
static u8 g[GH][32]; static u8 rowof[GH*12+4], lin[GH*12+20];
static Pl p; static En en[8]; static u8 nen; static Bu pb[NPB],eb[4]; static BP bp[4];
static u8 state,coins,haskey,hud,msg,fireq,lvl,cheat; static s8 lives; static u16 score,rs,coinstot;
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow; static s8 bhp,bdir,bx0,btx;
static u8 doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadro;
static const s8 JY[5]={0,-3,-7,-8,-5}, JT[9]={0,6,11,15,16,15,11,6,0};
typedef struct{ u8 x,y,t; } Humo; static Humo humo[4];                    /* nubecillas: solo adorno */
/* ---------- pantalla ---------- */
static u8 cual; static u16 lfin;                              /* rectangulos: columna, linea, ancho, alto, dibujo */
/* por nivel: ladrillo (papel), escalera y cuerda */
static const u8 TEMAL[10][3]={{16,VER,AMA},{8,AMA,CIA},{24,CIA,VER},{32,AMA,MAG},{40,MAG,AMA},{16,CIA,VER},{8,VER,MAG},{48,CIA,VER},{24,VER,AMA},{32,CIA,ROJ}};
static const u8*tl;
/* color de cada casilla: 1, 2, 3 = el del nivel; la segunda cifra dice si llega a la franja que comparten las dos filas (4 = hacia abajo, 8 = hacia arriba) */
static const u8 TCOL[]={ BLA,1,2,2,3,AMA,AMA,AMA,ROJ,VER,VER,VER,VER,BLA,BLA,BLA,BLA,BLA,ROJ,BLA,BLA,BLA,BLA,BLA,BLA };
static u8 bal(s8 x,s8 y){
  u8 up,dn,t=y%3;
  switch(g[y][x]){ case '$': return t?B_MONEDA1:B_MONEDA0; case '#': return B_LADRILLO; case 'H': return t==2?B_ESCALERAS:B_ESCALERA; case '-': return B_CUERDA; case 'D': return haskey?B_PUERTAA:B_PUERTAC;
    case 'k': return B_LLAVE; case 'a': return B_CARTEL0; case 'b': return B_CARTEL1; case 'c': return B_CARTEL2; case 'p': return B_POSTE; case '^': return B_PINCHOS; case 'r': return t==2?B_ROCAS:B_ROCA;
    case '=': up=y>0&&g[y-1][x]=='='; dn=y<GH-1&&g[y+1][x]=='='; up=up?(dn?B_COLM:B_COLB):(dn?B_COLA:B_COL1); return t==2?up-B_COL1+B_COL1S:up; }
  return B_NADA;
}
static u8 tinta(u8 b){ b=TCOL[b]; return b>3?b:tl[b-1]; }
static void colorea(u8 x,u8 gr){                                          /* los cuatro cuadros de color de una columna de tres casillas */
  u8 y=gr*3,a=bal(x,y),b=bal(x,y+1); u8*q=ATF+(u16)(gr<<7)+x+2;
  *q=tinta(a); q+=32; *q=(b==B_ESCALERA||b>=B_PUERTAC&&b!=B_PINCHOS)?tinta(b):(a==B_ESCALERA||a>=B_CARTEL0)?tinta(a):BLA; q+=32; *q=tinta(b); q+=32; *q=tinta(bal(x,y+2));
}
static void casilla(u8 x,u8 y){ rc=x+2; ry=lin[y*12]; rh=y%3==2?8:12; cs=(u16)(BALD+bal(x,y)*12); baldosa(); colorea(x,y/3); }
static void anota(u8 c,u8 y,u8 w,u8 h){ u8*q=(u8*)lfin; q[0]=c; q[1]=y; q[2]=w; q[3]=h; q[4]=255; lfin+=5; }
static void cambia(u8 x,u8 y){ casilla(x,y); anota(x+2,ry,1,rh); }         /* se vera al reponer el fondo */
static void limpialistas(void){ cual=0; lfin=LISTA(0); }
/* ---------- letras ---------- */
static void txt(u8 c,u8 y,const char*s,u8 t){ lx=c; ly=y; lt=t; for(;*s;s++){ letra(*s); lx++; } }
static u8 largo(const char*s){ u8 n=0; while(*s++) n++; return n; }
static void centro(u8 y,const char*s,u8 t){ txt((33-largo(s))>>1,y,s,t); }
static void num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; u8 i,c; for(i=5-d;i<5;i++){ c='0'; while(n>=pw[i]){ n-=pw[i]; c++; } *o++=c; } *o=0; }
static void caja(u8 c,u8 y,u8 w,u8 h,u8 v,u8 a){ rc=c; ry=y; rw=w; rh=h; rv=v; ra=a; rect(); }
static const u8 ORO[5]={BLA,AMA,AMA,AMA,ROJ}, FUEGO[5]={AMA,AMA,ROJ,ROJ,MAG}, VERD[5]={BLA,VER,VER,VER,CIA};
extern const u16 FUENTE[59];
static void grande(u8 y,const char*s,const u8*t){                         /* letras de 16 x 40, un color por fila */
  u8 r,k,c=16-largo(s); u16 b; for(;*s;s++,c+=2){ if(*s==' ') continue; b=FUENTE[*s-32]<<1; for(r=0;r<5;r++){ k=b>>13; b<<=3; caja(c,y+r,1,1,(k&4?0xF0:0)|(k&2?0x0F:0),t[r]); caja(c+1,y+r,1,1,k&1?0xF0:0,t[r]); } }
}
static void marco(u8 y,u8 h,u8 c){ caja(c,y,32-2*c,h,0,16); caja(c+1,y+1,30-2*c,h-2,0,7); }
static void barra(void){ u8 i; if(boss&&state==0) for(i=0;i<10;i++) caja(10+i*2,23,1,1,0x7E,i<bhp?(bphase==1?BLA:bphase==2?AMA:ROJ):0); }   /* vida del Shogun */
static void marcador(void){
  char t[8]; u8 v;
  if(hud&2){ caja(0,20,32,4,0,7); caja(0,20,32,1,0,16+71); txt(1,20,"PUNTOS MONEDAS VIDAS NIVEL",16+71); }
  hud=0;
  num(t,score,5); txt(1,21,t,AMA); num(t,coins,2); txt(10,21,t,AMA);
  if(cheat) txt(17,21,"++",AMA); else { v=lives<0?0:lives; num(t,v,2); txt(17,21,t,AMA); }
  if(lvl>=NLEV) txt(22,21,"JEFE",AMA); else { num(t,lvl+1,2); txt(23,21,t,AMA); }
  barra();
}
static void mensaje(void){
  msg=0; caja(0,23,32,1,0,7); if(state) return;
  if(boss){ txt(2,23,"SHOGUN",BLA); barra(); }
  else if(haskey) centro(23,"LLAVE CONSEGUIDA. VE A LA PUERTA",VER); else centro(23,"COGE LA LLAVE Y VE A LA PUERTA",AMA);
}
/* ---------- reglas (iguales que en el QL) ---------- */
static u16 rnd(void){ rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return rs; }
static u8 cell(s8 x,s8 y){ if((u8)x>=GW||(u8)y>=GH) return '='; return g[y][x]; }
static u8 solid(s8 x,s8 y){ u8 c; if((u8)x>=GW||(u8)y>=GH) return 1; c=g[y][x]; return c=='#'||c=='='||c=='r'||c=='x'; }
static u8 supported(s8 x,s8 y){ u8 c=cell(x,y); if(c=='H'||c=='-') return 1; return solid(x,y+1)||cell(x,y+1)=='H'; }
static u8 btop(void){ return 132-(bjt?JT[bjt]:0); }
static void suenaTema(u8 n){ if(!musica) n=0; if(tema!=n) pontema(n); }
static u8 temaDe(void){ return enMenu?1:state==2?8:state==4?7:boss?6:2+(lvl&3); }
static void bossReset(void){ u8 i; bx0=22; bdir=-1; bst=0; bjt=bjf=0; batk=75; bq=0; bmvc=0; bflash=0; for(i=0;i<4;i++) bp[i].on=0; }
static void quietos(void){ u8 i; p.mx=p.my=0; p.ja=0; for(i=0;i<8;i++) en[i].mx=en[i].my=0; }
static void die(void){
  u8 i;
  if(state!=0) return;
  if(cheat&&!(p.y>=GH-1||cell(p.x,p.y)=='^')) return;
  SUENA(S_MUERTE);
  if(!cheat){ lives--; hud|=1; if(lives<=0){ state=2; msg=nuevo=1; wc=0; return; } }
  p.x=p.sx; p.y=p.sy; p.air=0; p.prone=0;
  for(i=0;i<NPB;i++) pb[i].on=0; for(i=0;i<4;i++) eb[i].on=0;
  for(i=0;i<nen;i++){ en[i].x=en[i].sx; en[i].y=en[i].sy; }
  quietos(); if(boss) bossReset();
}
static void hit(void){
  u8 i; En*e;
  if(state!=0||p.air) return;
  for(i=0,e=en;i<nen;i++,e++) if(!e->dead&&e->x==p.x&&e->y==p.y){ die(); return; }
}
static void vacia(void){ u8 x; for(x=0;x<NPB;x++) pb[x].on=0; for(x=0;x<4;x++) eb[x].on=bp[x].on=humo[x].t=0; fc=fc&3; quietos(); }
static void load(u8 full){
  s8 x,y; u8 c; En*e; const u8*q;
  boss=lvl>=NLEV; bshow=0; nen=0; haskey=boss; vacia();
  if(boss){
    for(y=0;y<GH;y++) for(x=0;x<32;x++) g[y][x]=(x<3||x>=GW)?'x':' ';
    for(x=3;x<GW;x++) g[GH-1][x]='#';
    p.x=p.sx=5; p.y=p.sy=13; bphase=1; bhp=10; bkind=0; bossReset(); state=3; wc=0;
  } else {
    cs=(u16)NIVELES; cd=FONDO; deslz(); q=(u8*)(FONDO+(u16)lvl*420); for(y=0;y<GH;y++) for(x=0;x<32;x++) g[y][x]=x<GW?*q++:' ';
    for(y=0;y<GH;y++) for(x=0;x<GW;x++){ c=g[y][x];
      if(c=='P'){ p.x=p.sx=x; p.y=p.sy=y; g[y][x]=' '; }
      else if(c=='E'||c=='F'){ e=&en[nen]; e->x=e->sx=x; e->y=e->sy=y; e->dir=e->face=(c=='E')?1:-1; e->cd=0; e->dead=0; e->paso=0; e->hat=nen&3; nen++; g[y][x]=' '; }
      else if(c=='D'){ doorx=x; doory=y; } }
    state=0;
  }
  p.face=1; p.air=p.jl=p.prone=p.swing=p.moving=0; fireq=0;
  if(full){ score=0; lives=3; coins=0; coinstot=0; }
  nuevo=2; hud=3; msg=1;
}
static u8 prect_hit(s16 x,u8 y,u8 w,u8 h){
  s16 qx=p.x<<3; u8 qy=p.y*12+(p.air?JY[p.air]:0),y0,y1;
  if(p.prone){ y0=qy+8; y1=qy+10; } else { y0=qy; y1=qy+11; }
  return x<=qx+7&&x+w-1>=qx&&y<=y1&&y+h-1>=y0;
}
static void bossDamage(void){
  u8 np,i;
  bhp--; SUENA(S_GOLPE); score+=300; hud|=1; msg=1; bflash=30;
  if(bhp<=0){ score+=5000; SUENA(S_CAE); state=4; nuevo=1; wc=0; return; }
  np=(bhp>=6)?1:((bhp>=3)?2:3);
  if(np!=bphase){ bphase=np; bst=0; batk=60; bq=0; for(i=0;i<4;i++) bp[i].on=0; SUENA(S_FASE); }
  else if(bphase==3){ bst=0; batk=60; }
}
static void bossFire(u8 kind){
  u8 i; BP*b;
  for(i=0,b=bp;i<4;i++,b++) if(!b->on){ b->kind=kind; b->d=(p.x<bx0)?-1:1; b->xf=((b->d<0)?((bx0<<3)-6):((bx0<<3)+24))<<2; b->on=1; SUENA(S_OLA); return; }
}
static u8 choca(s8 nx){ return nx<=p.x+1&&nx+2>=p.x; }
static void bossTick(void){
  s8 nx,tgt; u8 r;
  if(bflash) bflash--;
  if(bjt){ if(++bjf>=4){ bjf=0; if(++bjt>=9) bjt=0; } }
  if(bst==0){
    if(++bmvc>=(bphase==1?6:4)){ bmvc=0; nx=bx0+bdir;
      if(nx<3||nx>25||choca(nx)){ bdir=-bdir; nx=bx0+bdir; }
      if(nx>=3&&nx<=25&&!choca(nx)){ bx0=nx; bwalk^=1; } }
    if(bphase<3){
      if(batk) batk--;
      if(!batk&&!bjt){
        if(bphase==1){ bossFire(bkind); bkind^=1; batk=80; }
        else { r=rnd()&3; if(r<2) bossFire(r); else { bossFire(r-2); bq=((r-2)^1)+1; bqt=16; } batk=50; } }
      if(bq){ if(bqt) bqt--; else { bossFire(bq-1); bq=0; } }
      if(!bjt&&(rnd()&255)<(bphase==1?2:4)){ bjt=1; bjf=0; }
    } else { if(batk) batk--; else { bst=1; bt1=40; btx=p.x; SUENA(S_AVISO); } }
  } else if(bst==1){ if(--bt1==0){ bst=2; bmvc=0; } }
  else if(bst==2){ if(++bmvc>=2){ bmvc=0; bwalk^=1; tgt=btx-1; if(tgt<3) tgt=3; if(tgt>25) tgt=25;
      if(bx0<tgt) bx0++; else if(bx0>tgt) bx0--; else { bst=3; bt1=70; } } }
  else { if(--bt1==0){ bst=0; batk=80; } }
}
static void saleHumo(u8 x,u8 y){ u8 i; for(i=0;i<4;i++) if(!humo[i].t){ humo[i].x=x; humo[i].y=y; humo[i].t=6; return; } }
static void playerTick(u8 keys){
  u8 l=keys&2,r=keys&16,u=keys&4,d=keys&128,i,c; s8 dx,ox=p.x,oy=p.y; Bu*b;
  p.ja=p.air; if(p.swing) p.swing--; if(p.air) p.air--;
  p.moving=(keys&(2|4|16|128|64))!=0;
  if(!p.air&&!supported(p.x,p.y)){ p.y++; p.prone=0; fireq=0; }
  else {
    if(!u) p.jl=0; else { if(!p.jl&&cell(p.x,p.y)!='H'&&!p.air&&solid(p.x,p.y+1)){ dx=l?-1:(r?1:p.face);
      if(cell(p.x,p.y-1)=='-') p.y--;
      else if(cell(p.x+dx,p.y)=='r'&&!solid(p.x,p.y-1)&&!solid(p.x+dx,p.y-1)){ p.x+=dx; p.y--; p.face=dx; p.air=2; l=r=u=d=0; SUENA(S_ROCA); }
      else { p.air=4; SUENA(S_SALTO); }
    } p.jl=1; }
    p.prone=d&&cell(p.x,p.y)!='H'&&solid(p.x,p.y+1)&&!p.air;
    if(fireq){
      dx=l?-1:(r?1:p.face);
      if(p.air||p.prone) fireq=0;
      else if(solid(p.x+dx,p.y)) fireq=0;
      else { for(i=0,b=pb;i<NPB;i++,b++) if(!b->on) break;
        if(i<NPB){ b->xf=((p.x<<3)+(dx>0?7:0))<<2; b->y=p.y*12+5; b->d=dx; b->on=1; p.face=dx; p.swing=3; fireq=0; SUENA(S_TIRO); }
        else fireq--; }
    }
    if(l||r){ dx=r?1:-1; p.face=dx; if(!p.prone&&!solid(p.x+dx,p.y)){ p.x+=dx; } }
    else if(u){ if(cell(p.x,p.y)=='H'&&cell(p.x,p.y-1)=='H'){ p.y--; } }
    else if(d){ if(!solid(p.x,p.y+1)){ p.y++; } }
  }
  p.mx=p.x-ox; p.my=p.y-oy;
  if(p.y>=GH-1||cell(p.x,p.y)=='^'){ die(); }
  c=cell(p.x,p.y);
  if(c=='$'){ g[p.y][p.x]=' '; cambia(p.x,p.y); coins++; if(coinstot<999) coinstot++; score+=100; hud|=1; SUENA(S_MONEDA);
    if(coins>=50){ coins=0; if(lives<99) lives++; SUENA(S_VIDA); } }
  else if(c=='k'){ g[p.y][p.x]=' '; cambia(p.x,p.y); haskey=1; SUENA(S_LLAVE); cambia(doorx,doory); hud|=1; msg=1; }
  if(state==0&&haskey&&c=='D'){ state=1; wc=0; SUENA(S_NIVEL); score+=500; hud|=1; msg=nuevo=1; }
  hit();
}
static void enemyTick(void){
  u8 i,j,clear; s8 dr,c,nx; En*e; Bu*b;
  for(i=0,e=en;i<nen;i++,e++){ if(e->dead) continue; e->mx=e->my=0; e->paso++;
    if(e->cd) e->cd--;
    else if(e->y==p.y){ dr=(p.x>e->x)?1:((p.x<e->x)?-1:0); clear=dr!=0;
      for(c=e->x+dr;clear&&c!=p.x;c+=dr) if(solid(c,e->y)) clear=0;
      if(clear) for(j=0,b=eb;j<4;j++,b++) if(!b->on){ e->face=dr; b->xf=((e->x<<3)+(dr>0?7:0))<<2; b->y=e->y*12+5; b->d=dr; b->on=1; e->cd=12+(rnd()&7); SUENA(S_BALA); break; } }
    if(!supported(e->x,e->y)){ e->y++; e->my=1; continue; }
    nx=e->x+e->dir;
    if(solid(nx,e->y)||!supported(nx,e->y)){ e->dir=-e->dir; nx=e->x+e->dir; }
    if(!solid(nx,e->y)&&supported(nx,e->y)){ e->x=nx; e->face=e->dir; e->mx=e->dir; }
  }
  hit();
}
static void bulletTick(void){
  u8 i,j,hitp=0; s16 bx; s8 cx,cy; Bu*b; En*e; BP*q;
  for(i=0,b=pb;i<NPB;i++,b++) if(b->on){
    if(b->d>0) b->xf+=10; else b->xf-=10; bx=b->xf>>2;
    if(bx<0||bx>=224){ b->on=0; continue; }
    cx=bx>>3; cy=rowof[b->y];
    if(solid(cx,cy)){ b->on=0; continue; }
    if(boss&&bshow&&!bflash&&bx+2>=(bx0<<3)&&bx<=(bx0<<3)+23&&b->y+1>=btop()&&b->y-1<=btop()+35){
      b->on=0; if(bphase==3&&bst!=3) continue;
      bossDamage(); continue; }
    for(j=0,e=en;j<nen;j++,e++) if(!e->dead&&e->x==cx&&e->y==cy){ e->dead=1; saleHumo(e->x,e->y); SUENA(S_NINJA); score+=200; hud|=1; b->on=0; break; }
  }
  for(i=0,b=eb;i<4;i++,b++) if(b->on){
    if(b->d>0) b->xf+=5; else b->xf-=5; bx=b->xf>>2;
    if(bx<0||bx>=224){ b->on=0; continue; }
    cx=bx>>3; cy=rowof[b->y];
    if(solid(cx,cy)){ b->on=0; continue; }
    if(cx==p.x&&cy==p.y&&!p.air&&!p.prone){ hitp=1; b->on=0; }
  }
  if(boss) for(i=0,q=bp;i<4;i++,q++) if(q->on){
    j=bphase==1?6:9; if(q->d>0) q->xf+=j; else q->xf-=j; bx=q->xf>>2;
    if(bx<0||bx+6>=224){ q->on=0; continue; }
    cx=(bx+3)>>3; cy=q->kind?12:13;
    if(solid(cx,cy)){ q->on=0; continue; }
    if(prect_hit(bx,q->kind?148:164,q->kind?4:6,q->kind?4:3)){ hitp=1; q->on=0; }
  }
  if(hitp) die();
}
static void tick(void){                                                   /* 1/50 de segundo, en el mismo orden que el QL */
  if((k&64)&&!(pk&64)) fireq=6;
  if(state==0){
    bulletTick();
    if(boss){ bossTick(); if(state==0&&bshow&&prect_hit(bx0<<3,btop(),24,36)) die(); }
    if(++fc>=4){ fc=0; playerTick(k); }
    if(++ec>=11){ ec=0; enemyTick(); }
  } else if(state==3){ if(++wc>=150){ wc=0; state=0; bshow=1; nuevo=2; msg=1; hud=3; } }
  else if(state==1){ if(++wc>=75||((k&1)&&!(pk&1))){ wc=0; lvl++; load(0); } }
  else { if(wc<100) wc++; if((k&1)&&!(pk&1)||wc>60&&(k&64)&&!(pk&64)){ if(state==4) fin=1; else { lvl=0; load(1); } } }
  pk=k;
}
/* ---------- teclado y joystick ---------- */
static u8 joy;
static void truco(u8 b,char c){ static const char q[7]="QWERTY"; static u8 n; if(!b||cheat) return; if(c==q[n]){ if(++n==6){ cheat=1; n=0; hud|=1; } } else n=c=='Q'; }
static void teclas(void){
  static u8 a2,a5,a7; u8 d,j=tec[8]; k=0; leetec(); j=tec[8];
  if(tec[5]&2) k|=2; if(tec[5]&1) k|=16; if(tec[2]&1) k|=4; if(tec[1]&1) k|=128; if(tec[7]&1) k|=64; if(tec[6]&1) k|=1; if((tec[0]&1)&&(tec[7]&1)) k=8;
  if(!joy){ if(j&2) k|=2; if(j&1) k|=16; if(j&8) k|=4; if(j&4) k|=128; if(j&16) k|=64; }      /* Kempston */
  else { d=tec[4]; if(d&1) k|=64;
    if(joy==1){ if(d&16) k|=2; if(d&8) k|=16; if(d&2) k|=4; if(d&4) k|=128; }                 /* Sinclair: 6 7 8 9 0 */
    else { if(tec[3]&16) k|=2; if(d&4) k|=16; if(d&8) k|=4; if(d&16) k|=128; } }              /* cursores: 5 6 7 8 0 */
  d=tec[2]&~a2; a2=tec[2]; truco(d&1,'Q'); truco(d&2,'W'); truco(d&4,'E'); truco(d&8,'R'); truco(d&16,'T'); d=tec[5]&~a5; a5=tec[5]; truco(d&16,'Y');
  d=tec[7]&~a7; a7=tec[7]; if(d&4) cambioM=1;
#ifdef AUTO
  { static u16 q; static u8 n,v; if(!q) q=AUTO; if(!n){ q^=q<<7; q^=q>>9; q^=q<<8; v=(q&7)<4?16:(q&7)<6?2:0; if((q&0x70)<0x30) v|=4; if((q&0x700)<0x100) v|=128; if(q&0x800) v|=64; n=4+(q>>12); } n--; k=v; if(n&3) k&=~64; if(lives<3) lives=3;
    { static u16 z; if((++z&511)==0&&!boss&&state==0){ p.x=doorx; p.y=doory; quietos(); haskey=1; } } }
#endif
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; pontema(0); suenaTema(temaDe()); } }
/* ---------- dibujo ---------- */
static void sprite(u8 n,u8 x,s16 y,u8 a,u8 b){ if(y<0) y=0; if(y>148) y=148; px=x; py=y; t1=a; t2=b; pon(n); }       /* 16 x 12 */
static u8 pies(s16 q){ return q<0?0:lin[q]; }                               /* linea del QL -> linea del Spectrum */
static void pintaJugador(void){
  u8 n,c=cell(p.x,p.y); s16 y=p.y*12+12; s8 h; u8 mitad=fc<2,q=(p.x<<3)+12;
  if(p.prone) n=D_P_TUMBA;
  else if(p.my&&p.my<0&&c!='H'&&p.ja==0) n=D_P_SALTA;
  else if(c=='-') n=((p.x^p.y)&1)?D_P_CUERDA1:D_P_CUERDA2;
  else if(c=='H'&&!(solid(p.x,p.y+1)&&(p.mx||!p.my))) n=((p.y<<1)+mitad+p.x)&1?D_P_TREPA1:D_P_TREPA2;
  else if(p.air||(!p.mx&&p.my>0)) n=D_P_SALTA;
  else if(p.swing) n=D_P_TIRA;
  else if(p.mx) n=mitad?((p.x&1)?D_P_ANDA1:D_P_ANDA2):D_P_PIE;
  else n=D_P_PIE;
  if(p.face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) n++;
  h=p.air?JY[p.air]:0;
  if(mitad){ q-=p.mx<<2; if(p.my>0) y-=6; else if(p.my<0) y+=6; h=(h+(p.ja?JY[p.ja]:0))>>1; }
  sprite(n,q,(s16)pies(y+h)-12,AMA,CIA);
}
static void pintaShogun(void){
  static const u8 ACE[3]={ROJ,AMA,MAG},ARM[3]={CIA,VER,ROJ}; u8 n,i,j,c,r,b; u8*q;
  n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0; b=(bflash&&(bflash&4))||(bst==1&&(bt1&4));
  px=(bx0<<3)+16; py=pies(btop()+36)-36; t1=0; pon(D_S0+n); ((u8*)lis)[-1]=255;
  for(r=py>>3,i=(py+35)>>3;r<=i;r++){ j=(r<<3)+4-py; if(r>=20) break; c=b?BLA:j<13?ACE[bphase-1]:j<20?BLA:j<33?ARM[bphase-1]:AMA; q=ATT+((u16)r<<5)+bx0+2; q[0]=c; q[1]=(j>=20&&j<27&&!b)?AMA:c; q[2]=c; }
}
static const u8 FALTA[11]={6,6,4,4,4,2,2,2,0,0,0};                          /* puntos que le quedan al ninja para llegar a su casilla */
static void pinta(void){
  u8 i,n,d,q; En*e; Bu*b; BP*w; s16 y; static const u8 HAT[4]={ROJ,MAG,VER,AMA};
  cuadro++; lis0=LISTA(cual); lis1=lfin; repon(); lis=lisn=LISTA(cual^1); uno=0;
  if(state==0){
    if(boss&&bshow) pintaShogun();
    for(i=0,e=en;i<nen;i++,e++) if(!e->dead){
      d=FALTA[ec]; q=(e->x<<3)+12; y=e->y*12+12; if(e->mx>0) q-=d; else if(e->mx<0) q+=d; else if(e->my) y-=d+(d>>1);
      n=e->mx?(d>3?1:d?0:(e->paso&1)?2:0):0; sprite(D_E_N0+(n<<1)+(e->face<0),q,(s16)pies(y)-12,HAT[e->hat],BLA);
    }
    pintaJugador();
    for(i=0;i<4;i++){
      if(humo[i].t) sprite(--humo[i].t>2?D_O_HUMO0:D_O_HUMO1,(humo[i].x<<3)+12,pies(humo[i].y*12+12)-12,AMA,ROJ);
      uno=1;
      b=&eb[i]; if(b->on){ d=b->xf>>2; sprite((d&4)?D_O_EST0:D_O_EST1,d+13,lin[b->y]-2,MAG,MAG); }
      b=&pb[i]; if(b->on){ d=b->xf>>2; sprite((d&4)?D_O_EST0:D_O_EST1,d+13,lin[b->y]-2,BLA,BLA); }
      w=&bp[i]; if(boss&&w->on){ d=w->xf>>2; if(w->kind) sprite(D_O_BOLA,d+16,132,AMA,AMA); else sprite(D_O_OLA,d+16,148,CIA,CIA); }
      uno=0; }
  }
  ESPERA; copia(); lfin=lis; cual^=1;
  if(hud) marcador(); if(msg) mensaje();
}
static void paisaje(void){                                                /* la arena: la luna y los montes del menu, seis filas mas arriba */
  u16 i; u8*a=(u8*)(TRAB+1792),*b=(u8*)(FONDO+256); cs=(u16)MENU; cd=TRAB; deslz();
  for(i=0;i<2816;i++) *b++=*a++;
  a=(u8*)(TRAB+4608+224+352); b=ATF+32+352; for(i=0;i<352;i++) *--b=*--a; for(i=0;i<32;i++) *--b=BLA;
}
static u8 cana(u8 y){ y&=15; return y==15?0:y==14||!y?0x7E:0x3C; }
static void entrada(void){                                                /* prepara la pantalla del nivel, a oscuras */
  u8 x,y; u8*q=(u8*)FONDO; u16 i;
  apaga(); baja=2; limpialistas(); tl=TEMAL[lvl%10]; for(i=0;i<5120;i++) *q++=0; for(q=ATF,i=0;i<640;i++) *q++=BLA;
  if(boss){ paisaje(); for(x=3;x<GW;x++) casilla(x,GH-1); }
  else { for(y=0;y<GH;y++) for(x=0;x<GW;x++) casilla(x,y); }
  for(q=(u8*)FONDO,y=0;y<160;y++,q+=32){ q[0]=q[31]=cana(y); if(boss) for(x=1;x<5;x++) q[x]=cana(y+x*5); }        /* canas de bambu a los lados; con el Shogun, un bosquecillo hace de pared */
  for(q=ATF,y=0;y<20;y++,q+=32){ q[0]=q[31]=4; if(boss) for(x=1;x<5;x++) q[x]=(x&1)?VER:4; }
  ensena(); hud=3; msg=1;
  if(state==3){ marco(4,12,4); grande(6,"FINAL",ORO); centro(12,"EL SHOGUN",CIA); centro(13,"PREPARATE",BLA); SUENA(S_GONG); }
  marcador(); mensaje(); suenaTema(temaDe()); ult=tics;
}
static void colores(u16 i){ for(;i<576;i++) PATR[i]=((u8*)TRAB)[4608+i]; }
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  char t[14]; u8 i; const char*s="PUNTOS ";
  for(i=0;i<7;i++) t[i]=s[i]; num(t+7,score,5);
  if(state==1){ marco(5,11,0); grande(7,"NIVEL SUPERADO",VERD); centro(13,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",BLA); }
  else if(state==2){ marco(4,13,0); grande(6,"FIN DE PARTIDA",FUEGO); centro(12,t,AMA); centro(14,"ENTER O DISPARO: OTRA PARTIDA",VER); baja=0; suenaTema(8); }
  else {
    apaga(); cs=(u16)MENU; cd=TRAB; deslz(); caja(0,0,32,24,0,0); vuelca(144); colores(224);
    caja(0,0,32,7,0,0); grande(1,"VICTORIA",ORO); centro(18,"EL SHOGUN HA CAIDO",BLA); centro(20,t,AMA); centro(22,"PULSA DISPARO",VER); hud=msg=0; baja=0; suenaTema(7);
  }
  if(state!=4){ marcador(); mensaje(); } ult=tics;
}
/* ---------- menu y bucle ---------- */
#if !defined AUTO||defined PC                                               /* la partida automatica de las pruebas no lleva menu */
static const char*const CON[]={"1CONTROLES","","2JOYSTICK O TECLAS","","3Q: SALTAR Y SUBIR","3A: AGACHARSE Y BAJAR","3O - P: IZQUIERDA Y DERECHA","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4BREAK: VOLVER AL MENU","","1PULSA DISPARO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2COGE LA LLAVE Y VE A LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","4CON 50 MONEDAS GANAS UNA VIDA","","1PULSA DISPARO",0};
static void hoja(const char*const*s){ u8 y=5; static const u8 C[4]={AMA,CIA,BLA,VER}; caja(0,0,32,24,0,0); marco(2,19,0); for(;*s;s++,y++) if(**s) centro(y,*s+1,C[**s-'1']); }
static void portada(void){ caja(0,0,32,24,0,0); cs=(u16)MENU; cd=TRAB; deslz(); vuelca(144); colores(0); }
static void menu(void){
  static const char*const JOY[3]={"JOYSTICK: KEMPSTON","JOYSTICK: SINCLAIR","JOYSTICK: CURSORES"}; const char*o;
  u8 op=0,v=255,t,i,que=1,hojas=0;
  enMenu=1; state=0; baja=0; suenaTema(1); portada(); ult=tics;
  for(;;){
    teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~v; v=t;
    if(hojas){ if(i){ hojas=0; portada(); que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(i&1)?(op?op-1:4):(op==4?0:op+1); que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); if(!op) break; if(op==4){ cambioM=1; miraM(); que=1; } else if(op==3){ if(++joy==3) joy=0; que=1; } else { hojas=1; hoja(op==1?CON:AYU); } }
    if(que){ que=0; if(!hojas) for(i=0;i<5;i++){ o=i==0?"JUGAR":i==1?"CONTROLES":i==2?"COMO SE JUEGA":i==3?JOY[joy]:musica?"MUSICA: SI":"MUSICA: NO"; caja(5,18+i,22,1,0,i==op?16+AMA:7); centro(18+i,o,i==op?16+AMA:BLA); } }
    ESPERA; ult=tics;
  }
  enMenu=0; escc=0; pk=k=65;
}
#endif
static void inicia(void){
  u8 i,r; for(i=0;i<GH*12;i++) rowof[i]=i/12; for(i=0;i<GH*12+20;i++){ r=i%36; lin[i]=i/36*32+(r<24?r:24+((r-24)*2+1)/3); }
  rs=0xACE1; musica=1; limpialistas();
}
static void prepara(void){ if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } }
#ifndef NIVEL0
#define NIVEL0 0
#endif
static u8 vuelta(void){                                                   /* un fotograma: pasos de juego y dibujo; 1 = al menu */
  u16 a; u8 n;
  teclas(); miraM(); a=tics; n=(u16)(a-ult)>5?5:a-ult; ult=a; if(n<2) n=2;
  if(k&8){ escc+=n; if(escc>=15) return 1; } else escc=0; k&=~8;
  while(n--){ tick(); if(fin) return 1; if(nuevo) break; }
  if(nuevo) prepara(); else pinta();
  return 0;
}
static void empieza(void){ cheat=0; fin=0; lvl=NIVEL0; load(1); prepara(); }
void main(void){
  inicia();
#ifdef AUTO
  for(;;){ empieza(); while(!vuelta()); }
#endif
  for(;;){ menu(); empieza(); while(!vuelta()); }
}
