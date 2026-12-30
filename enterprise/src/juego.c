/* El Roningasa Ronin, Enterprise 128. La logica es la del QL (../../src/juego/game.c), paso a paso y con sus mismas coordenadas
   (casillas de 8 x 12, 50 pasos por segundo). Se dibuja hasta 50 veces por segundo, con casillas de 6 x 11 y movimiento punto a punto.
   Cada linea de la pantalla lleva sus propios 8 colores: de ahi salen los cielos y los tonos de cada piso. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#include "datos.h"
/* ---------- motor.s ---------- */
#ifndef PC
extern const u8 BALD[],DIB[],fina[]; extern const u16 NIVEL[19]; extern const u8 TRUENO[]; extern u8 TSP[]; extern volatile u8 pide; extern volatile u16 tics; extern volatile u8 tec[10],mando,tema,baja;
#define P8(a) ((u8*)(a))
#define DIR(p) ((u16)(p))
#define CEDE
#endif
extern u8 px,py,rv,lt,pans,sombr,sombi,sombd,tabla; extern const u8 segs,segf; extern u16 cs,cd,cl,lis,lis0,lis1,tr0[165];
void sonido(u8 n); void pontema(u8 n); void pon(u8 n); void borra(void); void baldosa(void); void copia(void); void relle(void); void deslz(void); void letra(u8 c);
void bias(u8 v); void borde(u8 c); void pag2(u8 s); void pag3(u8 s);
#define GW 28
#define GH 15
#define NPB 4
#define NLEV 19
#define PANT 0x8000
#define FONDO 0xC000
#define GRANDE 13860                                                        /* bytes de una pantalla; detras, en la primera, el marcador */
#define SUENAX(n,x) do{ pans=3+((u8)(x)>>2); sonido(n); }while(0)
#define SUENA(n) SUENAX(n,p.x)
/* ---------- estado ---------- */
typedef struct{ s8 x,y,sx,sy,face; u8 air,jl,prone,swing,moving; s8 mx,my; u8 ja; } Pl;      /* mx,my,ja: solo para dibujar suave */
typedef struct{ s8 x,y,sx,sy,face,dir; u8 cd,dead,hat; s8 mx,my; u8 paso; } En;
typedef struct{ s16 xf; u8 y; s8 d; u8 on; } Bu;
typedef struct{ s16 xf; s8 d; u8 on,kind; } BP;
static u8 g[GH][32]; static u8 rowof[GH*12+4], lin[GH*12+12];
static Pl p; static En en[8]; static u8 nen; static Bu pb[NPB],eb[4]; static BP bp[4];
static u8 state,coins,haskey,hud,msg,fireq,lvl,cheat; static s8 lives; static u16 score,rs,coinstot;
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow; static s8 bhp,bdir,bx0,btx,bmx;
static u8 doorx,doory,fc,ec,wc,escc,pk,nuevo,enMenu,musica,cambioM,k,fin,cuadro;
static const s8 JY[5]={0,-3,-7,-8,-5}, JT[9]={0,6,11,15,16,15,11,6,0};
typedef struct{ u8 x,y,t; } Humo; static Humo humo[4];                    /* nubecillas: solo adorno */
static u8 buf; static u16 lfin[2],ult; static u8 lista[2][240];
/* ---------- las lineas del Nick: 16 bytes por linea; una tabla por pantalla, en el segmento FE ---------- */
static u8 pl[8], cie[165], tono[GH], bar, bcie, rayo;
static u16 tab(u8 b,u8 y){ return (b?FONDO+LPTB:FONDO+LPTA)+((u16)y<<4); }
static void linea(u16 t,u8 modo,u16 dir){ u8 i; u8*q=P8(t); q[0]=255; q[1]=modo; q[2]=11; q[3]=53; q[4]=dir; q[5]=dir>>8; q[6]=q[7]=0; for(i=0;i<8;i++) q[8+i]=pl[i]; }
#define M16 0x52
#define M4 0x32
#define EN(b) ((b)?0x4000:0)                                                 /* donde ve el Nick cada pantalla */
static void espera(void){ while(pide) CEDE; }
static void muestra(u8 b){ tabla=(b?LPTB:LPTA)>>4; pide=1; }
static void apaga(void){ espera(); tabla=0; pide=1; espera(); bias(BIAS); borde(0); }
static void hlin(u8 y,u8 a,u8 b,u8 c,u8 d){ u8 r=y>0&&y<31?y-1:0; pl[0]=a; pl[1]=b; pl[2]=c; pl[3]=d; linea(tab(0,165+y),M4,GRANDE+(u16)r*84); linea(tab(1,165+y),M4,GRANDE+(u16)r*84); }
static const u8 GBLA[8]={C_BLANCO,C_BLANCO,C_BLANCO,C_BLANCO,C_CLARO,C_CLARO,C_GRIS,C_GRIS}, GORO[8]={C_CREMA,C_AMARI,C_AMARI,C_AMARI,C_ORO,C_ORO,C_NARAN,C_NARAN}, GVER[8]={C_CREMA,C_VERDE,C_VERDE,C_VERDE,C_VERDE,C_VERDE2,C_VERDE2,C_VERDE2}, GROJ[8]={C_CREMA,C_NARAN,C_NARAN,C_NARAN,C_ROJO,C_ROJO,C_ROJO,C_ROJO}, GCEL[8]={C_BLANCO,C_CELES,C_CELES,C_CELES,C_CELES,C_AZUL,C_AZUL,C_AZUL};
static const u8 NAVY[8]={C_NAVY,C_NAVY,C_NAVY,C_NAVY,C_NAVY2,C_NAVY,C_NAVY2,C_NAVY2};
static void marco(void){                                                     /* las 32 lineas del marcador y la cola, en las dos tablas */
  u8 y,i,b; pag3(0xFE); for(i=0;i<4;i++) pl[4+i]=0;
  for(y=0;y<32;y++) if(y==0||y==31) hlin(y,C_ROJO,0,0,0); else if(y==1||y==30) hlin(y,C_SANGRE,0,0,0); else { i=y<16?y-6:y-19; if(i>7) i=7; hlin(y,NAVY[y>>2],GBLA[i],GORO[i],GVER[i]); }
  for(b=0;b<2;b++) for(i=0;i<96;i++) P8(tab(b,197))[i]=COLA[i];
  pag3(segf);
}
static void colorhud(u8 y,u8 i,const u8*c){ u8 n; pag3(0xFE); for(n=0;n<8;n++){ P8(tab(0,165+y+n))[8+i]=c[n]; P8(tab(1,165+y+n))[8+i]=c[n]; } pag3(segf); }
static void leecielo(const Sitio*s){ u8 i; pag3(s->s); for(i=0;i<165;i++) cie[i]=P8(s->d)[i]; pag3(segf); }
static void ponpl(u8 y){                                                     /* los 8 colores de la linea y del juego */
  const u8*t; pl[0]=cie[y]; pl[1]=C_BLANCO; pl[2]=C_AMARI; pl[3]=C_NARAN; pl[4]=C_PIEL;
  t=boss&&y<154?FASE[bphase-1]:SUELO[tono[y/11]]; pl[5]=t[0]; pl[6]=t[1]; pl[7]=t[2];
}
static void lineas(void){ u8 y; pag3(0xFE); for(y=0;y<165;y++){ ponpl(y); linea(tab(0,y),M16,tr0[y]-PANT); linea(tab(1,y),M16,tr0[y]-PANT+0x4000); } pag3(segf); }
static void barre(void){                                                     /* cambio de cielo en el combate: 15 lineas por imagen, de arriba abajo */
  u8 n,i,y; u8*q; if(bar>=165) return;
  for(n=0;n<15&&bar<165;n++,bar++){ y=bar; pag3(CIELOA[bcie].s); cie[y]=P8(CIELOA[bcie].d)[y]; pag3(0xFE); ponpl(y); q=P8(tab(0,y)); q[8]=pl[0]; for(i=13;i<16;i++) q[i]=pl[i-8]; q=P8(tab(1,y)); q[8]=pl[0]; for(i=13;i<16;i++) q[i]=pl[i-8]; }
  pag3(segf);
}
static void brillo(u8 si){                                                  /* relampago lejano: se aclara un poco el cielo que asoma tras las montanas */
  u8 i,c; pag3(0xFE); for(i=0;i<NTRUENO;i++){ c=si?TRUENO[i]:cie[(u8)(YTRUENO+i)]; P8(tab(0,YTRUENO+i))[8]=c; P8(tab(1,YTRUENO+i))[8]=c; } pag3(segf);
}
/* ---------- memoria y letras ---------- */
static void saca(const Sitio*s,u16 d){ pag3(s->s); cs=s->d; cd=d; deslz(); pag3(segf); }
static void mueve(u16 a,u16 b){ cs=a; cd=b; cl=GRANDE; copia(); }              /* pantalla <-> fondo */
static void llena(u16 d,u16 n,u8 v){ cd=d; cl=n; rv=v; relle(); }
static void usa(u8 b){ buf=b; pag2(0xFC+b); lis0=DIR(lista[b]); lis1=lfin[b]; }
static void limpialistas(void){ lfin[0]=DIR(lista[0]); lfin[1]=DIR(lista[1]); }
static void anota(u8 b,u16 d){ u8*q=P8(lfin[b]); q[0]=d; q[1]=d>>8; q[2]=3; q[3]=11; lfin[b]+=4; }
#define BLA_ 0xF0
#define ORO_ 0x0F
#define VER_ 0xFF
static u8 largo(const char*s){ u8 n=0; while(*s++) n++; return n; }
static void txt(u16 d,const char*s,u8 t){ cd=d; lt=t; while(*s) letra(*s++); }
static void centro(u8 y,const char*s,u8 t){ txt(PANT+(u16)y*84+42-largo(s),s,t); }
static void num(char*o,u16 n,u8 d){ static const u16 pw[5]={10000,1000,100,10,1}; u8 i,c; for(i=5-d;i<5;i++){ c='0'; while(n>=pw[i]){ n-=pw[i]; c++; } *o++=c; } *o=0; }
static void grande(u8 y,const char*s,u8 t){                                   /* al doble de ancho y el triple de alto */
  u16 d=PANT+(u16)y*84+42-2*largo(s); u8 r,i,j,b,v; const u8*f; u8*q;
  for(;*s;s++,d+=4){ f=fina+((u16)(*s-32)<<3); q=P8(d); for(r=0;r<7;r++){ b=*f++; for(i=0;i<4;i++,b<<=2){ v=((b&0x80)?0xCC:0)|((b&0x40)?0x33:0); v&=t; for(j=0;j<3;j++) q[(u16)j*84+i]=v; } q+=252; } }
}
static void banda(u8 b,u8 y,u8 h,u8 y1,const u8*g1,u8 y2,const u8*g2,u8 y3,const u8*g3){ /* lineas finas en medio de la pantalla b, sacadas de la otra. y1: letra grande; y2, y3: normales */
  u8 i,n; pag3(0xFE); for(i=4;i<8;i++) pl[i]=0;
  for(i=0;i<h;i++){ n=y+i; pl[0]=i==0||i==h-1?C_ROJO:i==1||i==h-2?C_SANGRE:i==3||i==h-4?C_NAVY2:C_NAVY; pl[1]=pl[2]=pl[3]=C_BLANCO; if(n>=y1&&n<y1+21) pl[1]=g1[(u8)(n-y1)*3>>3]; if(n>=y2&&n<y2+8) pl[1]=g2[n-y2]; if(n>=y3&&n<y3+8) pl[1]=g3[n-y3]; linea(tab(b,n),M4,EN(b^1)+(u16)n*84); }
  pag3(segf);
}
/* ---------- fondo ---------- */
static u8 bal(s8 x,s8 y){
  u8 up,dn;
  switch(g[y][x]){ case '$': return B_MONEDA; case '#': return B_LADRILLO; case 'H': return B_ESCALERA; case '-': return B_CUERDA; case 'D': return haskey?B_PUERTAA:B_PUERTAC;
    case 'k': return B_LLAVE; case 'a': return B_CARTEL0; case 'b': return B_CARTEL1; case 'c': return B_CARTEL2; case 'p': return B_POSTE; case '^': return B_PINCHOS; case 'r': return B_ROCA;
    case '=': up=y>0&&g[y-1][x]=='='; dn=y<GH-1&&g[y+1][x]=='='; return up?(dn?B_COLM:B_COLB):(dn?B_COLA:B_COL1); }
  if(!boss&&g[y][x]==' '&&y==doory&&x+1==doorx) return haskey?B_PUERTAAI:B_PUERTACI;
  return B_NADA;
}
static struct{ u8 x,y,d[33]; } gu[18]; static u8 ngu;                          /* el paisaje que tapan monedas y llave, para cuando se cojan */
static void trozo(u16 a,u8*d,u8 lee){ u8 i,j; u8*q=P8(a); for(j=0;j<11;j++,q+=81) for(i=0;i<3;i++,q++,d++) if(lee) *d=*q; else *q=*d; }
static u16 sitio(u8 x,u8 y){ return tr0[lin[y*12]]+x*3; }
static void casilla(u8 x,u8 y){ u8 b=bal(x,y); if(b==B_NADA) return; cs=DIR(BALD)+(u16)b*33; cd=sitio(x,y)+FONDO-PANT; baldosa(); }
static void cambia(u8 x,u8 y){ u8 i; u16 a=sitio(x,y); for(i=0;i<ngu;i++) if(gu[i].x==x&&gu[i].y==y) trozo(a+FONDO-PANT,gu[i].d,0); casilla(x,y); anota(0,a); anota(1,a); }   /* se vera al reponer el fondo en cada pantalla */
static void poneFondo(void){
  u8 x,y,n,t; ngu=0;
  for(y=0;y<GH;y++) for(x=0;x<GW;x++){ if(boss&&(y<GH-1||x<3)) continue; if((g[y][x]=='$'||g[y][x]=='k')&&ngu<18){ gu[ngu].x=x; gu[ngu].y=y; trozo(sitio(x,y)+FONDO-PANT,gu[ngu].d,1); ngu++; } casilla(x,y); }
  for(t=lvl,y=GH;y--;){ n=0; for(x=0;x<GW;x++) if(g[y][x]=='#') n++; if(n>7&&y<GH-1) t+=3; tono[y]=t&(NSUELO-1); }     /* cada piso, sus tonos */
}
/* ---------- marcador ---------- */
#define HU(y,c) (PANT+GRANDE+(u16)(y)*84+1+2*(c))
static void barra(void){ u8 i,j; for(i=0;i<10;i++) for(j=0;j<8;j++) llena(HU(18+j,10)+i*6,5,(s8)i<bhp?0xFF:(j==0||j==7)?0xF0:0); }   /* vida del Shogun */
static void marcador(void){
  char t[8]; u8 v; pag2(0xFC);
  if(hud&2){ llena(PANT+GRANDE,2520,0); txt(HU(5,0),"PUNTOS",BLA_); txt(HU(5,13),"MONEDAS",BLA_); txt(HU(5,24),"VIDAS",BLA_); txt(HU(5,33),lvl>=NLEV?" EL JEFE":"NIVEL",lvl>=NLEV?ORO_:BLA_); }
  hud=0;
  num(t,score,5); txt(HU(5,7),t,ORO_); num(t,coins,2); txt(HU(5,21),t,ORO_);
  if(cheat) txt(HU(5,30),"++",ORO_); else { v=lives<0?0:lives; num(t,v,2); txt(HU(5,30),t,ORO_); }
  if(lvl<NLEV){ num(t,lvl+1,2); txt(HU(5,39),t,ORO_); }
  pag2(0xFC+buf);
}
static void mensaje(void){
  const char*s; msg=0; pag2(0xFC); llena(HU(18,0)-1,84*8,0);
  if(!state){
    if(boss){ colorhud(19,3,bphase==1?GCEL:bphase==2?GORO:GROJ); txt(HU(18,1),"SHOGUN",BLA_); barra(); }
    else { colorhud(19,3,GVER); s=haskey?"LLAVE CONSEGUIDA. VE A LA PUERTA":"COGE LA LLAVE PARA ABRIR LA PUERTA"; txt(HU(18,20)-largo(s),s,haskey?VER_:ORO_); } }
  pag2(0xFC+buf);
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
static void quietos(void){ u8 i; bmx=0; p.mx=p.my=0; p.ja=0; for(i=0;i<8;i++) en[i].mx=en[i].my=0; }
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
    cs=NIVEL[lvl]; cd=DIR(g); deslz();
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
  bhp--; SUENAX(S_GOLPE,bx0); score+=300; hud|=1; msg=1; bflash=30;
  if(bhp<=0){ score+=5000; SUENA(S_CAE); state=4; nuevo=1; wc=0; return; }
  np=(bhp>=6)?1:((bhp>=3)?2:3);
  if(np!=bphase){ bphase=np; bst=0; batk=60; bq=0; for(i=0;i<4;i++) bp[i].on=0; SUENA(S_FASE); }
  else if(bphase==3){ bst=0; batk=60; }
}
static void bossFire(u8 kind){
  u8 i; BP*b;
  for(i=0,b=bp;i<4;i++,b++) if(!b->on){ b->kind=kind; b->d=(p.x<bx0)?-1:1; b->xf=((b->d<0)?((bx0<<3)-6):((bx0<<3)+24))<<2; b->on=1; SUENAX(S_OLA,bx0); return; }
}
static u8 choca(s8 nx){ return nx<=p.x+1&&nx+2>=p.x; }
static void bossTick(void){
  s8 nx,tgt; u8 r;
  if(bflash) bflash--; if(bst==1||bst==3) bmx=0;
  if(bjt){ if(++bjf>=4){ bjf=0; if(++bjt>=9) bjt=0; } }
  if(bst==0){
    if(++bmvc>=(bphase==1?6:4)){ bmvc=0; nx=bx0+bdir;
      if(nx<3||nx>25||choca(nx)){ bdir=-bdir; nx=bx0+bdir; }
      bmx=0; if(nx>=3&&nx<=25&&!choca(nx)){ bx0=nx; bwalk^=1; bmx=bdir; } }
    if(bphase<3){
      if(batk) batk--;
      if(!batk&&!bjt){
        if(bphase==1){ bossFire(bkind); bkind^=1; batk=80; }
        else { r=rnd()&3; if(r<2) bossFire(r); else { bossFire(r-2); bq=((r-2)^1)+1; bqt=16; } batk=50; } }
      if(bq){ if(bqt) bqt--; else { bossFire(bq-1); bq=0; } }
      if(!bjt&&(rnd()&255)<(bphase==1?2:4)){ bjt=1; bjf=0; }
    } else { if(batk) batk--; else { bst=1; bt1=40; btx=p.x; SUENA(S_AVISO); } }
  } else if(bst==1){ if(--bt1==0){ bst=2; bmvc=0; } }
  else if(bst==2){ if(++bmvc>=2){ bmvc=0; bwalk^=1; tgt=btx-1; if(tgt<3) tgt=3; if(tgt>25) tgt=25; bmx=bx0<tgt?1:bx0>tgt?-1:0;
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
  else if(c=='k'){ g[p.y][p.x]=' '; cambia(p.x,p.y); haskey=1; SUENA(S_LLAVE); cambia(doorx,doory); if(g[doory][doorx-1]==' ') cambia(doorx-1,doory); hud|=1; msg=1; }
  if(state==0&&haskey&&c=='D'){ state=1; wc=0; SUENA(S_NIVEL); score+=500; hud|=1; msg=nuevo=1; }
  hit();
}
static void enemyTick(void){
  u8 i,j,clear; s8 dr,c,nx; En*e; Bu*b;
  for(i=0,e=en;i<nen;i++,e++){ if(e->dead) continue; e->mx=e->my=0; e->paso++;
    if(e->cd) e->cd--;
    else if(e->y==p.y){ dr=(p.x>e->x)?1:((p.x<e->x)?-1:0); clear=dr!=0;
      for(c=e->x+dr;clear&&c!=p.x;c+=dr) if(solid(c,e->y)) clear=0;
      if(clear) for(j=0,b=eb;j<4;j++,b++) if(!b->on){ e->face=dr; b->xf=((e->x<<3)+(dr>0?7:0))<<2; b->y=e->y*12+5; b->d=dr; b->on=1; e->cd=12+(rnd()&7); SUENAX(S_BALA,e->x); break; } }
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
    for(j=0,e=en;j<nen;j++,e++) if(!e->dead&&e->x==cx&&e->y==cy){ e->dead=1; saleHumo(e->x*6-2,lin[e->y*12]); SUENAX(S_NINJA,e->x); score+=200; hud|=1; b->on=0; break; }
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
static void teclas(void){                                                   /* el joystick del teclado son los cursores */
  static u8 a2,a8; u8 d,j=mando,t7=tec[7]; k=0;
  if((tec[9]&4)||(t7&32)||(j&8)) k|=2; if((tec[9]&16)||(t7&4)||(j&16)) k|=16;
  if((tec[2]&2)||(t7&8)||(j&2)) k|=4; if((tec[1]&64)||(t7&2)||(j&4)) k|=128;
  if((tec[8]&64)||(j&1)) k|=64; if(t7&64) k|=1; if(tec[3]&128) k|=8;
  d=tec[2]&~a2; a2=tec[2]; truco(d&2,'Q'); truco(d&64,'W'); truco(d&32,'E'); truco(d&8,'R'); truco(d&16,'T'); truco(d&4,'Y');
  d=tec[8]&~a8; a8=tec[8]; if(d&1) cambioM=1;
#ifdef AUTO
  { static u16 q; static u8 n,v; if(!q) q=AUTO; if(!n){ q^=q<<7; q^=q>>9; q^=q<<8; v=(q&7)<4?16:(q&7)<6?2:0; if((q&0x70)<0x30) v|=4; if((q&0x700)<0x100) v|=128; if(q&0x800) v|=64; n=4+(q>>12); } n--; k=v; if(n&3) k&=~64; if(lives<3) lives=3;
    { static u16 z; if((++z&511)==0&&!boss&&state==0){ p.x=doorx; p.y=doory; quietos(); haskey=1; } } }
#endif
}
static void miraM(void){ if(cambioM){ cambioM=0; musica=!musica; pontema(0); suenaTema(temaDe()); } }
/* ---------- los dibujos, compilados a codigo al arrancar (esto se ejecuta en la primera pantalla y luego se pisa): a derecha e izquierda, y en punto par e impar ---------- */
static const u8 EX[16]={0,0x80,8,0x88,0x20,0xA0,0x28,0xA8,2,0x82,0x0A,0x8A,0x22,0xA2,0x2A,0xAA};      /* tinta -> punto izquierdo */
static u8 vf[20];
static void fila(const u8*d,u8 w,u8 inv,u8 cor){                             /* los puntos de una fila, sueltos */
  u8*q=vf+cor; u8 c,n=w>>1; vf[0]=0; vf[w]=vf[w+1]=0;
  if(inv){ q+=w; do{ c=*d++; *--q=c>>4; *--q=c&15; }while(--n); } else do{ c=*d++; *q++=c>>4; *q++=c&15; }while(--n);
}
static u8*op;
static void va(u16 n){ u8*o=op; if(n>>8){ *o++=1; *o++=n; *o++=n>>8; *o++=9; *o++=6; *o++=0; } else if((u8)n<4){ u8 k=n; while(k){ *o++=0x23; k--; } } else { *o++=0x0E; *o++=n; *o++=0x09; } op=o; }
static void compila(void){                                                  /* cada dibujo trae ya contados sus dos bytes mas repetidos en cada version */
  static const u8*d,*d0,*cc,*f; static u8 w,h,cla,inv,cor,W,y,c1,c2,*t; static u16 pos,ren; u8 i,a,b,v,m,at,*o; u16 q;
  d=DIB; t=TSP; pag3(segs); op=P8(FONDO);
  while((w=*d++)){ h=*d++; cla=*d++; cc=d; d0=d=d+8;
    for(inv=0;inv<(cla==3?1:2);inv++) for(cor=0;cor<2;cor++,cc+=2){
      d=d0+(u16)(w>>1)*h;
      if(cor&&(cla==2||(cla==3&&w==10))){ for(i=0;i<4;i++,t++) *t=t[-4]; continue; }               /* el Shogun y el humo, solo en punto par */
      W=w+(cor?2:0); c1=cc[0]; c2=cc[1]; o=op;
      q=(u16)(o-P8(FONDO))+0x4000; *t++=q; *t++=q>>8; *t++=W>>1; *t++=h;
      if(cla==1){ q=DIR(&sombr); *o++=0x3A; *o++=q; *o++=q>>8; *o++=0x5F; *o++=0x16; *o++=c1; q=DIR(&sombi); *o++=0xFD; *o++=0x2A; *o++=q; *o++=q>>8; c2=c1; }
      else { *o++=0x11; *o++=c1; *o++=c2; }
      op=o;
      for(f=d0,pos=ren=0,y=h;y;y--,f+=w>>1,ren+=84){ fila(f,w,inv,cor);
        for(at=i=0;i<W;i+=2,at++){ a=vf[i]; b=vf[i+1]; if(!(a|b)) continue; q=ren+at; va(q-pos); pos=q; o=op;
          v=EX[a]|EX[b]>>1; m=(a?0:0xAA)|(b?0:0x55);
          if(cla==1&&(a==13||b==13)){ if(a==b) *o++=0x73; else { if(m){ *o++=0x7E; *o++=0xE6; *o++=m; } else { *o++=0x3E; *o++=a==13?EX[b]>>1:EX[a]; } *o++=0xFD; *o++=a==13?0xB5:0xB4; *o++=0x77; } }
          else if(m){ *o++=0x7E; *o++=0xE6; *o++=m; *o++=0xF6; *o++=v; *o++=0x77; }
          else if(cla!=1&&v==c1) *o++=0x73; else if(v==c2) *o++=0x72; else { *o++=0x36; *o++=v; }
          op=o; } }
      *op++=0xC9; } }
  pag3(segf);
}
/* ---------- dibujo ---------- */
static const u8 RP[4]={4,3,1,0}, RN[11]={5,5,4,4,3,3,2,2,1,1,0}, HAT[4]={9,13,10,14};     /* puntos que faltan para llegar a la casilla */
static void sprite(u8 n,s16 x,u8 y,u8 w){ if(x<0) x=0; if(x+w>168) x=168-w; px=x; py=y; pon(n); }
static void pintaJugador(void){
  u8 n,c=cell(p.x,p.y); s16 q=p.x*6-2,y=p.y*12; s8 h; u8 f=fc&3,mitad=f<2;
  if(p.prone) n=D_P_TUMBA;
  else if(p.my&&p.my<0&&c!='H'&&p.ja==0) n=D_P_SALTA;
  else if(c=='-') n=((p.x^p.y)&1)?D_P_CUERDA1:D_P_CUERDA2;
  else if(c=='H'&&!(solid(p.x,p.y+1)&&(p.mx||!p.my))) n=((p.y<<1)+mitad+p.x)&1?D_P_TREPA1:D_P_TREPA2;
  else if(p.air||(!p.mx&&p.my>0)) n=D_P_SALTA;
  else if(p.swing) n=D_P_TIRA;
  else if(p.mx) n=mitad?((p.x&1)?D_P_ANDA1:D_P_ANDA2):D_P_PIE;
  else n=D_P_PIE;
  if(p.face<0&&n!=D_P_TREPA1&&n!=D_P_TREPA2) n++;
  if(p.mx>0) q-=RP[f]; else if(p.mx<0) q+=RP[f];
  c=(3-f)*3; if(p.my>0) y-=c; else if(p.my<0) y+=c;
  h=p.air?JY[p.air]:0; c=f+1; h=(h*c+(p.ja?JY[p.ja]:0)*(4-c))/4; y+=h;
  sprite(n,q,lin[(u8)y],10);
}
static void pinta(void){
  u8 i,n,d,y; s16 c; En*e; Bu*b; BP*q; s16 bx;
  cuadro++; espera(); usa(buf); borra(); lis=lis0;
  if(state==0){
    if(boss){ n=bst==1||bst==2?2:bphase-1; if(n!=bcie){ bcie=n; bar=0; } barre(); bias(bflash>27?0x1F:BIAS); }
    if(boss&&bshow&&!(bflash&4)){
      n=bst==3?3:bjt?2:(bst==1||bst==2||bwalk)?1:0; if(bst?btx<bx0+1:p.x<bx0) d=1; else d=0;
      c=bx0*6; i=bst==2?1:bphase==1?5:3; i=bmvc<i?(i-bmvc):0; if(bphase>1||bst==2) i=bst==2?i*3:i+(i>>1); i&=~1; if(bmx>0) c-=i; else if(bmx<0) c+=i;
      sprite(D_S0+(n<<1)+d,c&~1,lin[btop()],18);
    }
    if(!boss&&rayo){ if(!--rayo) rayo=255; if(rayo==9||rayo==4) brillo(1); else if(rayo==6||rayo==1) brillo(0); }
    for(i=0,e=en;i<nen;i++,e++) if(!e->dead){
      d=ec<11?RN[ec]:0; c=e->x*6-2; y=e->y*12; if(e->mx>0) c-=d; else if(e->mx<0) c+=d; else if(e->my) y-=d<<1;
      n=e->mx?(d>3?1:d>1?0:(e->paso&1)?2:0):0; sombi=EX[HAT[e->hat]]; sombd=sombi>>1; sombr=sombi|sombd; sprite(D_E_N0+(n<<1)+(e->face<0),c,lin[y],10);
    }
    pintaJugador();
    for(i=0;i<4;i++){ b=&eb[i]; if(b->on){ bx=b->xf>>2; sprite((bx&4)?D_O_MAL0:D_O_MAL1,bx*3>>2,lin[b->y]-2,4); } b=&pb[i]; if(b->on){ bx=b->xf>>2; sprite((bx&4)?D_O_EST0:D_O_EST1,bx*3>>2,lin[b->y]-2,4); }
      q=&bp[i]; if(boss&&q->on){ bx=q->xf*3>>4; if(q->kind) sprite(D_O_BOLA,bx,135,4); else sprite(D_O_OLA,bx,149,8); }
      if(humo[i].t){ humo[i].t--; sprite(humo[i].t>5?D_O_HUMO0:D_O_HUMO1,humo[i].x,humo[i].y,10); } }
  }
  lfin[buf]=lis;
  if(hud) marcador(); if(msg) mensaje();
  muestra(buf); buf^=1;
}
static void poneYa(void){ limpialistas(); usa(1); mueve(FONDO,PANT); usa(0); mueve(FONDO,PANT); lineas(); }  /* el fondo limpio, en las dos pantallas */
static void entrada(void){                                                /* prepara la pantalla del nivel, a oscuras */
  u8 i; const Sitio*s;
  if(boss&&state==0){ espera(); usa(buf); mueve(FONDO,PANT); lineas(); muestra(buf); espera(); usa(buf^1); mueve(FONDO,PANT); limpialistas(); marcador(); mensaje(); ult=tics; return; }
  apaga(); baja=2; usa(0); i=lvl%NPAIS; rayo=!boss&&i==2?200:0; bcie=0; bar=255;
  s=boss?&DARENA:&PAISAJE[i]; saca(s,PANT); mueve(PANT,FONDO); leecielo(boss?&CIELOA[0]:&CIELO[i]);
  poneFondo(); poneYa(); marco(); hud=3; msg=1;
  if(state==3){ usa(1); llena(PANT+52*84,68*84,0); grande(58,"EL SHOGUN",BLA_); centro(86,"FINAL",BLA_); centro(101,"PREPARATE",BLA_); usa(0); banda(0,52,64,58,GROJ,86,GCEL,101,GBLA); SUENA(S_GONG); }
  marcador(); mensaje(); suenaTema(temaDe()); muestra(0); buf=1; ult=tics;
}
static void ponfoto(const Sitio*s,u8 al,u8 una){                             /* foto arriba, letras finas debajo: la foto en la pantalla 0, las letras en la 1; o todo en la 1 */
  u8 y; apaga(); usa(1); llena(PANT,GRANDE,0); if(!una) usa(0); saca(s,PANT); limpialistas(); pag3(0xFE); for(y=0;y<4;y++) pl[y]=pl[4+y]=0;
  for(y=0;y<197;y++) linea(tab(0,y),y<al?M16:M4,una?0x4000+(u16)(y<165?y:164)*84:y<al?(u16)y*84:0x4000+(u16)(y-al)*84); for(y=0;y<96;y++) P8(tab(0,197))[y]=COLA[y]; pag3(segf); usa(1);
}
static void tinta(u8 y,u8 i,u8 c){ P8(tab(0,y))[8+i]=c; }                    /* con el segmento FE puesto */
static void letras(u8 y,u8 i,const u8*c){ u8 n; for(n=0;n<8;n++) tinta(y+n,i,c[n]); }
static void aviso(void){                                                  /* carteles: nivel superado, fin de partida, victoria */
  char t[14]; u8 i,v=buf^1; const char*s="PUNTOS ";
  espera(); usa(buf);
  for(i=0;i<7;i++) t[i]=s[i]; num(t+7,score,5);
  if(state==1){ llena(PANT+56*84,50*84,0); grande(62,"NIVEL SUPERADO",BLA_); centro(89,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",BLA_); banda(v,56,46,62,GVER,89,GBLA,0,GBLA); }
  else if(state==2){ llena(PANT+48*84,68*84,0); grande(54,"FIN DE PARTIDA",BLA_); centro(81,t,BLA_); centro(96,"ENTER O DISPARO: OTRA PARTIDA",BLA_); banda(v,48,62,54,GROJ,81,GORO,96,GVER); baja=0; suenaTema(8); }
  else {
    bias(BIAS); for(i=0;i<25;i++){ ult=tics; while((u16)(tics-ult)<4) CEDE; borde(i&1?C_AMARI:C_ROJO); }
    borde(0); ponfoto(&DFIN,ALFIN,0); grande(8,"VICTORIA",BLA_); centro(38,"EL SHOGUN HA CAIDO",BLA_); centro(52,t,BLA_); centro(70,"PULSA DISPARO",BLA_);
    pag3(0xFE); for(i=0;i<ALFIN;i++){ u8 j; for(j=0;j<8;j++) tinta(i,j,PFIN[j]); } for(i=0;i<21;i++) tinta(ALFIN+8+i,1,GORO[(u8)(i*3)>>3]); letras(ALFIN+38,1,GBLA); letras(ALFIN+52,1,GORO); letras(ALFIN+70,1,GVER); tinta(ALFIN+1,0,C_ROJO); tinta(195,0,C_ROJO); pag3(segf);
    hud=msg=0; baja=0; suenaTema(7); bias(BIASFIN); muestra(0); buf=1; ult=tics; return;
  }
  marcador(); mensaje(); ult=tics;
}
/* ---------- menu y bucle ---------- */
static const char*const CON[]={"1CONTROLES","","2JOYSTICK, CURSORES O TECLAS","","3Q: SALTAR Y SUBIR","3A: AGACHARSE Y BAJAR","3O - P: IZQUIERDA Y DERECHA","3ESPACIO: LANZAR ESTRELLA","","4M: MUSICA SI O NO","4ESC: MANTENLO PARA SALIR","","1PULSA DISPARO",0};
static const char*const AYU[]={"1COMO SE JUEGA","","2COGE LA LLAVE Y VE A LA PUERTA","2SON 19 NIVELES Y EL SHOGUN","","3SALTA DE ROCA EN ROCA","3AGARRATE A LAS CUERDAS","3AGACHADO NO TE DAN LAS BALAS","3SOLO SE DISPARA DE PIE","","4CON 50 MONEDAS GANAS UNA VIDA","","1PULSA DISPARO",0};
static void hoja(const char*const*s){                                        /* hoja entera de letra fina, en la pantalla 1 con su tabla */
  static const u8*const C[4]={GORO,GCEL,GBLA,GROJ}; u8 y,i,n;
  usa(1); llena(PANT,GRANDE,0); pag3(0xFE); for(i=0;i<8;i++) pl[i]=0;
  for(y=0;y<197;y++){ pl[0]=y==2||y==194?C_ROJO:y==3||y==193?C_SANGRE:y<4||y>192?0:y&8?C_NAVY:C_NAVY2; linea(tab(1,y),M4,0x4000+(y>=16&&y<181?(u16)(y-16)*84:0)); } for(i=0;i<96;i++) P8(tab(1,197))[i]=COLA[i];
  for(y=2;*s;s++,y+=12) if(**s){ centro(y,*s+1,BLA_); for(n=0;n<8;n++) P8(tab(1,16+y+n))[9]=C[**s-'1'][n]; }
  pag3(segf); muestra(1);
}
static void opciones(u8 op){
  static const char*const OP[3]={"JUGAR","CONTROLES","COMO SE JUEGA"}; u8 i;
  espera(); usa(1); llena(PANT,59*84,0); for(i=0;i<4;i++){ centro(5+i*13,i==3?(musica?"MUSICA: SI":"MUSICA: NO"):OP[i],i==op?ORO_:BLA_); if(i==op){ centro(5+i*13,">                 <",VER_); centro(5+i*13,i==3?(musica?"MUSICA: SI":"MUSICA: NO"):OP[i],ORO_); } }
}
static void ponmenu(u8 una){
  u8 y,i,a,b; ponfoto(&DMENU,ALMENU,una);
  for(y=0;y<ALMENU;y++){ pag3(DCMENU.s); a=P8(DCMENU.d)[y]; b=P8(DSOL.d)[y]; pag3(0xFE); tinta(y,0,a); tinta(y,1,C_BLANCO); tinta(y,2,C_AMARI); tinta(y,3,y>40&&y<65?C_NARAN:b); tinta(y,4,C_NARAN); }
  for(i=0;i<4;i++){ letras(ALMENU+5+i*13,1,GBLA); letras(ALMENU+5+i*13,2,GORO); letras(ALMENU+5+i*13,3,GROJ); } for(y=ALMENU;y<197;y++) tinta(y,0,y==ALMENU||y==196?C_ROJO:y==ALMENU+1||y==195?C_SANGRE:y&8?C_NAVY:C_NAVY2);
  pag3(segf);
}
static void agua(void){                                                      /* el reflejo del sol corre por el agua */
  u8 y,a; pag3(0xFE); a=P8(tab(0,122))[11]; for(y=122;y<ALMENU-1;y++) tinta(y,3,P8(tab(0,y+1))[11]); tinta(ALMENU-1,3,a); pag3(segf);
}
static void menu(void){
  u8 op=0,v=255,t,i,que=1,hojas=0,n=0;
  enMenu=1; state=0; baja=0; suenaTema(1); ponmenu(0);
  for(;;){
    teclas(); miraM(); t=(k&4?1:0)|(k&128?2:0)|(k&65?4:0); i=t&~v; v=t;
    if(hojas){ if(i){ hojas=0; que=1; SUENA(S_ELIGE); } }
    else if(i&3){ op=(op+((i&1)?3:1))&3; que=1; SUENA(S_MENU); }
    else if(i&4){ SUENA(S_ELIGE); if(!op) break; if(op==3){ cambioM=1; miraM(); que=1; } else { hojas=op; apaga(); hoja(op==1?CON:AYU); } }
    if(que){ que=0; if(tabla!=LPTA>>4) apaga(); opciones(op); muestra(0); }
    if(!hojas&&(++n&7)==0) agua();
    { u16 a=tics; while(tics==a) CEDE; }
  }
  enMenu=0; escc=0; pk=k=65;
}
static void inicia(void){
  u8 i; u16 a=PANT;
  borde(0); bias(BIAS);
  for(i=0;i<165;i++,a+=84) tr0[i]=a;
  for(i=0;i<GH*12;i++){ rowof[i]=i/12; lin[i]=(u16)i*11/12; } for(;i<GH*12+12;i++) lin[i]=165;
  rs=0xACE1; musica=1; buf=0; limpialistas();
}
static void prepara(void){ if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } }
#ifndef NIVEL0
#define NIVEL0 0
#endif
static u8 vuelta(void){                                                   /* un fotograma: pasos de juego y dibujo; 1 = al menu */
  u16 a; u8 n;
  while(tics==ult) CEDE;
  teclas(); miraM(); a=tics; n=(u16)(a-ult)>5?5:a-ult; ult=a;
  if(k&8){ escc+=n; if(escc>=15) return 1; } else escc=0; k&=~8;
  while(n--){ tick(); if(fin) return 1; if(nuevo) break; }
  if(nuevo) prepara(); else if(state==0) pinta();
  return 0;
}
static void empieza(void){ cheat=0; fin=0; lvl=NIVEL0; load(1); prepara(); }
void main(void){
  inicia();
#ifndef PC
  __asm__("ei");
#endif
  ponmenu(1); centro(ALMENU+18,"AFILANDO LAS SHURIKEN...",BLA_); muestra(0); pag2(0xFC); compila();   /* la portada, mientras se preparan los dibujos */
#ifdef AUTO
  for(;;){ empieza(); while(!vuelta()); }
#endif
  for(;;){ menu(); empieza(); while(!vuelta()); }
}
