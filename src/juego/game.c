/* El Roningasa Ronin - port para Sinclair QL (68000, modo 8, 256x256).
   Compilar con: -m68000 -mshort. Sin libc ni multiplicaciones/divisiones de 32 bits.
   Sprites pre-empaquetados en formato de pantalla QL (con mascara) y repintado por celdas sucias. */
typedef unsigned char u8; typedef signed char s8;
typedef unsigned short u16; typedef unsigned long u32;
#include "data.h"

#define GW 28
#define GH 15
#define XOFF 4           /* columna de pantalla donde empieza la zona de juego (deja sitio al marco; multiplo de 4) */
#define YOFF 28          /* linea de pantalla donde empieza la zona de juego (arriba va el titulo) */
#define HUDY 212         /* primera linea de marcadores */
#define SCR ((volatile u8*)0x20000L)

/* ---------- capa de plataforma ---------- */
#ifdef TEST
#define MB ((volatile u8*)0x1F000L)
static u8 keyrow(u8 row){ return MB[row==1?0:(row==5?1:(row==6?2:3))]; }
static void sync(void){ MB[4]=1; }
static void sfx(u8 p,u16 d){ MB[5]=p; MB[6]=d>>8; MB[7]=d; }
#else
static u8 ipc_cmd[8] __attribute__((aligned(2)))={9,1,0,0,0,0,1,2}; /* KEYROW: el byte 6 es la fila */
static u8 susflag=1;
/* las ROM originales destruyen D5 y D7 en la orden IPC (Minerva no): se guarda todo lo que usa el compilador, como en Alas de Ronin */
#define GUARDA "movem.l %%d4-%%d7/%%a4-%%a6,-(%%sp)\n\t"
#define REPON "\n\tmovem.l (%%sp)+,%%d4-%%d7/%%a4-%%a6"
/* sonido: IPC comando 10 (MT.IPCOM): cabecera {cmd, 8 parametros, palabra larga de tamanos 2 bits c/u (10 = enviar 8 bits)}, 8 parametros, sin respuesta */
static u8 ipc_snd[16] __attribute__((aligned(2)))={10,8,0,0,0xAA,0xAA, 0,0, 0,0, 0,0, 0,0, 1};   /* el 1 (byte 14) = sin respuesta: con 0 la ROM pide 4 bits que el 8049 no manda y se descoloca el teclado */
static void sfx(u8 p,u16 d){
  ipc_snd[6]=p; ipc_snd[7]=p; ipc_snd[8]=0; ipc_snd[9]=1; ipc_snd[10]=d>>8; ipc_snd[11]=d;   /* tono fijo: pitch1=pitch2, intervalo 1, duracion d */
  asm volatile("move.l %0,%%a3\n\t" GUARDA "moveq #0x11,%%d0\n\ttrap #1" REPON
    : : "a"(ipc_snd) : "d0","d1","d2","d3","a0","a1","a2","a3","memory","cc");
}
static u8 keyrow(u8 row){
  u32 r; ipc_cmd[6]=row;
  asm volatile("move.l %1,%%a3\n\t" GUARDA "moveq #0x11,%%d0\n\ttrap #1" REPON "\n\tmove.l %%d1,%0"
    : "=d"(r) : "a"(ipc_cmd) : "d0","d1","d2","d3","a0","a1","a2","a3","memory","cc");
  return (u8)r;
}
static void sync(void){ /* MT.SUSJB: suspender este job 1 fotograma (20 ms) */
  susflag=1;
  asm volatile("move.l %0,%%a1\n\t" GUARDA "moveq #8,%%d0\n\tmoveq #-1,%%d1\n\tmoveq #1,%%d3\n\ttrap #1" REPON
    : : "a"(&susflag) : "d0","d1","d2","d3","a0","a1","a2","a3","memory","cc");
}
#endif

/* teclas: Q salta, A agacha/baja, O izquierda, P derecha, ESPACIO dispara, ESC sale (ENTER: reiniciar)
   se traducen a la mascara interna: 1=ENTER 2=izq 4=arriba 8=ESC 16=der 64=espacio 128=abajo */
static u8 k5,k6;                      /* filas 5 y 6 del ultimo fotograma (las usa tambien el truco) */
static u8 readkeys(void){
#if defined(TEST) && !defined(RAWKEYS)
  k5=keyrow(5); k6=keyrow(6); return keyrow(1);
#else
  u8 r1=keyrow(1),r4=keyrow(4),k=r1&(1|8|64);
  k5=keyrow(5); k6=keyrow(6);
  if(k5&128) k|=2;      /* O */
  if(r4&32)  k|=16;     /* P */
  if(k6&8)   k|=4;      /* Q */
  if(r4&16)  k|=128;    /* A */
  return k;
#endif
}

/* ---------- datos ---------- */
static u8 g[GH][32];
static u8 rowof[GH*12];
static u8 dirty[GH][32]; static u16 ndirty; static u16 dlist[GW*GH];
typedef struct{ short x,y,sx,sy; s8 face; u8 air,jl,prone,swing,moving; u8 a; } Pl;
typedef struct{ short x,y,sx,sy; s8 face,dir; u8 a,cd,dead,hat; } En;
typedef struct{ short xf,y; s8 d; u8 on; } Bu;
static Pl p; static En en[8]; static u8 nen;
#define NPB 4              /* estrellas del jugador que pueden volar a la vez */
#define NSL (9+NPB+4+4+1)   /* huecos de repintado: jugador, enemigos, estrellas, balas, proyectiles del jefe, jefe */
static Bu pb[NPB],eb[4];
static u8 state,coins,haskey,hud_dirty,msg_dirty; static u8 fireq; static s8 firedir; static s8 lives;   /* peticion de disparo (se guarda unos instantes) y direccion forzada */ static u16 score,rs=0xACE1;
static const u8 MAP_ID[4]={6,7,1,2}, MAP_PL[4]={6,5,1,2};
static const u8 HATC[4]={2,3,4,1};
static const s8 JY[5]={0,-3,-7,-8,-5};

