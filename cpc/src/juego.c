/* El Roningasa Ronin, Amstrad CPC 6128. La logica es la del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas
   (casillas de 8 x 12, 50 pasos por segundo). Aqui se dibuja 25 veces por segundo, con casillas de 6 x 11 y movimiento suave. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s ---------- */
extern volatile u16 tics; extern volatile u8 tec[10]; extern volatile u8 tema,baja;
extern u8 px,py,cb,ph,rc,ry,rw,rh,rv,lx,ly,lt,lh; extern u16 cs,cd,ts,lis,lis0,lis1,tr0[192],tr1[192];
extern const u8 BALD[]; extern const u16 FUENTE[59];
void sonido(u8 n); void pontema(u8 n); void pon(u8 n); void borra(void); void baldosa(void); void aplica(void); void guarda(void); void deslz(void); void ordena(void);
void rect(void); void letra(u8 c); void crtc12(u8 v); void crtcreg(u8 r,u8 v); void borde(u8 c); void tinta(u8 n,u8 c);
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define SUENA(n) sonido(n)
/* ---------- estado ---------- */
typedef struct{ s8 x,y,sx,sy,face; u8 air,jl,prone,swing,moving; s8 mx,my; u8 ja; } Pl;      /* mx,my,ja: solo para dibujar suave */
typedef struct{ s8 x,y,sx,sy,face,dir; u8 cd,dead,hat; s8 mx,my; u8 paso; } En;
typedef struct{ s16 xf; u8 y; s8 d; u8 on; } Bu;
typedef struct{ s16 xf; s8 d; u8 on,kind; } BP;
static u8 g[GH][32]; static u8 rowof[GH*12+4], lin[GH*12+12], col8[232];
static Pl p; static En en[8]; static u8 nen; static Bu pb[NPB],eb[4]; static BP bp[4];
static u8 state,coins,haskey,hud,msg,fireq,lvl,cheat; static s8 lives; static u16 score,rs,coinstot;
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow; static s8 bhp,bdir,bx0,btx;
static u8 doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadro;
static const s8 JY[5]={0,-3,-7,-8,-5}, JT[9]={0,6,11,15,16,15,11,6,0};
typedef struct{ u8 x,y,t; } Humo; static Humo humo[4];                    /* nubecillas: solo adorno */
/* ---------- pantallas ---------- */
static u8 buf; static u8 lista[2][240]; static u16 lfin[2]; static const u8*pal; static u16 ult;
static void usa(u8 b){ buf=b; ts=(u16)(b?tr1:tr0); lis0=(u16)lista[b]; lis1=lfin[b]; }
static void tintas(const u8*t){ u8 i; pal=t; for(i=0;i<16;i++) tinta(i,t[i]); }
static void apaga(void){ u8 i; for(i=0;i<16;i++) tinta(i,NEGRO); }
static void limpialistas(void){ lfin[0]=(u16)lista[0]; lfin[1]=(u16)lista[1]; usa(buf); }
static void caja(u8 c,u8 y,u8 w,u8 h,u8 v){ rc=c; ry=y; rw=w; rh=h; rv=v; rect(); }
static void pantalla(const Sitio*s){                                      /* pantalla comprimida -> las dos pantallas y el fondo */
  cs=s->d; cb=s->b; cd=0xC000; deslz(); ordena(); ph=0x80; guarda(); ph=0xC0; aplica(); limpialistas();
}
static void anota(u8 b,u8 c,u8 y,u8 w,u8 h){ u8*q=(u8*)lfin[b]; u16 t=(u16)((b?tr1:tr0)+y); q[0]=t; q[1]=t>>8; q[2]=c; q[3]=w; q[4]=h; lfin[b]+=5; }
static u8 bal(s8 x,s8 y){
  u8 up,dn;
  switch(g[y][x]){ case '$': return B_MONEDA; case '#': return B_LADRILLO; case 'H': return B_ESCALERA; case '-': return B_CUERDA; case 'D': return haskey?B_PUERTAA:B_PUERTAC;
    case 'k': return B_LLAVE; case 'a': return B_CARTEL0; case 'b': return B_CARTEL1; case 'c': return B_CARTEL2; case 'p': return B_POSTE; case '^': return B_PINCHOS; case 'r': return B_ROCA;
    case '=': up=y>0&&g[y-1][x]=='='; dn=y<GH-1&&g[y+1][x]=='='; return up?(dn?B_COLM:B_COLB):(dn?B_COLA:B_COL1); }
  return B_NADA;
}
static void casilla(u8 x,u8 y){ px=x*3; py=lin[y*12]; cs=(u16)(BALD+bal(x,y)*33); baldosa(); }
static void cambia(u8 x,u8 y){ casilla(x,y); anota(0,px,py,3,11); anota(1,px,py,3,11); }   /* se vera al reponer el fondo en cada pantalla */
/* ---------- letras ---------- */
static void txt(u8 c,u8 y,const char*s,u8 t){ lx=c; ly=y; lt=t; for(;*s;s++){ letra(*s); lx+=2; } }
static u8 largo(const char*s){ u8 n=0; while(*s++) n++; return n; }
static void centro(u8 y,const char*s,u8 t){ txt(42-largo(s),y,s,t); }
static void num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; u8 i,c; for(i=5-d;i<5;i++){ c='0'; while(n>=pw[i]){ n-=pw[i]; c++; } *o++=c; } *o=0; }
static const u8 ORO[5]={T_BLA,T_BLA,T_AMA,T_AMA,T_NAR}, FUEGO[5]={T_AMA,T_NAR,T_NAR,T_ROJ,T_ROJ}, VERDE[5]={T_BLA,T_VER,T_VER,T_VER,T_VER}, SOMBRA[5]={T_ROJ,T_ROJ,T_ROJ,T_ROJ,T_ROJ};
static void trazo(u8 c,u8 y,const char*s,u8 w,u8 h,const u8*t){                /* cada punto de la letra, w bytes por h lineas */
  u8 r,i; u16 b; for(;*s;s++,c+=4*w){ if(*s==' ') continue; b=FUENTE[*s-32]<<1; for(r=0;r<5;r++) for(i=0;i<3;i++){ if(b&0x8000) caja(c+i*w,y+r*h,w,h,t[r]); b<<=1; } }
}
static void grande(u8 y,const char*s,u8 w,u8 h,const u8*t){ u8 c=42-((largo(s)*4-1)*w>>1); if(w>1) trazo(c+1,y+2,s,w,h,SOMBRA); trazo(c,y,s,w,h,t); }
static void marco(u8 y,u8 h,u8 c){ u8 w=84-2*c; caja(c,y,w,h,T_NEG); caja(c,y,w,2,T_ROJ); caja(c,y+h-2,w,2,T_ROJ); caja(c,y,1,h,T_ROJ); caja(c+w-1,y,1,h,T_ROJ); }
static void barra(void){ u8 i; if(boss&&state==0) for(i=0;i<10;i++) caja(19+i*6,183,5,8,i<bhp?(bphase==1?T_BLA:bphase==2?T_AMA:T_ROJ):T_NEG); }   /* vida del Shogun */
static void marcador(void){
  char t[8]; u8 v; lh=2;
  if(hud&2){ caja(0,165,84,27,T_NEG); caja(0,166,84,1,T_BLA); caja(0,167,84,1,T_ROJ); txt(1,170,"PUNTOS",T_BLA); txt(26,170,"MONEDAS",T_BLA); txt(47,170,"VIDAS",T_BLA); txt(64,170,"NIVEL",T_BLA); }
  hud=0;
  num(t,score,5); txt(14,170,t,T_AMA); num(t,coins,2); txt(41,170,t,T_AMA);
  if(cheat) txt(58,170,"++",T_AMA); else { v=lives<0?0:lives; num(t,v,2); txt(59,170,t,T_AMA); }
  if(lvl>=NLEV) txt(75,170,"JEFE",T_AMA); else { num(t,lvl+1,2); txt(76,170,t,T_AMA); }
  barra();
}
static void mensaje(void){
  msg=0; caja(0,182,84,10,T_NEG); lh=2; if(state) return;
  if(boss){ txt(4,182,"SHOGUN",T_BLA); barra(); }
  else if(haskey) centro(182,"LLAVE CONSEGUIDA. VE A LA PUERTA",T_VER); else centro(182,"COGE LA LLAVE PARA ABRIR LA PUERTA",T_AMA);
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
static void poneFondo(void){ u8 x,y; for(y=0;y<GH;y++) for(x=0;x<GW;x++) if(!boss||y==GH-1&&x>2) casilla(x,y); }
static void load(u8 full){
  s8 x,y; u8 c; En*e; const Sitio*s;
  boss=lvl>=NLEV; bshow=0; nen=0; haskey=boss; vacia();
  if(boss){
    for(y=0;y<GH;y++) for(x=0;x<32;x++) g[y][x]=(x<3||x>=GW)?'x':' ';
    for(x=3;x<GW;x++) g[GH-1][x]='#';
    p.x=p.sx=5; p.y=p.sy=13; bphase=1; bhp=10; bkind=0; bossReset(); state=3; wc=0;
  } else {
    s=&NIVEL[lvl]; cs=s->d; cb=s->b; cd=(u16)g; deslz();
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
    for(j=0,e=en;j<nen;j++,e++) if(!e->dead&&e->x==cx&&e->y==cy){ e->dead=1; saleHumo(e->x*3,lin[e->y*12]); SUENA(S_NINJA); score+=200; hud|=1; b->on=0; break; }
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
static void quietos(void);
static void truco(u8 b,char c){ static const char q[7]="QWERTY"; static u8 n; if(!b||cheat) return; if(c==q[n]){ if(++n==6){ cheat=1; n=0; hud|=1; } } else n=c=='Q'; }
static void teclas(void){
  static u8 a5,a6,a7,a8,a4; u8 d,j=tec[9]; k=0;
  if((tec[4]&4)||(tec[1]&1)||(j&4)) k|=2; if((tec[3]&8)||(tec[0]&2)||(j&8)) k|=16;
  if((tec[8]&8)||(tec[0]&1)||(j&1)) k|=4; if((tec[8]&32)||(tec[0]&4)||(j&2)) k|=128;
  if((tec[5]&128)||(j&0x30)) k|=64; if((tec[2]&4)||(tec[0]&64)) k|=1; if(tec[8]&4) k|=8;
  d=tec[8]&~a8; a8=tec[8]; truco(d&8,'Q'); d=tec[7]&~a7; a7=tec[7]; truco(d&8,'W'); truco(d&4,'E'); d=tec[6]&~a6; a6=tec[6]; truco(d&4,'R'); truco(d&8,'T'); d=tec[5]&~a5; a5=tec[5]; truco(d&8,'Y');
  d=tec[4]&~a4; a4=tec[4]; if(d&64) cambioM=1;
#ifdef AUTO
  { static u16 q; static u8 n,v; if(!q) q=AUTO; if(!n){ q^=q<<7; q^=q>>9; q^=q<<8; v=(q&7)<4?16:(q&7)<6?2:0; if((q&0x70)<0x30) v|=4; if((q&0x700)<0x100) v|=128; if(q&0x800) v|=64; n=4+(q>>12); } n--; k=v; if(n&3) k&=~64; if(lives<3) lives=3;
    { static u16 z; if((++z&511)==0&&!boss&&state==0){ p.x=doorx; p.y=doory; quietos(); haskey=1; } } }
#endif
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; pontema(0); suenaTema(temaDe()); } }
/* ---------- dibujo ---------- */
static u8 resto(void){ return ec<3?2:ec<6?1:0; }                          /* bytes que le faltan al ninja para llegar a su casilla */
static void sprite(u8 n,s8 c,u8 y,u8 w){ if(c<0) c=0; if(c+w>84) c=84-w; px=c; py=y; pon(n); }
static void pintaJugador(void){
  u8 n,c=cell(p.x,p.y),y; s8 q=p.x*3-1,h; u8 mitad=fc<2;
  if(p.prone) n=D_P_TUMBA;
  else if(p.my&&p.my<0&&c!='H'&&p.ja==0) n=D_P_SALTA;
  else if(c=='-') n=((p.x^p.y)&1)?D_P_CUERDA1:D_P_CUERDA2;
  else if(c=='H'&&!(solid(p.x,p.y+1)&&(p.mx||!p.my))) n=((p.y<<1)+mitad+p.x)&1?D_P_TREPA1:D_P_TREPA2;
  else if(p.air||(!p.mx&&p.my>0)) n=D_P_SALTA;
  else if(p.swing) n=D_P_TIRA;
  else if(p.mx) n=mitad?((p.x&1)?D_P_ANDA1:D_P_ANDA2):D_P_PIE;
  else n=D_P_PIE;
  if(p.face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) n++;
  y=p.y*12; h=p.air?JY[p.air]:0;
  if(mitad){ q-=p.mx; if(p.my>0) y-=6; else if(p.my<0) y+=6; h=(h+(p.ja?JY[p.ja]:0))>>1; }
  sprite(n,q,lin[y+h],5);
}
static void pinta(void){
  u8 i,n,d,y; s8 c; En*e; Bu*b; BP*q; u16 t; s16 bx;
  cuadro++; usa(buf); borra(); lis=lis0;
  if(state==0){
    if(boss&&bshow){
      n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0; if(bst?btx<bx0+1:p.x<bx0) d=1; else d=0;
      i=(bflash&&(bflash&4))||(bst==1&&(bt1&4));                       /* parpadeo en blanco: solo cambian sus tres tintas */
      pal=TFASE[bphase-1]; tinta(7,i?TBLANCO:pal[7]); tinta(8,i?TBLANCO:pal[8]); tinta(15,i?TBLANCO:pal[15]); if(bflash>=28) for(i=11;i<15;i++) tinta(i,pal[i]);
      sprite(D_S0+(n<<1)+d,bx0*3,lin[btop()],9);
    }
    for(i=0,e=en;i<nen;i++,e++) if(!e->dead){
      d=resto(); c=e->x*3-1; y=e->y*12; if(e->mx>0) c-=d; else if(e->mx<0) c+=d; else if(e->my) y-=d<<2;
      n=e->mx?(d==2?1:d?0:(e->paso&1)?2:0):0; sprite(D_E0_N0+e->hat*6+(n<<1)+(e->face<0),c,lin[y],5);
    }
    pintaJugador();
    for(i=0;i<4;i++){ b=&eb[i]; if(b->on){ bx=b->xf>>2; sprite((bx&4)?D_O_MAL0:D_O_MAL1,col8[bx],lin[b->y]-2,2); } b=&pb[i]; if(b->on){ bx=b->xf>>2; sprite((bx&4)?D_O_EST0:D_O_EST1,col8[bx],lin[b->y]-2,2); }
      q=&bp[i]; if(boss&&q->on){ bx=q->xf>>2; if(q->kind) sprite(D_O_BOLA,col8[bx],135,2); else sprite(D_O_OLA,col8[bx],149,4); }
      if(humo[i].t){ sprite(--humo[i].t>2?D_O_HUMO0:D_O_HUMO1,humo[i].x-1,humo[i].y,5); } }
  }
  lfin[buf]=lis;
  if(hud) marcador(); if(msg) mensaje();
#ifdef SIMULA
  tics+=2;
#else
  t=tics; while(t==tics); while((u16)(tics-ult)<2);
#endif
  crtc12(buf?0x30:0x20); usa(buf^1);
}
static void entrada(void){                                                /* prepara la pantalla del nivel, a oscuras */
  char t[10];
  apaga(); baja=2;
  if(boss) pantalla(&P_ARENA); else limpialistas();
  poneFondo(); ph=0x80; aplica(); ph=0xC0; aplica(); limpialistas(); hud=3; msg=1;
  if(state==3){ marco(52,68,22); grande(60,"FINAL",2,5,ORO); lh=2; centro(92,"EL SHOGUN",T_CEL); centro(105,"PREPARATE",T_BLA); SUENA(S_GONG); }
  marcador(); mensaje(); suenaTema(temaDe()); tintas(boss?TFASE[0]:TINTAS[lvl<8?0:lvl-7]); ult=tics; (void)t;
}
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  char t[14]; u8 i; const char*s="PUNTOS ";
  usa(buf); borra(); usa(buf^1); borra(); limpialistas(); usa(buf^1);
  for(i=0;i<7;i++) t[i]=s[i]; num(t+7,score,5);
  if(state==1){ marco(58,48,10); grande(66,"NIVEL SUPERADO",1,4,VERDE); lh=2; centro(92,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",T_BLA); }
  else if(state==2){ marco(48,68,10); grande(56,"FIN DE PARTIDA",1,4,FUEGO); lh=2; centro(82,t,T_AMA); centro(98,"ENTER O DISPARO: OTRA PARTIDA",T_VER); baja=0; suenaTema(8); }
  else {
    for(i=0;i<25;i++){ t[0]=0; ult=tics; for(;(u16)(tics-ult)<4;){
#ifdef SIMULA
      tics+=2;
#endif
    } borde(i&1?TBLANCO:0x0C); }
    borde(NEGRO); num(t+7,score,5); t[0]='P'; apaga(); pantalla(&P_FIN); marco(118,72,8); grande(124,"VICTORIA",2,4,ORO); lh=2; centro(148,"EL SHOGUN HA CAIDO",T_BLA); centro(161,t,T_AMA); centro(175,"PULSA DISPARO",T_NAR);
    hud=msg=0; baja=0; suenaTema(7); tintas(TFIN);
  }
  if(state!=4){ marcador(); mensaje(); } ult=tics;
}
/* ---------- menu y bucle ---------- */
static const char*const CON[]={"1CONTROLES","","2JOYSTICK, CURSORES O TECLAS","","3Q: SALTAR Y SUBIR","3A: AGACHARSE Y BAJAR","3O - P: IZQUIERDA Y DERECHA","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4ESC: MANTENLO PARA SALIR","","1PULSA DISPARO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2COGE LA LLAVE Y VE A LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","4CON 50 MONEDAS GANAS UNA VIDA","","1PULSA DISPARO",0};
static void hoja(const char*const*s){ u8 y=22; static const u8 C[4]={T_AMA,T_CEL,T_BLA,T_ROJ}; marco(14,164,8); lh=2; for(;*s;s++,y+=12) if(**s) centro(y,*s+1,C[**s-'1']); }
static void menu(void){
  static const char*const OP[4]={"JUGAR","CONTROLES","COMO SE JUEGA",0};
  u8 op=0,v=255,t,i,que=1,hojas=0;
  enMenu=1; state=0; baja=0; apaga(); pantalla(&P_MENU); suenaTema(1);
  for(;;){
    teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~v; v=t;
    if(hojas){ if(i){ hojas=0; ph=0x80; aplica(); ph=0xC0; aplica(); que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(op+((i&1)?3:1))&3; que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); if(!op) break; if(op==3){ cambioM=1; miraM(); que=1; } else { hojas=op; ph=0x80; aplica(); ph=0xC0; aplica(); hoja(op==1?CON:AYU); } }
    if(que){ que=0; if(!hojas){ marco(128,58,22); lh=2; for(i=0;i<4;i++){ caja(24,133+i*13,36,10,T_NEG); if(i==op){ caja(24,135+i*13,4,6,T_ROJ); caja(56,135+i*13,4,6,T_ROJ); } centro(133+i*13,i==3?(musica?"MUSICA: SI":"MUSICA: NO"):OP[i],i==op?T_AMA:T_BLA); } } tintas(TMENU); }
#ifdef SIMULA
    tics+=2;
#else
    { u16 a=tics; while((u16)(tics-a)<2); }
#endif
  }
  enMenu=0; escc=0; pk=k=65;
}
static void inicia(void){
  u8 i; u16 a;
  borde(NEGRO); apaga();
  for(i=0;i<192;i++){ a=0x8000+(u16)(i>>3)*84+(u16)(i&7)*0x800; tr0[i]=a; tr1[i]=a|0x4000; }
  for(i=0;i<GH*12;i++){ rowof[i]=i/12; lin[i]=(u16)i*11/12; } for(;i<GH*12+12;i++) lin[i]=165;
  for(a=0;a<232;a++) col8[a]=a*3>>3;
  rs=0xACE1; musica=1; buf=0; limpialistas(); crtc12(0x30);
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
  { static const u8 R[]={1,42,2,47,3,0x8E,6,24}; u8 i; for(i=0;i<8;i+=2){ crtcreg(R[i],R[i+1]); } }   /* pantalla de 84 x 192 bytes */
  inicia();
#ifdef AUTO
  for(;;){ empieza(); while(!vuelta()); }
#endif
  for(;;){ menu(); empieza(); while(!vuelta()); }
}
