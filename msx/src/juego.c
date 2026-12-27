/* El Roningasa Ronin, MSX. La logica es la del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas (casillas de 8 x 12, 50 pasos por
   segundo): es la misma del CPC y del Spectrum. Los personajes son sprites y se mueven 50 veces por segundo; el fondo solo se toca cuando cambia.
   Cada tres filas de casillas ocupan 32 lineas (12 + 12 + 8), como en el Spectrum. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s ---------- */
extern volatile u16 tics; extern volatile u8 tec[9],joy; extern volatile u8 tema; extern volatile u8 baja;
extern u8 rc,ry,rh; extern u16 cs,cd,tope; extern u8 pares[];
extern const u8 BALD[],NIVELES[],MENUP[],MENUC[],PORP[],PORC[],SPRI[],POSES[],PAR[],SHOF[],SHOT[]; extern const u16 FUENTE[];
void sonido(u8 n); void pontema(u8 n); void espera(u16 desde); void leetec(void); void apaga(void); void enciende(void);
void vcopia(u8 n); void vrell(u8 v,u8 n); void vlee(u16 n); void colum(u8 base); void deslz(void);
void negro(void); void cero(void); void letra(u8 c,u8 x); u8 som(u8 a); extern u8 ly,lt,bb[7][2][24];
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define SUENA(n) sonido(n)
/* direcciones de la VRAM: puntos 0000, nombres 1800, atributos 1B00, colores 2000, sprites 3800 */
enum { AZU=0x51,ROJ=0x91,MAG=0xD1,VER=0x31,CIA=0x71,AMA=0xB1,BLA=0xF1, FROJ=0x18,FVER=0x1C,BROJ=0xF6 };       /* tinta y papel; las dos F solo tienen papel */
/* ---------- estado ---------- */
typedef struct{ s8 x,y,sx,sy,face; u8 air,jl,prone,swing,moving; s8 mx,my; u8 ja; } Pl;      /* mx,my,ja: solo para dibujar suave */
typedef struct{ s8 x,y,sx,sy,face,dir; u8 cd,dead,hat; s8 mx,my; u8 paso; } En;
typedef struct{ s16 xf; u8 y; s8 d; u8 on; } Bu;
typedef struct{ s16 xf; s8 d; u8 on,kind; } BP;
static u8 g[GH][32]; static u8 rowof[GH*12+4], lin[GH*12+20];
static Pl p; static En en[8]; static u8 nen; static Bu pb[NPB],eb[4]; static BP bp[4];
static u8 state,coins,haskey,hud,msg,fireq,lvl,cheat; static s8 lives; static u16 score,rs,coinstot;
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow; static s8 bhp,bdir,bx0,btx;
static u8 doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadros;
static const s8 JY[5]={0,-3,-7,-8,-5}, JT[9]={0,6,11,15,16,15,11,6,0};
typedef struct{ u8 x,y,t; } Humo; static Humo humo[4];                    /* nubecillas: solo adorno */
/* ---------- pantalla ---------- */
static u16 ultimo; static u8 sp[128],nsp,gira,nc,camx[4],camy[4],posa,vio,nuevoS,bpx,bpy,bpn,bcol,bpt;
static char visto[32];
/* por nivel: suelo (claro, medio, oscuro), escalera y cuerda (claro, oscuro). Las del Shogun, por fase: acento y armadura */
static const u8 TEMAL[10][7]={{9,8,6,3,2,11,10},{5,5,4,11,10,7,5},{13,13,6,7,5,3,2},{3,2,12,11,10,9,8},{7,7,5,13,13,11,10},{11,10,6,7,5,3,2},{15,14,4,3,2,9,8},{9,13,4,11,10,7,5},{10,10,12,7,5,15,14},{7,5,4,9,8,11,10}};
static const u8 FASE[3][4]={{9,8,7,5},{11,10,3,2},{13,13,9,6}};
static void ponpares(const u8*t,const u8*f,u8 blanco){
  u8 i,a,b; const u8*q=PAR; u8*o=pares;
  for(i=0;i<NPAR;i++){ a=*q++; b=*q++; if(a>=23) a=f[a-23]; else if(a>=16) a=t[a-16]; if(b>=23) b=f[b-23]; else if(b>=16) b=t[b-16];
    if(blanco){ if(a!=1) a=15; if(b!=1) b=15; } *o++=(a<<4)|b; }
}
static u8 bal(s8 x,s8 y){
  u8 up,dn,t=y%3;
  switch(g[y][x]){ case '$': return t?B_MONEDA1:B_MONEDA0; case '#': return B_LADRILLO; case 'H': return t==2?B_ESCALERAS:B_ESCALERA; case '-': return B_CUERDA; case 'D': return haskey?B_PUERTAA:B_PUERTAC;
    case 'k': return B_LLAVE; case 'a': return B_CARTEL0; case 'b': return B_CARTEL1; case 'c': return B_CARTEL2; case 'p': return B_POSTE; case '^': return B_PINCHOS; case 'r': return t==2?B_ROCAS:B_ROCA;
    case '=': up=y>0&&g[y-1][x]=='='; dn=y<GH-1&&g[y+1][x]=='='; up=up?(dn?B_COLM:B_COLB):(dn?B_COLA:B_COL1); return t==2?up-B_COL1+B_COL1S:up; }
  return B_NADA;
}
static void pieza(u8 c,u8 l,u8 h,u8 b){ rc=c; ry=l; rh=h; cs=(u16)BALD+(u16)b*24; colum(0); cs+=12; colum(0x20); }
static void casilla(u8 x,u8 y){ pieza(x+2,lin[y*12],y%3==2?8:12,bal(x,y)); }
static void cambia(u8 x,u8 y){ if(nc<4){ camx[nc]=x; camy[nc++]=y; } }     /* se vera despues de los sprites */
/* ---------- letras ---------- */
static void lugar(u8 c,u8 y){ cd=((u16)y<<8)|(c<<3); }
static void tinte(u8 v,u8 a){ vrell(v,8); cd|=0x2000; vrell(a,4); cd+=4; vrell(som(a),4); }
static void txt(u8 c,u8 y,const char*s,u8 t){ ly=y; lt=t; for(;*s;s++) letra(*s,c++); }
static void cifras(u8 c,const char*s){ ly=21; lt=AMA; for(;*s;s++,c++) if(visto[c]!=*s){ visto[c]=*s; letra(*s,c); } }       /* solo las que cambian */
static u8 largo(const char*s){ u8 n=0; while(*s++) n++; return n; }
static void centro(u8 y,const char*s,u8 t){ txt((33-largo(s))>>1,y,s,t); }
static void num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; u8 i,c; for(i=5-d;i<5;i++){ c='0'; while(n>=pw[i]){ n-=pw[i]; c++; } *o++=c; } *o=0; }
static void caja(u8 c,u8 y,u8 w,u8 h,u8 v,u8 a){ for(;h;h--,y++){ lugar(c,y); vrell(v,w<<3); cd|=0x2000; vrell(a,w<<3); } }
static const u8 ORO[5]={BLA,AMA,AMA,AMA,ROJ}, FUEGO[5]={AMA,AMA,ROJ,ROJ,MAG}, VERD[5]={BLA,VER,VER,VER,CIA};
static void grande(u8 y,const char*s,const u8*t){                         /* letras de 16 x 40, un color por fila */
  u8 r,k,c=16-largo(s); u16 b; for(;*s;s++,c+=2){ if(*s==' ') continue; b=FUENTE[*s-32]<<1; for(r=0;r<5;r++){ k=b>>13; b<<=3; lugar(c,y+r); tinte((k&4?0xF0:0)|(k&2?0x0F:0),t[r]); lugar(c+1,y+r); tinte(k&1?0xF0:0,t[r]); } }
}
static void marco(u8 y,u8 h,u8 c,u8 a){ caja(c,y,32-2*c,h,0,a); caja(c+1,y+1,30-2*c,h-2,0,BLA); }
static void barra(void){ u8 i; if(boss&&state==0) for(i=0;i<10;i++){ lugar(10+i*2,23); tinte(0x7E,i<bhp?(bphase==1?BLA:bphase==2?AMA:ROJ):0x11); } }   /* vida del Shogun */
static void marcador(void){
  char t[8]; u8 v;
  if(hud&2){ for(v=0;v<32;v++) visto[v]=0; caja(0,20,32,4,0,BLA); caja(0,20,32,1,0,BROJ); txt(1,20,"PUNTOS MONEDAS VIDAS NIVEL",BROJ); }
  hud=0;
  num(t,score,5); cifras(1,t); num(t,coins,2); cifras(10,t);
  if(cheat) cifras(17,"++"); else { v=lives<0?0:lives; num(t,v,2); cifras(17,t); }
  if(lvl>=NLEV) cifras(22,"JEFE"); else { num(t,lvl+1,2); cifras(23,t); }
  barra();
}
static void mensaje(void){
  msg=0; caja(0,23,32,1,0,BLA); if(state) return;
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
  s8 x,y; u8 c; En*e;
  boss=lvl>=NLEV; bshow=0; nen=0; haskey=boss; vacia();
  if(boss){
    for(y=0;y<GH;y++) for(x=0;x<32;x++) g[y][x]=(x<3||x>=GW)?'x':' ';
    for(x=3;x<GW;x++) g[GH-1][x]='#';
    p.x=p.sx=5; p.y=p.sy=13; bphase=1; bhp=10; bkind=0; bossReset(); state=3; wc=0;
  } else {
    apaga(); cs=(u16)NIVELES; cd=0x2000; tope=0x2000+(u16)(lvl+1)*420; deslz(); tope=0xFFFF; cs=0x2000+(u16)lvl*420;      /* se descomprimen en la memoria del VDP, a oscuras */
    for(y=0;y<GH;y++){ cd=(u16)g[y]; vlee(GW); cs+=GW; }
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
static void truco(u8 b,char c){ static const char q[7]="QWERTY"; static u8 n; if(!b||cheat) return; if(c==q[n]){ if(++n==6){ cheat=1; n=0; hud|=1; } } else n=c=='Q'; }
static void teclas(void){                                                 /* cursores y espacio, OPQA, o joystick en cualquiera de los dos puertos (el segundo boton salta) */
  static u8 a2,a4,a5; u8 d,j=joy; k=0; leetec();
  d=tec[8]; if(d&16) k|=2; if(d&128) k|=16; if(d&32) k|=4; if(d&64) k|=128; if(d&1) k|=64;
  d=tec[4]; if(d&16) k|=2; if(d&32) k|=16; if(d&64) k|=4; if(tec[2]&64) k|=128;
  if(tec[7]&128) k|=1; if(tec[7]&4) k=8;
  if(j&1) k|=4; if(j&2) k|=128; if(j&4) k|=2; if(j&8) k|=16; if(j&16) k|=64; if(j&32) k|=4;
  d=tec[4]&~a4; a4=tec[4]; truco(d&64,'Q'); truco(d&128,'R'); if(d&4) cambioM=1;
  d=tec[5]&~a5; a5=tec[5]; truco(d&16,'W'); truco(d&2,'T'); truco(d&64,'Y'); d=tec[3]&~a2; a2=tec[3]; truco(d&4,'E');
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; pontema(0); suenaTema(temaDe()); } }
/* ---------- dibujo ---------- */
/* La lista de sprites: los cuatro del ronin van siempre los primeros; los demas dan la vuelta, para que si hay mas de cuatro en una linea parpadeen por turnos. */
static void sprite(u8 n,u8 x,s16 y,u8 c){ u8*q; u8 i=gira+nsp++; if(i>=28) i-=28; q=sp+16+(i<<2); *q++=y-1; *q++=x; *q++=n<<2; *q=c; }
static u8 pies(s16 q){ return q<0?0:lin[q]; }                               /* linea del QL -> linea del MSX */
static void limpiasp(void){ u8 i; u8*q=sp; for(i=0;i<32;i++,q+=4) *q=209; nsp=0; gira+=5; if(gira>=28) gira-=28; }
static void subesp(void){ cs=(u16)sp; cd=0x1B00; vcopia(128); }
static void trozo(u16 a,u8 n){ cd=a; vcopia(n); cs+=n; cd=a+16; vcopia(n); cs+=n; }
static void subepose(void){ if(posa==bpt) return; bpt=posa; cs=(u16)POSES+(u16)posa*45; trozo(0x380C,4); trozo(0x3828,8); trozo(0x3840,9); trozo(0x3860,1); }
static void pintaJugador(void){
  u8 n,c=cell(p.x,p.y),x,yy; s16 y=p.y*12+12; s8 h; u8 mitad=fc<2,f=3-fc; const u8*q;
  if(p.prone) n=D_P_TUMBA;
  else if(p.my&&p.my<0&&c!='H'&&p.ja==0) n=D_P_SALTA;
  else if(c=='-') n=((p.x^p.y)&1)?D_P_CUERDA1:D_P_CUERDA2;
  else if(c=='H'&&!(solid(p.x,p.y+1)&&(p.mx||!p.my))) n=((p.y<<1)+mitad+p.x)&1?D_P_TREPA1:D_P_TREPA2;
  else if(p.air||(!p.mx&&p.my>0)) n=D_P_SALTA;
  else if(p.swing) n=D_P_TIRA;
  else if(p.mx) n=mitad?((p.x&1)?D_P_ANDA1:D_P_ANDA2):D_P_PIE;
  else n=D_P_PIE;
  if(p.face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) n++;
  h=p.air?JY[p.air]:0; x=(p.x<<3)+12; f<<=1;
  if(p.mx>0) x-=f; else if(p.mx<0) x+=f; f+=f>>1; if(p.my>0) y-=f; else if(p.my<0) y+=f;
  if(fc<3) h=(h*(fc+1)+(p.ja?JY[p.ja]:0)*(3-fc))>>2;
  yy=pies(y+h)-13; posa=n; q=POSES+(u16)n*45; h=n==D_P_TUMBA||n==D_P_TUMBA_I;
#define CAPA(i,dy,col) sp[4*i]=yy+(dy); sp[4*i+1]=x; sp[4*i+2]=4*i; sp[4*i+3]=col
  CAPA(0,(h?-5:-12),10); CAPA(1,(h?-4:-8),11); CAPA(2,3,7); if(q[44]){ CAPA(3,q[44],8); }
}
/* El Shogun va en el fondo, que ahi es negro: siete filas de tres cuadros, compuestas en la RAM */
static void componeShogun(void){
  u8 n,i,y,c,b,v; u8*o; const u8*q; const u8*t;
  n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0; b=(bflash&&(bflash&4))||(bst==1&&(bt1&4)); y=pies(btop()+36)-36;
  c=bphase|(b?128:0); if(c!=bcol){ bcol=c; ponpares(TEMAL[9],FASE[bphase-1],b); bpn=255; }
  if(n==bpn&&y==bpy&&bx0==bpx) return;
  cero(); bpn=n; bpy=y; t=SHOT+n*36; y-=96; nuevoS=1;
  for(i=0;i<36;i++,y++){ q=SHOF+(u16)*t++*6; o=bb[y>>3][0]+(y&7); v=*q++; *o=v; o+=8; *o=*q++; o+=8; *o=*q++; o+=8; *o=pares[*q++]; o+=8; *o=pares[*q++]; o+=8; *o=pares[*q]; }
}
static void subeShogun(void){
  u8 r,x=bx0+2; if(!nuevoS) return; nuevoS=0;
  if(bpx!=bx0){ if(bpx!=255){ if(bx0>bpx+1||bx0+1<bpx) caja(bpx+2,12,3,7,0,BLA); else caja((bx0>bpx?bpx:bpx+2)+2,12,1,7,0,BLA); } bpx=bx0; }     /* primero lo que deja libre: asi le da tiempo antes de que pase el haz */
  cs=(u16)bb; for(r=12;r<19;r++){ lugar(x,r); vcopia(24); cs+=24; cd|=0x2000; vcopia(24); cs+=24; }
}
static const u8 FALTA[11]={7,7,6,5,5,4,3,2,2,1,0};                          /* puntos que le quedan al ninja para llegar a su casilla */
static void pinta(void){
  u8 i,n,d,q; En*e; Bu*b; BP*w; s16 y; static const u8 HAT[4]={8,13,3,10};
  limpiasp();
  if(state==0){
    if(boss&&bshow) componeShogun();
    pintaJugador();
    for(i=0,e=en;i<nen;i++,e++) if(!e->dead){
      d=FALTA[ec]; q=(e->x<<3)+12; y=e->y*12+12; if(e->mx>0) q-=d; else if(e->mx<0) q+=d; else if(e->my) y-=d+(d>>1);
      n=e->mx?(d>3?1:d>1?0:(e->paso&1)?2:0):0; d=pies(y)-12; sprite(4+(e->face<0),q,d-13,HAT[e->hat]); sprite(6+(n<<1)+(e->face<0),q,d+3,15);
    }
    for(i=0;i<4;i++){
      if(humo[i].t&&(cuadros&1)) humo[i].t--; if(humo[i].t) sprite(humo[i].t>2?14:15,(humo[i].x<<3)+12,pies(humo[i].y*12+12)-12,humo[i].t>2?11:9);
      b=&eb[i]; if(b->on){ d=b->xf>>2; sprite((d&4)?12:13,d+13,lin[b->y]-2,9); }
      b=&pb[i]; if(b->on){ d=b->xf>>2; sprite((d&4)?12:13,d+13,lin[b->y]-2,15); }
      w=&bp[i]; if(boss&&w->on){ d=w->xf>>2; if(w->kind) sprite(17,d+16,132,11); else sprite(16,d+16,148,7); }
    }
    cuadros++;
  }
  espera(ultimo); subesp(); if(boss) subeShogun(); subepose();
  while(nc){ nc--; casilla(camx[nc],camy[nc]); }
  if(hud) marcador(); if(msg) mensaje();
}
static void vdp(void){                                                    /* nombres, sprites quietos y ninguno a la vista */
  u8 i,j; u8*q=(u8*)bb; cd=0x1800; for(i=0;i<24;i++,cd+=32){ for(j=0;j<32;j++) q[j]=(i<<5)|j; cs=(u16)q; vcopia(32); }
  cd=0x3800; for(i=0;i<8;i++){ vrell(0,0); cd+=256; } cs=(u16)SPRI; cd=0x3880; deslz(); limpiasp(); subesp(); bpt=255;
}
static void quita(void){ limpiasp(); subesp(); }
static void imagen(const u8*a,const u8*b){ cs=(u16)a; cd=0; deslz(); cs=(u16)b; cd=0x2000; deslz(); }
static void entrada(void){                                                /* prepara la pantalla del nivel, a oscuras */
  u8 x,y;
  apaga(); baja=2; nc=0; negro(); bcol=0; bpn=bpx=255; ponpares(TEMAL[lvl%10],FASE[0],0);
  if(boss){ cs=(u16)MENUP; cd=0xFA00; deslz(); cs=(u16)MENUC; cd=0x1A00; deslz(); vdp(); caja(0,0,32,1,0,BLA); for(x=3;x<GW;x++) casilla(x,GH-1); }     /* la arena: la luna y los montes del menu, seis filas mas arriba */
  else { vdp(); for(y=0;y<GH;y++) for(x=0;x<GW;x++) if(g[y][x]!=' ') casilla(x,y); }
  for(y=0;y<160;y+=8) for(x=0;x<(boss?5:1);x++){ pieza(x,y,8,((y>>3)+x*3)&1?B_CANA1:B_CANA0); if(!x) pieza(31,y,8,(y>>3)&1?B_CANA1:B_CANA0); }        /* canas de bambu a los lados; con el Shogun, un bosquecillo hace de pared */
  hud=3; msg=1;
  if(state==3){ marco(4,12,4,FROJ); grande(6,"FINAL",ORO); centro(12,"EL SHOGUN",CIA); centro(13,"PREPARATE",BLA); SUENA(S_GONG); }
  marcador(); mensaje(); enciende(); suenaTema(temaDe()); ultimo=tics;
}
static void menupic(void){ apaga(); quita(); negro(); imagen(MENUP,MENUC); }
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  char t[14]; u8 i; const char*s="PUNTOS ";
  for(i=0;i<7;i++) t[i]=s[i]; num(t+7,score,5); quita();
  if(state==1){ marco(5,11,0,FVER); grande(7,"NIVEL SUPERADO",VERD); centro(13,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",BLA); }
  else if(state==2){ marco(4,13,0,FROJ); grande(6,"FIN DE PARTIDA",FUEGO); centro(12,t,AMA); centro(14,"RETURN O DISPARO: OTRA PARTIDA",VER); baja=0; suenaTema(8); }
  else {
    menupic(); caja(0,0,32,7,0,BLA); grande(1,"VICTORIA",ORO); centro(18,"EL SHOGUN HA CAIDO",BLA); centro(20,t,AMA); centro(22,"PULSA DISPARO",VER); enciende(); hud=msg=0; baja=0; suenaTema(7);
  }
  if(state!=4){ marcador(); mensaje(); } ultimo=tics;
}
/* ---------- menu y bucle ---------- */
static const char*const CON[]={"1CONTROLES","","2CURSORES Y ESPACIO","2O JOYSTICK, O ESTAS TECLAS:","","3Q: SALTAR Y SUBIR","3A: AGACHARSE Y BAJAR","3O - P: IZQUIERDA Y DERECHA","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4ESC: VOLVER AL MENU","","1PULSA DISPARO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2COGE LA LLAVE Y VE A LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","4CON 50 MONEDAS GANAS UNA VIDA","","1PULSA DISPARO",0};
static void hoja(const char*const*s){ u8 y=5; static const u8 C[4]={AMA,CIA,BLA,VER}; apaga(); negro(); marco(2,20,0,FROJ); for(;*s;s++,y++) if(**s) centro(y,*s+1,C[**s-'1']); enciende(); }
static void portada(void){ menupic(); enciende(); }
static u8 pv;
static u8 pulsa(void){ u8 t,i; teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~pv; pv=t; return i; }
static void menu(void){
  const char*o; u8 op=0,i,que=1,hojas=0;
  enMenu=1; state=0; baja=0; suenaTema(1); portada();
  for(;;){
    i=pulsa();
    if(hojas){ if(i){ hojas=0; portada(); que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(i&1)?(op?op-1:3):(op==3?0:op+1); que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); if(!op) break; if(op==3){ cambioM=1; miraM(); } else { hojas=1; hoja(op==1?CON:AYU); } }
    if(vio!=musica) que=1; vio=musica;
    if(que){ que=0; if(!hojas) for(i=0;i<4;i++){ o=i==0?"JUGAR":i==1?"CONTROLES":i==2?"COMO SE JUEGA":musica?"MUSICA: SI":"MUSICA: NO"; caja(7,19+i,18,1,0,i==op?BROJ:BLA); centro(19+i,o,i==op?BROJ:BLA); } }
    ultimo=tics; espera(ultimo);
  }
  enMenu=0; escc=0; pk=k=65;
}
static u8 vuelta(void){                                                   /* un fotograma: pasos de juego y dibujo; 1 = al menu */
  u16 a; u8 n;
  teclas(); miraM(); a=tics; n=(u16)(a-ultimo)>5?5:a-ultimo; ultimo=a; if(!n) n=1;
  if(k&8){ escc+=n; if(escc>=15) return 1; } else escc=0; k&=~8;
  while(n--){ tick(); if(fin) return 1; if(nuevo) break; }
  if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } else pinta();
  return 0;
}
#ifndef NIVEL0
#define NIVEL0 0
#endif
void main(void){
  u8 i,r; u16 t;
  for(i=0;i<GH*12;i++) rowof[i]=i/12; for(i=0;i<GH*12+20;i++){ r=i%36; lin[i]=i/36*32+(r<24?r:24+((r-24)*2+1)/3); }
  rs=0xACE1; pv=255; musica=1; tope=0xFFFF; enMenu=1; vdp(); negro(); imagen(PORP,PORC); enciende(); suenaTema(1);
  t=tics; while(tics-t<400&&!(pulsa()&4)) espera(tics);
  for(;;){ menu(); cheat=0; fin=0; lvl=NIVEL0; load(1); nuevo=0; entrada(); while(!vuelta()); }
}