typedef struct{ u32 d[12],m[12]; } Spr;
static Spr PLs[5][2];      /* [pose][volteo] */
static Spr ENs[4][4][2];   /* [pose][sombrero][volteo] */
static u32 TILE[18][12];   /* oro,ladrillo,escalera,cuerda,puerta(c/a),cartel x3,poste,columna(1/arriba/medio/abajo) */
static short doorx,doory;
/* ---- jefe final: el Shogun ---- */
typedef struct{ short xf; s8 d; u8 on,kind; } BP;      /* proyectil del jefe: kind 0 = bajo (se salta), 1 = alto (no saltes) */
static BP bp[4];
static u8 boss,bphase,bst,bt1,bjt,bjf,batk,bq,bqt,bmvc,bwalk,bflash,bkind,bshow,introc,decor,vict,bgcol=1;
static s8 bhp,bdir,bface; static short bx0,btx; static u16 coinstot,bsig;
static Spr BTC[4][2][9]; static const Spr*BTcur; static u8 bt_sig=255,bwhite,btv[4] __attribute__((aligned(4)));  /* alineado: el compilador borra btv con un clr.l, y en direccion impar el 68008 se cuelga */   /* cache de baldosas del jefe [pose][volteo], se rellena bajo demanda */
static const s8 JT[9]={0,6,11,15,16,15,11,6,0};      /* altura del salto del jefe en pixeles */
static short bjy(void){ return bjt?JT[bjt]:0; }
static short btop(void){ return 168-36-bjy(); }
#ifndef STARTLVL
#define STARTLVL 0
#endif
#define NLEV 19              /* niveles normales; despues viene el jefe final (lvl == NLEV) */
static u8 lvl=STARTLVL, lvl_last=255;

static u8 cheat,cidx,c5,c6;               /* truco: teclear Q W E R T Y = modo dios */
static void cheat_feed(char ch){
  static const char seq[7]="QWERTY";
  if(cheat) return;
  if(ch==seq[cidx]){ if(++cidx==6){ cheat=1; hud_dirty=1; } } else cidx=(ch=='Q')?1:0;
}
static void cheat_scan(void){            /* busca flancos de W R Y (fila 5) y Q E T (fila 6) para el truco */
  u8 d;
  d=k5&~c5; c5=k5; if(d&2) cheat_feed('W'); if(d&16) cheat_feed('R'); if(d&64) cheat_feed('Y');
  d=k6&~c6; c6=k6; if(d&8) cheat_feed('Q'); if(d&16) cheat_feed('E'); if(d&64) cheat_feed('T');
}
static u16 rnd(void){ rs^=rs<<7; rs^=rs>>9; rs^=rs<<8; return rs; }
static u8 cell(short x,short y){ if(x<0||x>=GW||y<0||y>=GH) return '='; return g[y][x]; }
static u8 solid(short x,short y){ u8 c; if(x<0||x>=GW||y<0||y>=GH) return 1; c=g[y][x]; return c=='#'||c=='='||c=='r'||c=='x'; }
static u8 supported(short x,short y){ u8 c=cell(x,y); return c=='H'||c=='-'||solid(x,y+1)||cell(x,y+1)=='H'; }
static void markcell(short x,short y){ if(!dirty[y][x]){ dirty[y][x]=1; dlist[ndirty++]=(y<<5)|x; } }
static void markall(void){ short x,y; ndirty=0; for(y=0;y<GH;y++) for(x=0;x<GW;x++){ dirty[y][x]=1; dlist[ndirty++]=(y<<5)|x; } }

/* ---------- sprites en formato QL ---------- */
static const u8*packT=0;      /* remapeo de colores (temas del escenario) */
static u8 colr(char ch,const u8*m){
  switch(ch){ case 'X': return m[0]; case 'W': return m[1]; case 'B': return m[2]; case 'R': return m[3];
    case 'K': return 0; case 'Y': return 6; case 'G': return 4; case 'C': return 5; case 'M': return 3; }
  return 0;
}
/* una fila de 8 pixeles = 1 long: bytes [par0,impar0,par1,impar1]; par: G,F  impar: R,B */
static void pack(const char*s,const u8*m,u8 flip,Spr*o){
  u8 r,h,k,sx,c,sh; char ch; u32 d,mk,es,os;
  for(r=0;r<12;r++){ d=0; mk=0;
    for(h=0;h<2;h++){ es=h?8:24; os=h?0:16;
      for(k=0;k<4;k++){ sx=(h<<2)+k; ch=s[(r<<3)+(flip?7-sx:sx)]; if(ch=='.') continue;
        c=colr(ch,m); if(packT) c=packT[c]; sh=7-(k<<1);
        d|=(((u32)((c>>2)&1))<<(sh+es)) | (((u32)((((c>>1)&1)<<sh)|((c&1)<<(sh-1))))<<os);
        mk|=(((u32)3<<(sh-1))<<es) | (((u32)3<<(sh-1))<<os); } }
    o->d[r]=d; o->m[r]=mk; }
}
static const u8 THEME[13][8]={{0,1,2,3,4,5,6,7},{0,1,5,3,7,3,6,7},{0,1,4,3,6,7,6,7},{0,1,3,3,5,7,6,2},{0,1,1,3,5,7,6,7},{0,1,7,3,2,6,6,5},{0,1,6,3,2,3,6,7},{0,1,4,3,7,5,6,2},{0,1,3,3,6,7,6,5},{0,1,2,3,5,6,6,3},{0,1,5,3,2,7,6,4},{0,1,3,3,7,5,6,5},{0,1,6,3,2,7,6,2}};
static union{ Spr t; char buf[97]; } tmp;   /* fuera de la pila: el BASIC solo deja unos 300 bytes */
static u8 theme=255;
static void build_tiles(u8 th){            /* escenario con la paleta del tema; oro, puertas y cartel no cambian */
  u8 i,j;
  for(i=0;i<17;i++){
    packT=(i==1||i==2||i==3||(i>=10&&i<=15))?THEME[th]:0;
    pack(SPR[5+i],MAP_ID,0,&tmp.t); for(j=0;j<12;j++) TILE[i][j]=tmp.t.d[j]; }
  packT=0;
}
static void build_bg(u8 col){                /* fondo punteado del color de la fase */
  u8 j,m[4]; m[0]=col; m[1]=0; m[2]=0; m[3]=0;
  pack(SPR[22],m,0,&tmp.t); for(j=0;j<12;j++) TILE[17][j]=tmp.t.d[j];
}
static const u8 BMAP[4][4]={{0,0,0,0},{5,7,1,2},{2,7,3,6},{6,7,2,3}};   /* colores del jefe por fase: X,W,B,R */
static const u8 WHITE8[8]={0,7,7,7,7,7,7,7};
static void bt_update(u8 pose,u8 flip,u8 ph,u8 white){      /* selecciona (y si hace falta empaqueta) las 9 baldosas; el blanco es solo la mascara */
  u8 ti,tj,r,c; const char*row; char*buf=tmp.buf; Spr*o=BTC[pose][flip];
  bwhite=white; BTcur=o; bt_sig=1;
  if(btv[pose]&(1<<flip)) return;
  btv[pose]|=1<<flip;
  for(tj=0;tj<3;tj++) for(ti=0;ti<3;ti++){
    row=BSP[pose]+(tj*12)*24+(flip?2-ti:ti)*8;
    for(r=0;r<12;r++){ for(c=0;c<8;c++) buf[(r<<3)+c]=row[c]; row+=24; }
    pack(buf,BMAP[ph],flip,&o[tj*3+ti]);
  }
}
static void build_sprites(void){
  u8 i,f,h,m[4];
  /* orden en data.h: 0 idle,1 walk,2 climbA,3 climbB,4 prone ; tiles: 5 oro,6 ladrillo,7 solido,8 escalera,9 cuerda */
  for(i=0;i<5;i++) for(f=0;f<2;f++) pack(SPR[i],MAP_PL,f,&PLs[i][f]);
  for(i=0;i<4;i++) for(h=0;h<4;h++){ m[0]=HATC[h]; m[1]=7; m[2]=m[0]; m[3]=2;
    for(f=0;f<2;f++) pack(SPR[i],m,f,&ENs[i][h][f]); }
}
/* TILE[] se llena segun SPR[5..9]; remapeo a: 0 ladrillo,1 solido,2 escalera,3 cuerda,4 oro */
static u8 tileidx(short x,short y){
  u8 c=g[y][x], up, dn;
  switch(c){ case '$': return 0; case '#': return 1; case 'H': return 2; case '-': return 3;
    case 'D': return haskey?5:4; case 'k': return 16; case 'a': return 6; case 'b': return 7; case 'c': return 8; case 'p': return 9; case '^': return 14; case 'r': return 15;
    case '=': up=(y>0&&g[y-1][x]=='='); dn=(y<GH-1&&g[y+1][x]=='=');   /* columna: capitel, fuste, base */
      return up?(dn?12:13):(dn?11:10); }
  return (boss&&c==' ')?17:99;
}

static void setpx(u32*w,u8 x,u8 c){
  u8 h=x>>2,k=x&3,sh=7-(k<<1); u32 es=h?8:24, os=h?0:16;
  *w&=~((((u32)3<<(sh-1))<<es)|(((u32)3<<(sh-1))<<os));
  *w|=(((u32)((c>>2)&1))<<(sh+es)) | (((u32)((((c>>1)&1)<<sh)|((c&1)<<(sh-1))))<<os);
}
static void ovp(u32*b,short cx,short y0,short wx,short wy,u8 c){
  short x=wx-(cx<<3), y=wy-y0;
  if(x>=0&&x<8&&y>=0&&y<12) setpx(&b[y],x,c);
}
static void star(u32*b,short cx,short y0,short bx,short by,u8 c){
  if((bx>>2)&1){ ovp(b,cx,y0,bx,by-1,c); ovp(b,cx,y0,bx+2,by-1,c); ovp(b,cx,y0,bx+1,by,c); ovp(b,cx,y0,bx,by+1,c); ovp(b,cx,y0,bx+2,by+1,c); }
  else { ovp(b,cx,y0,bx+1,by-1,c); ovp(b,cx,y0,bx,by,c); ovp(b,cx,y0,bx+1,by,c); ovp(b,cx,y0,bx+2,by,c); ovp(b,cx,y0,bx+1,by+1,c); }
}
static void arms(u32*b,short cx,short y0,short px,short gy){   /* brazos a ambos lados, siempre visibles */
  short k;
  for(k=0;k<3;k++){ ovp(b,cx,y0,px+k,gy,7); ovp(b,cx,y0,px+5+k,gy,7); }
  ovp(b,cx,y0,px+2,gy+1,7); ovp(b,cx,y0,px+5,gy+1,7);
}
static u8 pose_p(void){
  if(p.prone) return 4;
  if(cell(p.x,p.y)=='-') return (p.a&1)?2:3;
  if(cell(p.x,p.y)=='H') return (p.a&1)?2:3;
  return ((p.a&1)&&p.moving)?1:0;
}
static u8 pose_e(En*e){
  if(cell(e->x,e->y)=='H') return (e->a&1)?2:3;
  return (e->a&1)?1:0;
}
static short pjy(void){ return p.air? JY[p.air]:0; }

static u32 celda[12];
static void draw_cell(short cx,short cy){
  u32*const b=celda; u8 r,i,t; short y0=(cy<<3)+(cy<<2), ro, rr, sy, jy, gx, gy, bx, k; const Spr*sp; volatile u32*d;
  t=tileidx(cx,cy);
  { u32*bp=b; r=12; if(t<18){ const u32*tp=TILE[t]; do{ *bp++=*tp++; }while(--r); } else { do{ *bp++=0; }while(--r); } }
  if(boss&&bshow&&cx>=bx0&&cx<bx0+3){            /* el Shogun: 3x3 baldosas */
    short bt=btop(),tj,ti=cx-bx0;
    for(tj=0;tj<3;tj++){ ro=bt+tj*12-y0;
      if(ro>-12&&ro<12){ sp=&BTcur[tj*3+ti]; { const u32*mp=sp->m,*dp=bwhite?mp:sp->d; for(sy=0;sy<12;sy++){ rr=ro+sy; if(rr>=0&&rr<12) b[rr]=(b[rr]&~*mp)|*dp; dp++; mp++; } } } }
  }
  /* jugador */
  jy=pjy();
  if(p.x==cx){ ro=(p.y<<3)+(p.y<<2)+jy-y0;
    if(ro>-12&&ro<12){ sp=&PLs[pose_p()][p.face<0];
      { const u32*dp=sp->d,*mp=sp->m; for(sy=0;sy<12;sy++){ rr=ro+sy; if(rr>=0&&rr<12) b[rr]=(b[rr]&~*mp)|*dp; dp++; mp++; } } } }
  if((p.x==cx||p.x==cx-1||p.x==cx+1)&&cell(p.x,p.y)!='H'&&cell(p.x,p.y)!='-'&&!p.prone){
    gx=p.x<<3; gy=(p.y<<3)+(p.y<<2)+5+jy;
    arms(b,cx,y0,gx,gy);
    if(p.swing) ovp(b,cx,y0,p.face>0?gx+8:gx-1,gy,6);   /* fogonazo hacia donde mira */
  }
  for(i=0;i<NPB;i++) if(pb[i].on&&rowof[pb[i].y]==cy){ bx=pb[i].xf>>2; if((bx>>3)<=cx&&((bx+2)>>3)>=cx) star(b,cx,y0,bx,pb[i].y,7); }
  for(i=0;i<4;i++) if(eb[i].on&&rowof[eb[i].y]==cy){ bx=eb[i].xf>>2; if((bx>>3)<=cx&&((bx+2)>>3)>=cx) star(b,cx,y0,bx,eb[i].y,3); }
  for(i=0;i<4;i++) if(boss&&bp[i].on&&cy==(bp[i].kind?12:13)){
    bx=bp[i].xf>>2; if((bx>>3)<=cx&&((bx+5)>>3)>=cx){
      if(bp[i].kind==0){ for(k=0;k<6;k++){ ovp(b,cx,y0,bx+k,164,5); ovp(b,cx,y0,bx+k,165,7); ovp(b,cx,y0,bx+k,166,5); } }
      else { short dx,dy; for(dx=0;dx<4;dx++) for(dy=0;dy<4;dy++){ if((dx==0||dx==3)&&(dy==0||dy==3)) continue; ovp(b,cx,y0,bx+dx,148+dy,(dx==1||dx==2)&&(dy==1||dy==2)?6:2); } } } }
  for(i=0;i<nen;i++) if(en[i].x==cx&&!en[i].dead){
    if(en[i].y==cy){ sp=&ENs[pose_e(&en[i])][en[i].hat][en[i].face<0];
      { const u32*dp=sp->d,*mp=sp->m; u32*bp=b; r=12; do{ *bp=(*bp&~*mp++)|*dp++; bp++; }while(--r); } }
    if(en[i].y==cy&&cell(en[i].x,en[i].y)!='H'){
      gy=(en[i].y<<3)+(en[i].y<<2)+5;
      arms(b,cx,y0,cx<<3,gy); }
  }
  d=(volatile u32*)(SCR+(((long)(y0+YOFF))<<7)+((long)cx<<2)+(XOFF>>1));
  { u32*bp=b; r=12; do{ *d=*bp++; d+=32; }while(--r); }
}

/* ---------- repintado selectivo ---------- */
typedef struct{ short x0,y0,x1,y1; u16 sig; u8 v; } Sl;
static Sl sl[NSL];
static void markrc(Sl*s){
  short x0=s->x0,y0=s->y0,x1=s->x1,y1=s->y1,cx,cy;
  if(x0<0)x0=0; if(y0<0)y0=0; if(x1>223)x1=223; if(y1>GH*12-1)y1=GH*12-1;
  if(x1<x0||y1<y0) return;
  for(cy=rowof[y0];cy<=rowof[y1];cy++) for(cx=x0>>3;cx<=(x1>>3);cx++) markcell(cx,cy);
}
static void setslot(u8 i,u8 v,short x0,short y0,short x1,short y1,u16 sig){
  Sl*s=&sl[i];
  if(!v){ if(s->v){ markrc(s); s->v=0; } return; }
  if(s->v&&s->x0==x0&&s->y0==y0&&s->x1==x1&&s->y1==y1&&s->sig==sig) return;
  if(s->v) markrc(s);
  s->x0=x0; s->y0=y0; s->x1=x1; s->y1=y1; s->sig=sig; s->v=1; markrc(s);
}
static void boss_prepare(void){              /* elige pose, orientacion y parpadeo del jefe */
  u8 pose,white=0;
  if(bst==3) pose=3; else if(bjt) pose=2; else if(bst==1||bst==2||bwalk) pose=1; else pose=0;
  if(bflash&&((bflash>>2)&1)) white=1;
  if(bst==1&&((bt1>>2)&1)) white=1;                    /* aviso antes de embestir */
  bface=(bst>=1&&btx<bx0+1)?-1:((bst>=1)?1:((p.x<bx0)?-1:1));
  bt_update(pose,bface<0,bphase,white);
  bsig=pose|((u16)(bface<0)<<2)|((u16)bphase<<3)|((u16)white<<5);
}
static void render(void){
  short i,cx,cy,px,py,jy,m,bx; u16 sig;
#ifdef REPINTA
  markall();                 /* pruebas: repintado completo para comparar con el selectivo */
#endif
  px=p.x<<3; py=(p.y<<3)+(p.y<<2); jy=pjy(); m=p.swing?1:0;
  sig=pose_p()|((u16)(p.face<0)<<3)|((u16)p.air<<4)|((u16)m<<8);
  setslot(0,1,px-m,py+jy,px+7+m,py+11+jy,sig);
  for(i=0;i<8;i++){
    if(i<nen&&!en[i].dead){ px=en[i].x<<3; py=(en[i].y<<3)+(en[i].y<<2);
      setslot(1+i,1,px,py,px+7,py+11,pose_e(&en[i])|((u16)(en[i].face<0)<<3)|((u16)en[i].hat<<4)); }
    else setslot(1+i,0,0,0,0,0,0);
  }
  for(i=0;i<NPB;i++){ if(pb[i].on){ bx=pb[i].xf>>2; setslot(9+i,1,bx,pb[i].y-1,bx+2,pb[i].y+1,(u16)((bx>>2)&1)); } else setslot(9+i,0,0,0,0,0,0); }
  for(i=0;i<4;i++){ if(eb[i].on){ bx=eb[i].xf>>2; setslot(9+NPB+i,1,bx,eb[i].y-1,bx+2,eb[i].y+1,(u16)((bx>>2)&1)); } else setslot(9+NPB+i,0,0,0,0,0,0); }
  for(i=0;i<4;i++){ if(boss&&bp[i].on){ bx=bp[i].xf>>2;
      if(bp[i].kind==0) setslot(9+NPB+4+i,1,bx,164,bx+5,166,0); else setslot(9+NPB+4+i,1,bx,148,bx+3,151,0); }
    else setslot(9+NPB+4+i,0,0,0,0,0,0); }
  if(boss&&bshow){ boss_prepare(); py=btop(); setslot(NSL-1,1,bx0<<3,py,(bx0<<3)+23,py+35,bsig); }
  else setslot(NSL-1,0,0,0,0,0,0);
  for(i=0;i<ndirty;i++){ cx=dlist[i]&31; cy=dlist[i]>>5; dirty[cy][cx]=0; draw_cell(cx,cy); }
  ndirty=0;
}

/* ---------- texto (fuente 3x5) ---------- */
static void plot(short x,short y,u8 c){
  volatile u8*a=SCR+(((long)y)<<7)+((long)(x>>2)<<1); u8 k=x&3, sh=7-(k<<1), e=a[0], o=a[1];
  e=(e&~(3<<(sh-1)))|(((c>>2)&1)<<sh); o=(o&~(3<<(sh-1)))|(((c>>1)&1)<<sh)|((c&1)<<(sh-1));
  a[0]=e; a[1]=o;
}
static void putch(short x,short y,char ch,u8 col,u8 sc){
  u8 i; short r,c,bx,by; u16 bits=0;
  for(i=0;FONT_CH[i];i++) if(FONT_CH[i]==ch){ bits=FONT_BITS[i]; break; }
  if(!bits) return;
  for(r=0;r<5;r++) for(c=0;c<3;c++) if((bits>>(14-(r*3+c)))&1)
    for(by=0;by<sc;by++) for(bx=0;bx<sc;bx++) plot(x+c*sc+bx,y+r*sc+by,col);
}
static short puts_(short x,short y,const char*s,u8 col,u8 sc){ for(;*s;s++){ putch(x,y,*s,col,sc); x+=sc*4; } return x; }
static void num(char*o,u16 n,u8 digits){
  static const u16 pw[5]={10000,1000,100,10,1}; u8 i,d;
  for(i=5-digits;i<5;i++){ d=0; while(n>=pw[i]){ n-=pw[i]; d++; } *o++='0'+d; } *o=0;
}
static void hlch(short x,short y,char ch,u8 sc){   /* brillo: esquina de cada pixel grande */
  u8 i; short r,c; u16 bits=0;
  for(i=0;FONT_CH[i];i++) if(FONT_CH[i]==ch){ bits=FONT_BITS[i]; break; }
  if(!bits) return;
  for(r=0;r<5;r++) for(c=0;c<3;c++) if((bits>>(14-(r*3+c)))&1) plot(x+c*sc,y+r*sc,7);
}
static void draw_title(void){
  short x,i; const char*t="EL RONINGASA RONIN";
  x=9; for(i=0;t[i];i++){ putch(x+2,8,t[i],2,3); x+=12; }        /* sombra roja */
  x=9; for(i=0;t[i];i++){ putch(x,6,t[i],6,3); x+=12; }          /* letras amarillas */
  x=9; for(i=0;t[i];i++){ hlch(x,6,t[i],3); x+=12; }             /* brillo blanco */
  for(x=XOFF;x<XOFF+224;x++) plot(x,26,7);                       /* linea blanca bajo el titulo */
}
static u16 ls; static u8 lg,lab_dirty=1,lc; static s8 ll;
static void clrf(short x,u8 nb){            /* borra un campo numerico (x multiplo de 4) */
  volatile u8*a=SCR+((long)(HUDY+2)<<7)+((long)(x>>2)<<1); u8 r,j;
  for(r=0;r<5;r++){ for(j=0;j<nb;j++) a[j]=0; a+=128; }
}
static void draw_cjk(void){                  /* 7 caracteres 24x24 en la franja derecha */
  u8 n,r,xb,k; short y,x;
  for(n=0;n<7;n++){ y=11+n*35;
    for(r=0;r<24;r++) for(xb=0;xb<3;xb++){ u8 v=CJK[n][r*3+xb];
      for(k=0;k<8;k++) if((v>>(7-k))&1){ x=229+xb*8+k; plot(x+1,y+r+1,3); plot(x,y+r,2); } } }
  for(y=2;y<254;y++) plot(228,y,7);                                      /* linea blanca a la izquierda de los caracteres */
}
static void draw_border(void){              /* marco blanco de 2 px alrededor de toda la pantalla */
  volatile u16*w=(volatile u16*)SCR; short x,y;
  for(x=0;x<64;x++){ w[x]=0xAAFF; w[64+x]=0xAAFF; w[(254<<6)+x]=0xAAFF; w[(255<<6)+x]=0xAAFF; }
  for(y=2;y<254;y++){ w[y<<6]=0xA0F0; w[(y<<6)+63]=0x0A0F; }
}
static void draw_counters(void){            /* solo repinta lo que ha cambiado */
  char t[8]; long i; volatile u32*q=(volatile u32*)(SCR+((long)HUDY<<7)); hud_dirty=0;
  if(lab_dirty){ lab_dirty=0; { volatile u16*w=(volatile u16*)q; short j; for(i=0;i<10;i++) for(j=1;j<57;j++) w[(i<<6)+j]=0; }
    puts_(8,HUDY+2,"PUNTOS ",7,1); puts_(64,HUDY+2,"MONEDAS ",7,1); puts_(112,HUDY+2,"VIDAS ",7,1); puts_(152,HUDY+2,"NIVEL ",7,1);
    ls=0xFFFF; lg=255; ll=-100; lvl_last=255; }
  if(score!=ls){ ls=score; clrf(36,10); num(t,score,5); puts_(36,HUDY+2,t,6,1); }
  if(coins!=lg){ lg=coins; clrf(96,4); num(t,coins,2); puts_(96,HUDY+2,t,6,1); }
  if(lvl!=lvl_last){ lvl_last=lvl; clrf(176,4); if(lvl>=NLEV) puts_(176,HUDY+2,"JEFE",6,1); else { num(t,lvl+1,2); puts_(176,HUDY+2,t,6,1); } }
  if(lives!=ll||cheat!=lc){ ll=lives; lc=cheat; clrf(136,6);
    if(cheat) puts_(136,HUDY+2,"DIOS",6,1); else { num(t,lives<0?0:lives,2); puts_(136,HUDY+2,t,6,1); } }
}
static void bigtext(short x,short y,const char*t,u8 sc,u8 c1,u8 c2,u8 hl){   /* texto grande con sombra, como el titulo */
  short i,a=sc*4,sh=(sc+1)/2;
  for(i=0;t[i];i++) putch(x+i*a+sh,y+sh,t[i],c2,sc);
  for(i=0;t[i];i++) putch(x+i*a,y,t[i],c1,sc);
  if(hl) for(i=0;t[i];i++) hlch(x+i*a,y,t[i],sc);
}
static void draw_bossbar(void){                    /* barra de vida del Shogun: 10 segmentos */
  short i,x,y; u8 fill=(bphase==1)?4:((bphase==2)?6:2);
  for(i=0;i<10;i++) for(x=0;x<9;x++) for(y=0;y<5;y++) plot(44+i*11+x,HUDY+14+y,(i<bhp)?fill:1);
}
static void draw_msg(void){
  long i; volatile u32*q=(volatile u32*)(SCR+((long)(HUDY+10)<<7)); msg_dirty=0;
  { volatile u16*w=(volatile u16*)q; short j; for(i=0;i<(254L-HUDY-10);i++) for(j=1;j<57;j++) w[(i<<6)+j]=0; }
  if(state==0){
    if(boss){ puts_(8,HUDY+14,"SHOGUN",7,1); draw_bossbar(); }
    else if(haskey) puts_(8,HUDY+14,"LLAVE CONSEGUIDA  VE A LA PUERTA",4,1); else puts_(8,HUDY+14,"COGE LA LLAVE PARA ABRIR LA PUERTA",6,1);
    puts_(8,HUDY+22,"O,P MOVER Q SALTA A BAJA SPC TIRA",5,1); }
  else if(state==1){ puts_(8,HUDY+14,"NIVEL SUPERADO",4,2); puts_(8,HUDY+28,lvl<NLEV-1?"SIGUIENTE NIVEL":"AL JEFE FINAL",7,2); }
  else if(state==2){ puts_(8,HUDY+14,"FIN DE PARTIDA",2,2); puts_(8,HUDY+28,"ENTER REINICIA",7,2); }
}

/* ---------- jefe final ---------- */
static void die(void);
static void bg_apply(void){ bgcol=(bphase==1)?1:((bphase==2)?2:3); build_bg(bgcol); markall(); }   /* el fondo cambia de color con la fase */
static void boss_reset_pos(void){ u8 i; bx0=22; bdir=-1; bst=0; bjt=0; bjf=0; batk=75; bq=0; bmvc=0; bflash=0; for(i=0;i<4;i++) bp[i].on=0; }
static void clear_playfield(void){ volatile u16*w=(volatile u16*)SCR; long y; short j; for(y=YOFF;y<HUDY;y++) for(j=1;j<57;j++) w[(y<<6)+j]=0; }
static void draw_final_banner(void){
  bigtext(56,64,"FINAL",6,6,2,1);
  bigtext(62,112,"EL SHOGUN",3,5,3,0);
  puts_(80,150,"PREPARATE",7,2);
}
static void draw_victory(void){
  char t[8];
  clear_playfield();
  bigtext(52,44,"VICTORIA",4,6,2,1);
  bigtext(44,100,"EL SHOGUN HA CAIDO",2,5,3,0);
  puts_(36,132,"PUNTOS ",7,3); num(t,score,5); puts_(36+7*12,132,t,6,3);
  puts_(36,158,"MONEDAS ",7,3); num(t,coinstot,3); puts_(36+8*12,158,t,6,3);
  puts_(52,192,"ENTER REINICIA",4,2);
}
static void draw_boss_frame(void){          /* los caracteres chinos del lateral, tambien a la izquierda: marco de la arena */
  u8 n,r,xb,k; short y,x;
  for(n=0;n<5;n++){ y=32+n*34;
    for(r=0;r<24;r++) for(xb=0;xb<3;xb++){ u8 v=CJK[n][r*3+xb];
      for(k=0;k<8;k++) if((v>>(7-k))&1){ x=4+xb*8+k; plot(x+1,y+r+1,3); plot(x,y+r,2); } } }
}
static void load_boss(u8 full){
  short x,y;
  if(full){ score=0; lives=3; coins=0; coinstot=0; }
  nen=0; haskey=1; boss=1;
  for(x=0;x<NPB;x++) pb[x].on=0; for(x=0;x<4;x++) eb[x].on=0;
  for(x=0;x<NSL;x++) sl[x].v=0;
  for(y=0;y<GH;y++) for(x=0;x<32;x++) g[y][x]=(x<3||x>=GW)?'x':' ';      /* columnas 0-2: marco de caracteres (solido) */
  for(x=3;x<GW;x++) g[GH-1][x]='#';                                        /* un suelo largo, sin escaleras ni cuerdas */
  p.x=p.sx=5; p.y=p.sy=13; p.face=1; p.a=0; p.air=0; p.jl=0; p.prone=0; p.swing=0; p.moving=0; fireq=0; firedir=0;
  bphase=1; bhp=10; bshow=0; bkind=0; bt_sig=255; btv[0]=btv[1]=btv[2]=btv[3]=0; bgcol=1;
  theme=12; build_tiles(12); build_bg(1); boss_reset_pos();
  clear_playfield(); draw_final_banner();
  state=3; introc=0; decor=0; vict=0; hud_dirty=1; msg_dirty=1; lab_dirty=1; lvl_last=255;
}
static u8 prect_hit(short x,short y,short w,short h){   /* rectangulo del jugador (de pie, saltando o tumbado) contra otro */
  short px=p.x<<3, py=(p.y<<3)+(p.y<<2)+(p.air?JY[p.air]:0), y0,y1;
  if(p.prone){ y0=py+8; y1=py+10; } else { y0=py; y1=py+11; }
  return x<=px+7&&x+w-1>=px&&y<=y1&&y+h-1>=y0;
}
static void boss_damage(void){
  u8 np,i;
  bhp--; sfx(170,16); score+=300; hud_dirty=1; msg_dirty=1; bflash=30;
  if(bhp<=0){ score+=5000; sfx(5,60); state=4; vict=1; hud_dirty=1; return; }
  np=(bhp>=6)?1:((bhp>=3)?2:3);
  if(np!=bphase){ bphase=np; bst=0; batk=60; bq=0; for(i=0;i<4;i++) bp[i].on=0; btv[0]=btv[1]=btv[2]=btv[3]=0; bt_sig=255; bg_apply(); decor=1; }
  else if(bphase==3){ bst=0; batk=60; }               /* tras el golpe se recupera */
}
static void boss_fire(u8 kind){
  u8 i; s8 d=(p.x<bx0)?-1:1;
  for(i=0;i<4;i++) if(!bp[i].on){ bp[i].kind=kind; bp[i].d=d; bp[i].xf=((d<0)?((bx0<<3)-6):((bx0<<3)+24))<<2; bp[i].on=1; return; }
}
static void boss_tick(void){
  short nx,tgt; u8 r;
  if(bflash) bflash--;
  if(bjt){ if(++bjf>=4){ bjf=0; if(++bjt>=9) bjt=0; } }
  if(bst==0){                                           /* patrulla de lado a lado */
    if(++bmvc>=(bphase==1?6:4)){ bmvc=0; nx=bx0+bdir;
      if(nx<3||nx>25||(nx<=p.x+1&&nx+2>=p.x)){ bdir=-bdir; nx=bx0+bdir; }
      if(nx>=3&&nx<=25&&!(nx<=p.x+1&&nx+2>=p.x)){ bx0=nx; bwalk^=1; } }
    if(bphase<3){
      if(batk) batk--;
      if(!batk&&!bjt){
        if(bphase==1){ boss_fire(bkind); bkind^=1; batk=80; }                       /* fase 1: bajo, alto, bajo... */
        else { r=rnd()&3; if(r<2) boss_fire(r); else { boss_fire(r-2); bq=((r-2)^1)+1; bqt=16; } batk=50; } }  /* fase 2: mezcla */
      if(bq){ if(bqt) bqt--; else { boss_fire(bq-1); bq=0; } }
      if(!bjt&&(rnd()&255)<(bphase==1?2:4)){ bjt=1; bjf=0; }                       /* saltos */
    } else { if(batk) batk--; else { bst=1; bt1=40; btx=p.x; } }                    /* fase 3: prepara la embestida */
  } else if(bst==1){ if(--bt1==0){ bst=2; bmvc=0; } }                               /* aviso parpadeando */
  else if(bst==2){ if(++bmvc>=2){ bmvc=0; bwalk^=1; tgt=btx-1; if(tgt<3) tgt=3; if(tgt>25) tgt=25;
      if(bx0<tgt) bx0++; else if(bx0>tgt) bx0--; else { bst=3; bt1=70; } } }        /* corre hasta donde estabas: si falla, se aturde */
  else { if(--bt1==0){ bst=0; batk=80; } }
}
static void boss_contact(void){
  short bt;
  if(state!=0||!boss||!bshow) return;
  bt=btop();
  if(prect_hit(bx0<<3,bt,24,36)) die();
}

static void load(u8 full){
  short x,y; u8 c; En*e;
  boss=(lvl>=NLEV); if(boss){ load_boss(full); return; }
  bshow=0; for(x=0;x<4;x++) bp[x].on=0;
  nen=0; haskey=0;
  for(x=0;x<NPB;x++) pb[x].on=0; for(x=0;x<4;x++) eb[x].on=0;
  for(x=0;x<NSL;x++) sl[x].v=0;
  for(y=0;y<GH;y++) for(x=0;x<32;x++){ c=(x<GW)?LEVELS[lvl][y][x]:' '; g[y][x]=c;
    if(c=='P'){ p.x=p.sx=x; p.y=p.sy=y; g[y][x]=' '; }
    else if(c=='E'||c=='F'){ e=&en[nen]; e->x=e->sx=x; e->y=e->sy=y; e->dir=e->face=(c=='E')?1:-1;
      e->a=0; e->cd=0; e->dead=0; e->hat=nen&3; nen++; g[y][x]=' '; }
    else if(c=='D'){ doorx=x; doory=y; } }
  p.face=1; p.a=0; p.air=0; p.jl=0; p.prone=0; p.swing=0; p.moving=0; fireq=0; firedir=0;
  if(full){ score=0; lives=3; coins=0; coinstot=0; }
  { u8 th=(lvl<8)?0:lvl-7; if(th!=theme){ theme=th; build_tiles(th); } }
  state=0; markall(); hud_dirty=1; msg_dirty=1; lab_dirty=1;
}
static void die(void){
  u8 i;
  if(state!=0) return;
  if(cheat&&!(p.y>=GH-1||cell(p.x,p.y)=='^')) return;     /* modo dios: nada te mata (salvo caer al vacio, que solo te recoloca) */
  sfx(230,30);
  if(!cheat){ lives--; hud_dirty=1; if(lives<=0){ state=2; msg_dirty=1; return; } }
  p.x=p.sx; p.y=p.sy; p.air=0; p.prone=0;
  for(i=0;i<NPB;i++) pb[i].on=0; for(i=0;i<4;i++) eb[i].on=0;
  for(i=0;i<nen;i++){ en[i].x=en[i].sx; en[i].y=en[i].sy; }
  if(boss) boss_reset_pos();
}
static void hit(void){
  u8 i;
  if(state!=0||p.air) return;
  for(i=0;i<nen;i++) if(!en[i].dead&&en[i].x==p.x&&en[i].y==p.y){ die(); return; }
}
static void player_tick(u8 keys){
  u8 l=(keys&2)!=0, r=(keys&16)!=0, u=(keys&4)!=0, d=(keys&128)!=0, i; short dx;
  p.a++; if(p.swing) p.swing--; if(p.air) p.air--;
  p.moving=(keys&(2|4|16|128|64))!=0;
  if(!p.air&&!supported(p.x,p.y)){ p.y++; p.prone=0; fireq=0; }
  else {
    if(!u) p.jl=0; else { if(!p.jl&&cell(p.x,p.y)!='H'&&!p.air&&solid(p.x,p.y+1)){ dx=l?-1:(r?1:p.face);
      if(cell(p.x,p.y-1)=='-') p.y--;
      else if(cell(p.x+dx,p.y)=='r'&&!solid(p.x,p.y-1)&&!solid(p.x+dx,p.y-1)){ p.x+=dx; p.y--; p.face=dx; p.air=2; l=r=u=d=0; }   /* salta de roca en roca */
      else { p.air=4; sfx(60,10); }                  /* saltar: en el aire no se dispara */
    } p.jl=1; }
    p.prone=d&&cell(p.x,p.y)!='H'&&solid(p.x,p.y+1)&&!p.air;
    if(fireq){                                   /* direccion: la de las flechas pulsadas ahora, o hacia donde mira */
      dx=l?-1:(r?1:p.face);
      if(p.air||p.prone) fireq=0;                /* ni saltando ni agachado: no dispara */
      else if(solid(p.x+dx,p.y)) fireq=0;             /* pegado a una pared: no sale */
      else { for(i=0;i<NPB;i++) if(!pb[i].on) break;
        if(i<NPB){ pb[i].xf=((p.x<<3)+(dx>0?7:0))<<2; pb[i].y=(p.y<<3)+(p.y<<2)+(p.prone?9:(p.air?3:5)); pb[i].d=dx; pb[i].on=1;
          p.face=dx; p.swing=3; fireq=0; sfx(24,8); }
        else fireq--; }                          /* sin hueco libre: se guarda unos instantes en vez de perderse */
    }
    if(l||r){ dx=r?1:-1; p.face=dx; if(!p.prone&&!solid(p.x+dx,p.y)){ p.x+=dx; } }
    else if(u){ if(cell(p.x,p.y)=='H'&&cell(p.x,p.y-1)=='H'){ p.y--; } }
    else if(d){ if(!solid(p.x,p.y+1)){ p.y++; } }
  }
  if(p.y>=GH-1||cell(p.x,p.y)=='^'){ die(); }                             /* foso del suelo: mortal */
  if(cell(p.x,p.y)=='$'){ g[p.y][p.x]=' '; markcell(p.x,p.y); coins++; if(coinstot<999) coinstot++; score+=100; hud_dirty=1; sfx(8,12);
    if(coins>=50){ coins=0; if(lives<99) lives++; } }          /* 50 monedas = una vida */
  if(cell(p.x,p.y)=='k'){ g[p.y][p.x]=' '; markcell(p.x,p.y); haskey=1; sfx(12,24); markcell(doorx,doory); hud_dirty=1; msg_dirty=1; }   /* la llave abre la puerta */
  if(state==0&&haskey&&cell(p.x,p.y)=='D'){ state=1; sfx(6,40); score+=500; hud_dirty=1; msg_dirty=1; }
  hit();
}
static void enemy_tick(void){
  u8 i,j,clear; short dr,c,nx; En*e;
  for(i=0;i<nen;i++){ e=&en[i]; e->a++; if(e->dead) continue;
    if(e->cd) e->cd--;
    else if(e->y==p.y){ dr=(p.x>e->x)?1:((p.x<e->x)?-1:0); clear=dr!=0;
      for(c=e->x+dr;clear&&c!=p.x;c+=dr) if(solid(c,e->y)) clear=0;
      if(clear) for(j=0;j<4;j++) if(!eb[j].on){ e->face=dr;
        eb[j].xf=((e->x<<3)+(dr>0?7:0))<<2; eb[j].y=(e->y<<3)+(e->y<<2)+5; eb[j].d=dr; eb[j].on=1;
        e->cd=12+(rnd()&7); break; } }
    if(!supported(e->x,e->y)){ e->y++; continue; }
    nx=e->x+e->dir;
    if(solid(nx,e->y)||!supported(nx,e->y)){ e->dir=-e->dir; nx=e->x+e->dir; }
    if(!solid(nx,e->y)&&supported(nx,e->y)){ e->x=nx; e->face=e->dir; }
  }
  hit();
}
static void bullet_tick(void){
  u8 i,j,hitp=0; short bx,cx,cy;
  for(i=0;i<NPB;i++) if(pb[i].on){
    pb[i].xf+=pb[i].d*10; bx=pb[i].xf>>2;
    if(bx<0||bx>=224){ pb[i].on=0; continue; }
    cx=bx>>3; cy=rowof[pb[i].y];
    if(solid(cx,cy)){ pb[i].on=0; continue; }
    if(boss&&bshow&&!bflash&&bx+2>=(bx0<<3)&&bx<=(bx0<<3)+23&&pb[i].y+1>=btop()&&pb[i].y-1<=btop()+35){
      pb[i].on=0; if(bphase==3&&bst!=3) continue;          /* fase 3: solo es vulnerable aturdido */
      boss_damage(); continue; }
    for(j=0;j<nen;j++) if(!en[j].dead&&en[j].x==cx&&en[j].y==cy){ en[j].dead=1; sfx(140,14); score+=200; hud_dirty=1; pb[i].on=0; break; }
  }
  for(i=0;i<4;i++) if(eb[i].on){
    eb[i].xf+=eb[i].d*5; bx=eb[i].xf>>2;
    if(bx<0||bx>=224){ eb[i].on=0; continue; }
    cx=bx>>3; cy=rowof[eb[i].y];
    if(solid(cx,cy)){ eb[i].on=0; continue; }
    if(cx==p.x&&cy==p.y&&!p.air&&!p.prone){ hitp=1; eb[i].on=0; }
  }
  for(i=0;i<4;i++) if(bp[i].on){
    bp[i].xf+=bp[i].d*(bphase==1?6:9); bx=bp[i].xf>>2;
    if(bx<0||bx+6>=224){ bp[i].on=0; continue; }
    cx=(bx+3)>>3; cy=bp[i].kind?12:13;
    if(solid(cx,cy)){ bp[i].on=0; continue; }
    if(prect_hit(bx,bp[i].kind?148:164,bp[i].kind?4:6,bp[i].kind?4:3)){ hitp=1; bp[i].on=0; }
  }
  if(hitp) die();
}

int main(void){
  u8 k,pk=0,fc=0,ec=0,cnt=0,r=0,wc=0,par=0,escc=0; short y; long i;
  for(y=0;y<GH*12;y++){ rowof[y]=r; if(++cnt==12){ cnt=0; r++; } }
  build_sprites();
  { volatile u32*q=(volatile u32*)SCR; for(i=0;i<8192L;i++) q[i]=0; }
  draw_border(); load(1); draw_title(); draw_cjk();
  for(;;){
    sync(); k=readkeys(); cheat_scan();
    if(k&8){ if(++escc>=15) break; } else escc=0;   /* ESC: salir al BASIC (hay que mantenerlo pulsado) */
    k&=~8;
    if((k&64)&&!(pk&64)){ fireq=6; firedir=0; }        /* ESPACIO: disparar */
    if(state==0){
      bullet_tick();
      if(boss){ boss_tick(); boss_contact(); }
      if(++fc>=4){ fc=0; player_tick(k); }
      if(++ec>=11){ ec=0; enemy_tick(); }
    } else if(state==3){                              /* aviso FINAL */
      if(++wc>=150){ wc=0; state=0; bshow=1; markall(); decor=1; msg_dirty=1; hud_dirty=1; }
    } else if(state==1&&lvl<NLEV){                  /* puerta cruzada: siguiente nivel solo (1,5 s) */
      if(++wc>=75||((k&1)&&!(pk&1))){ wc=0; lvl++; load(0); }
    } else if((k&1)&&!(pk&1)){ lvl=0; load(1); }
    pk=k;
    if(state!=3) render();
    if(decor){ decor=0; draw_boss_frame(); }
    if(vict){ vict=0; draw_victory(); }
    if(hud_dirty) draw_counters();
    if(msg_dirty) draw_msg();
  }
  return 0;
}
