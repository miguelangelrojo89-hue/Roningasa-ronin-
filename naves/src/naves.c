/* ALAS DE RONIN - Sinclair QL (68008, MODE 8, 256x256). Port del prototipo de ../prototipo/juego.js.
   25 fotogramas/s. Se dibuja en un bufer de 128x208 bytes (la zona de vuelo) y solo se llevan a la
   pantalla los rectangulos que han cambiado, justo despues del barrido: sin parpadeo.
   Teclado, sonido, letras y truco vienen del Ronin (src/juego/game.c). */
typedef unsigned char u8; typedef signed char s8;
typedef unsigned short u16; typedef unsigned long u32;
#ifdef Q128                                   /* QL sin ampliar: dibujos comprimidos, menu dentro del juego y nada de disco */
#include "datos128.h"
#else
#include "datos.h"
#endif
#define SCR ((u8*)0x20000L)
#define X0 20
#define X1 236
#define Y0 28
#define Y1 236
#define ALTO 208
enum { NEGRO, AZUL, ROJO, MAGENTA, VERDE, CIAN, AMARILLO, BLANCO };

/* ---------- rutinas.S ---------- */
extern void rect(void*dst,const void*src,u16 pal,u16 filas,u16 salto);
extern void relleno(void*dst,u16 pal,u16 filas,u32 col);
extern void mascara(void*dst,const void*src,u16 pal,u16 filas);
extern void blanco(void*dst,const void*src,u16 pal,u16 filas);
extern void vborra(void*dst,u16 filas), vpinta(void*dst,u16 filas,u16 col), vcopia(void*dst,const void*src,u16 filas);
extern void murofila(void*dst,u32 dib,u16 veces), rayo(void*dst,u16 filas);
extern u32 gancho[2]; extern volatile u16 tics; extern u8 __image_end[]; extern u16 estad[]; extern u32 record;

/* ---------- QDOS ---------- */
/* Las ROM originales destruyen D5 y D7 en la orden IPC (Minerva no): se guarda todo lo que usa el compilador */
#define GUARDA "movem.l %%d4-%%d7/%%a4-%%a6,-(%%sp)\n\t"
#define REPON "\n\tmovem.l (%%sp)+,%%d4-%%d7/%%a4-%%a6"
#define REGS "d0","d1","d2","d3","a0","a1","a2","a3","memory","cc"
static u8 ipc_cmd[8] __attribute__((aligned(2)))={9,1,0,0,0,0,1,2};      /* KEYROW */
static u8 ipc_snd[16] __attribute__((aligned(2)))={10,8,0,0,0xAA,0xAA,0,0,0,0,0,0,0,0,1};  /* BEEP. El 1 final = sin respuesta: con 0 la ROM pide 4 bits que el 8049 no manda y se descoloca la siguiente lectura del teclado */
static void ipc(void*c){ asm volatile("move.l %0,%%a3\n\t" GUARDA "moveq #0x11,%%d0\n\ttrap #1" REPON::"a"(c):REGS); }
static u8 keyrow(u8 fila){
  u32 r; ipc_cmd[6]=fila;
  asm volatile("move.l %1,%%a3\n\t" GUARDA "moveq #0x11,%%d0\n\ttrap #1" REPON "\n\tmove.l %%d1,%0":"=d"(r):"a"(ipc_cmd):"d0","d1","d2","d3","a0","a1","a2","a3","memory","cc");
  return (u8)r;
}
static void suelta(void){ asm volatile(GUARDA "moveq #8,%%d0\n\tmoveq #-1,%%d1\n\tmoveq #1,%%d3\n\tsuba.l %%a1,%%a1\n\ttrap #1" REPON:::REGS); }
static void enlaza(u8 si){
  if(si) asm volatile("move.l %0,%%a0\n\t" GUARDA "moveq #0x1c,%%d0\n\ttrap #1" REPON::"a"(gancho):REGS);
  else asm volatile("move.l %0,%%a0\n\t" GUARDA "moveq #0x1d,%%d0\n\ttrap #1" REPON::"a"(gancho):REGS);
}
#ifdef Q128
/* La memoria del QL sin ampliar es mas lenta (la comparte con la pantalla). El juego avanza siempre 25 pasos por segundo;
   si el dibujo se retrasa se dan dos o tres pasos seguidos y se pinta una sola vez: menos suave, pero nunca mas lento. */
#define NEST 17
#define DOSASTROS(n) ((n)<2)
#define NPART 18
static u16 ult; static u8 pasos,cuadro,rep;               /* rep: este paso es de los que no se pintan ni leen teclas */
static __attribute__((noinline)) void sincro(void){
  u16 d=tics-ult; estad[2]++; if(d>estad[4]) estad[4]=d; if(d>=4) estad[3]++;
  while((u16)(tics-ult)<2) suelta();
  d=(u16)(tics-ult)>>1; ult+=d<<1; pasos=d>3?3:d;
}
#else
#define NEST 34
#define DOSASTROS(n) 1
#define NPART 40
#define cuadro reloj2
static u16 ult;
static __attribute__((noinline)) void sincro(void){                    /* espera al segundo barrido (25 fotogramas/s) */
  u16 d=tics-ult; estad[2]++; if(d>estad[4]) estad[4]=d;
  if(d>=4){ estad[3]++; ult=tics; return; }                /* demasiado tarde: se pierde el paso */
  while((u16)(tics-ult)<2) suelta();
  ult+=2;                                                  /* con 3 barridos se recupera en el siguiente */
}
#endif
/* Sonido: SON_PASO (datos.h) lleva los efectos numerados como en sonidos/sonidos_bas. Un solo canal: manda la prioridad. */
static const u8*snd; static u8 snd_pasos,snd_t,snd_pri;
/* El disparo (efecto 5) va aparte. Suena siempre salvo con avisos (prioridad 4 o mas); si hay una explosion suena solo su
   comienzo (4 tics) y la explosion se vuelve a mandar con lo que le queda. Balas y tocados, solo con el canal libre. */
static u8 ti_t,ti_pide,exp_k,exp_vuelve; static u16 ti_tic; static const u8*exp_p;
static void son(u8 n,u8 pri){
  if(pri==1){ if(snd_pri<4) ti_pide=1; return; }
  if(pri==2&&(snd_pri||ti_t||ti_pide)) return;
  if(pri>=snd_pri){ snd=SON_PASO[SON_INI[n]]; snd_pasos=SON_INI[n+1]-SON_INI[n]; snd_t=0; snd_pri=pri; exp_p=0; exp_vuelve=0; if(pri>3) ti_pide=ti_t=0; }
}
static void beep(const u8*p){ u8 i; for(i=0;i<8;i++) ipc_snd[6+i]=p[i]; }
static void suena(void){                                         /* una vez por fotograma */
  if(ti_t) ti_t--;
  if(exp_p&&exp_k<30) exp_k++;
  if(ti_pide){ ti_pide=0; ti_t=3; ti_tic=tics; beep(SON_PASO[SON_INI[5]]); ipc(ipc_snd); if(exp_p) exp_vuelve=1; if(snd_pri==2) snd_pri=0; }
  if(ti_t&&(u16)(tics-ti_tic)<4&&snd_pri<4) return;             /* 80 ms de laser asegurados */
  if(snd_pri&&!(snd_t&&--snd_t)){
    if(!snd_pasos) snd_pri=0;
    else { beep(snd); exp_p=snd_pri==3?snd:0; exp_k=0; exp_vuelve=0; snd_t=snd[8]; snd+=9; snd_pasos--; ipc(ipc_snd); return; }
  }
  if(exp_vuelve){ const volatile u8*e=exp_p; u16 gx,t; u8 g; short q; exp_vuelve=0;   /* volatile: sin el, gcc junta dos bytes en una palabra impar y el 68000 se cuelga */
    q=e[5]; q=(q<<8|e[4])-917*exp_k;                              /* 917 unidades de 43,6 us = 40 ms */
    if(q>500){ gx=e[3]; gx=gx<<8|e[2]; g=e[6]>>4;
      beep(exp_p); ipc_snd[10]=q; ipc_snd[11]=q>>8;
      if(g<8){ t=e[0]+(u16)((u16)(917*exp_k)/gx)*g; if(t<e[1]) ipc_snd[6]=t; }     /* sigue desde el tono en que iba */
      ipc(ipc_snd); } else exp_p=0; }
}
static void calla(void){ snd_pri=snd_pasos=snd_t=ti_t=ti_pide=exp_vuelve=0; exp_p=0; }
#define S_TIRO son(5,1)
#define S_BALA son(nivel<3?3:1,2)                                /* disparan los enemigos */
#define S_TOCA son(17,2)                                         /* tocado, pero aguanta */
#define S_BJEFE son(nivel==FINAL?7:13,2)
#define S_ENE(t) son(PUM[t],3)
#define S_PUM son(14,3)
#define S_ALARMA son(11,4)
#define S_WARP son(9,4)
#define S_RAYO son(15,4)
#define S_VIDA son(19,5)
#define S_GOLPE son(8,6)
#define S_TORRETA son(12,6)
#define S_FASE son(16,6)
#define S_JEFE son(20,6)
static const u8 PUM[6]={6,2,10,4,14,18};                         /* cada tipo de enemigo estalla a su manera */

/* ---------- tablas del juego (las del prototipo) ---------- */
typedef struct{ u8 tipo,pat,n,x; s8 d; u8 sep; } Ola;
typedef struct{ const char*nombre,*jefe; u8 lad,junta,astro,mapa[8],vida; Ola ola[8]; } Nivel;
#define IGUAL {0,1,2,3,4,5,6,7}
#define FINAL 6
static const Nivel NIV[7]={
 {"MURALLA ROJA","KAMAKIRI",ROJO,NEGRO,0,IGUAL,18,{{0,0,5,100,1,120},{0,3,5,70,1,110},{1,1,5,120,1,90},{0,7,6,120,1,120},{0,5,5,60,1,90},{1,1,5,90,1,90},{0,2,5,150,1,150},{1,0,6,130,-1,140}}},
 {"MAR DE HIELO","KABUTO",CIAN,AZUL,3,{0,1,5,1,4,5,7,7},24,{{1,0,6,90,1,110},{0,5,6,50,1,80},{2,4,5,120,1,170},{1,7,6,120,1,110},{3,2,6,80,-1,150},{0,1,5,140,1,70},{2,3,5,100,1,130},{1,5,6,80,-1,120}}},
 {"SELVA NEGRA","KUMO",VERDE,NEGRO,1,{0,1,3,2,4,5,6,7},30,{{3,3,6,100,1,110},{2,4,6,120,1,170},{5,6,4,120,1,90},{3,2,6,150,1,140},{4,4,3,120,1,160},{1,7,8,120,1,120},{5,1,5,120,1,80},{2,0,6,120,1,140}}},
 {"TEMPLO PURPURA","HANNYA",MAGENTA,AZUL,2,{0,2,3,1,5,5,6,7},36,{{5,1,5,120,1,70},{4,3,4,110,1,130},{3,7,8,120,1,120},{2,4,7,120,1,180},{1,2,7,80,-1,140},{5,6,5,120,1,90},{4,5,4,60,1,110},{3,0,8,120,1,150}}},
 {"FORJA SOLAR","RYU",AMARILLO,ROJO,4,{0,2,6,2,4,7,6,7},42,{{3,2,7,150,1,130},{5,6,5,120,1,70},{4,4,5,120,1,180},{2,7,8,120,1,120},{1,5,8,50,1,90},{5,1,7,120,1,80},{4,0,5,120,1,120},{3,3,8,100,-1,140}}},
 {"PUERTA BLANCA","TENGU",BLANCO,AZUL,5,{0,1,7,1,5,3,6,7},50,{{5,6,6,120,1,70},{2,2,8,90,1,140},{4,4,6,120,1,170},{3,5,8,70,-1,90},{1,7,8,120,1,100},{4,3,6,120,1,130},{5,1,7,120,1,70},{2,4,8,120,1,190}}},
 {"NAVE NODRIZA","NODRIZA",MAGENTA,ROJO,6,IGUAL,180,{{0}}}};
static const u8 T_VIDA[6]={1,1,2,1,4,1}; static const u16 T_PTS[6]={100,120,200,150,400,180};
static const u8 TIRO[3][7]={{1,1,3,9,10,18,12},{4,6,8,16,14,24,16},{9,12,15,24,22,34,24}};
static const u8 D_BALA[3]={40,48,60},D_ESP[3]={14,6,0},D_VIDAS[3]={5,3,3};
#ifdef Q128
#define OLAN (o->n>4?4:o->n)                  /* como mucho cuatro naves por oleada */
#define ESCOLTA 0
#define NBALA (nivel==FINAL?6:8)                 /* balas enemigas a la vez */
#else
#define OLAN o->n
#define ESCOLTA 2
#define NBALA 8
#endif
static const u8 SEP[8]={9,0,9,8,0,8,14,9};

/* ---------- estado ---------- */
enum { INTRO, JUEGO, LIMPIO, FIN, VICTORIA };
typedef struct{ u8 on,tipo,pat,k,n,x0; s8 d,v; u8 bl; short t,x,y,ys; } Ene;
typedef struct{ u8 on; short x,y,vx,vy; } Bala;
typedef struct{ u8 v,g,np; short x,y,vx,vy; u16 po; } Part;
static Ene ene[8]; static Bala balas[8],tiros[5]; static Part part[NPART]; static u8 ip,pvivas,phubo;
static struct{ short x,y,muerta; s8 pose,emp; u8 cad,inv,viva,bl; } nave;
static struct{ u8 on,fin,fase,bl,inv,rayo,muere,n,sep,esc,sale,par,rayos; short x,y,w,h,t,v,max,cad,iz,de,rx; } J;
static u8 estado,dif,nivel,ola,warp,muroY,marcoF,dios,reloj2,k1,kp,k5,k6,c5,c6,cidx; static s8 vidas;
static short reloj,espOla; static u32 puntos,proxVida;
static u8 kiz,kde,ksu,kba,kti;
static u16 semilla=0xACE1;
static u16 rnd(void){ semilla^=semilla<<7; semilla^=semilla>>9; semilla^=semilla<<8; return semilla; }
#define sen(a) ((short)SEN[(u8)(a)])
#define cos_(a) ((short)SEN[(u8)((a)+64)])
static short ab(short a){ return a<0?-a:a; }
static short sg(short a){ return a<0?-1:a>0; }
static short lim(short a,short b,short c){ return a<b?b:a>c?c:a; }
static u8 angulo(short dx,short dy){         /* 32 direcciones, sin arcotangente */
  short ax=ab(dx),ay=ab(dy),i,q; short mn=ax<ay?ax:ay,mx=ax<ay?ay:ax;
  q=mx?(mn<<6)/mx:0; i=q<7?0:q<20?1:q<35?2:q<53?3:4;
  if(ay>ax) i=8-i; if(dx<0) i=16-i; if(dy<0) i=-i; return (u8)(i<<3);
}

/* ---------- sprites pre-desplazados ---------- */
typedef struct{ u16*d[4]; u8 pal,alto; } Spr;
/* Desplazamientos que se guardan de cada dibujo: 1 = los cuatro, 2 = solo pares, 4 = uno (de cuatro en cuatro puntos).
   En 128 K la nave se mueve siempre de 4 en 4 y la nodriza se coloca en multiplos de 4: unos 7 KB menos. */
#ifdef Q128
enum { PASON=4, PASOE=2, PASOC=4 };
#define NX0 X0
#define NX1 (X1-16)
#else
enum { PASON=1, PASOE=1, PASOC=2 };
#define NX0 (X0+1)
#define NX1 (X1-17)
#endif
static u8 *BUF,*bolsa,*bolsaNivel;
static Spr sNave[3],sFuego[3],sEne[6][2],sJefe,sShogun,sParte[4],sBala[2],sTiro;
static u16 TC[4][8];                         /* color c en el pixel j de la palabra */
static const u16 KM[4]={0xFFFF,0x3F3F,0x0F0F,0x0303};
#ifdef Q128
static const u8*zp; static u8 anillo[256],zi,zn,zo,zt;
static u8 saca(void){                        /* siguiente byte de un dibujo comprimido (ver gen_datos.py) */
  u8 v; if(!zn){ zt=*zp++; if(zt&128){ zn=zt-125; zo=*zp++; } else zn=zt+1; }
  zn--; v=zt&128?anillo[(u8)(zi-zo-1)]:*zp++; anillo[zi++]=v; return v;
}
#define ABRE(d) zp=d; zn=0
#define SACA saca()
#else
#define ABRE(d) const u8*p=d
#define SACA *p++
#endif
static void empaqueta(Spr*s,const Raw*r,const u8*mapa,u8 paso,u8 opaco){
  /* paso: 1 = 4 desplazamientos, 2 = solo pares, 4 = ninguno. opaco: sin mascara */
  u16 m0[30],d0[30]; u8 np=(r->w+(4-paso)+3)>>2,wp=(r->w+3)>>2,par=np&~1,y,i,j,k,q; u16*o[4];
  u16 fila=(u16)np<<(opaco?0:1), total=fila*r->h; ABRE(r->d);
  s->pal=np; s->alto=r->h;
  for(k=0;k<4;k+=paso){ s->d[k]=o[k]=(u16*)bolsa; bolsa+=(u32)total<<1; }
  if(paso==2){ s->d[1]=s->d[0]; s->d[3]=s->d[2]; } else if(paso==4) s->d[1]=s->d[2]=s->d[3]=s->d[0];
#ifdef Q128
  u16 tm[16],td[16]; for(i=0;i<16;i++){ tm[i]=i&8?0:0xC0C0; td[i]=i&8?0:TC[0][mapa?mapa[i]:i]; }
#endif
  for(y=0;y<r->h;y++){
    for(i=0;i<np;i++){ u16 m=0,d=0;
      if(i<wp) for(j=0;j<4;j+=2){ if((u8)((i<<2)+j)>=r->w) break; q=SACA;
#ifdef Q128
        { u16 a=tm[q>>4]|(tm[q&15]>>2),b=td[q>>4]|(td[q&15]>>2); if(j){ m|=a>>4; d|=b>>4; } else { m=a; d=b; } } }
#else
        if(!(q&0x80)){ m|=0xC0C0>>(j<<1); d|=TC[j][mapa?mapa[q>>4]:q>>4]; }
        if(!(q&8)){ m|=0x3030>>(j<<1); d|=TC[j+1][mapa?mapa[q&7]:q&7]; } }
#endif
      m0[i]=m; d0[i]=d; }
    for(k=0;k<4;k+=paso){ u16*w=o[k],pm=0,pd=0,km=KM[k]; u8 s1=k<<1,s2=8-s1;
      for(i=0;i<np;i++){ u16 m=((m0[i]>>s1)&km)|((pm<<s2)&~km), d=((d0[i]>>s1)&km)|((pd<<s2)&~km);
        pm=m0[i]; pd=d0[i];
        if(opaco) w[i]=d;
        else if(i<par){ u8 b=((i>>1)<<2)+(i&1); w[b]=~m; w[b+2]=d; }
        else { w[i<<1]=~m; w[(i<<1)+1]=d; } }
      o[k]=w+fila; }
  }
}

/* ---------- rectangulos ---------- */
typedef struct{ u8 on,pal,alto; short c,y; } Rec;       /* c = palabra (0-63), y = fila del bufer */
enum { R_J, R_P, R_RAYO=R_P+3, R_E, R_N=R_E+8, R_F, R_T, R_B=R_T+5, NR=R_B+8 };
static Rec act[NR],ant[NR];
static u8 hueco0,hueco1;                                 /* filas del bufer tapadas por un mensaje */
#define EN(c,y) (BUF+((u16)(y)<<7)+((c)<<1))
static struct{ u8 on,pal,alto,cambia; short c,y,ya; const u16*d; } A; static short astroT;
static Spr sAstro[2];
static Rec M; static short Mx,My; static u8 Mya;          /* nodriza: opaca, forma parte del fondo */
static void trozo(const Rec*r,short tc,short ty,short tp,short ta,const u16*d){   /* la parte de un dibujo opaco que cae en r */
  short a=r->c>tc?r->c:tc,b=r->c+r->pal,y=r->y>ty?r->y:ty,z=r->y+r->alto;
  if(b>tc+tp) b=tc+tp; if(z>ty+ta) z=ty+ta;
  if(a<b&&y<z) rect(EN(a,y),d+(u16)(y-ty)*tp+(a-tc),b-a,z-y,(tp-(b-a))<<1);
}
static void jefeEn(const Rec*r){ if(M.on&&r->y<My-Y0+48) trozo(r,Mx>>2,My-Y0,sJefe.pal,sJefe.alto,sJefe.d[Mx&3]); }
static void fondo(const Rec*r){                          /* repone negro, astro y nodriza */
  relleno(EN(r->c,r->y),r->pal,r->alto,0);
  if(A.on&&r->y<A.y+A.alto&&r->y+r->alto>A.y) trozo(r,A.c,A.y,A.pal,A.alto,A.d);
  jefeEn(r);
}
#ifdef Q128
__attribute__((always_inline)) inline
#endif
static void copia2(short c,short y,short p,short z){ if(z>y){ u16 o=((u16)y<<7)+(c<<1); rect(SCR+((u32)Y0<<7)+o,BUF+o,p,z-y,128-(p<<1)); } }
static void copia(short c,short y,short p,short h){      /* bufer -> pantalla, sin pisar muros ni mensaje */
  short z=y+h; if(c<5){ p-=5-c; c=5; } if(c+p>59) p=59-c; if(p<=0) return;
  if(y<0) y=0; if(z>ALTO) z=ALTO;
  if(hueco1&&z>hueco0&&y<hueco1){ copia2(c,y,p,hueco0); copia2(c,hueco1,p,z); } else copia2(c,y,p,z);
}
static void pon(u8 i,const Spr*s,short x,short y,u8 modo){   /* modo 0 mascara, 1 blanco, 2 opaco */
  Rec*r=&act[i]; short h=s->alto,salto=0; const u16*src;
  y-=Y0; if(y<0){ salto=-y; h+=y; y=0; } if(y+h>ALTO) h=ALTO-y; if(h<=0) return;
  if(x<0) x=0; if(x>240) x=240;
  r->on=1; r->c=x>>2; r->y=y; r->pal=s->pal; r->alto=h;
  src=s->d[x&3]+(u16)salto*(modo==2?s->pal:s->pal<<1);
  if(modo==2) rect(EN(r->c,y),src,s->pal,h,0); else if(modo) blanco(EN(r->c,y),src,s->pal,h); else mascara(EN(r->c,y),src,s->pal,h);
}
/* ---------- dibujo directo en pantalla: marco, letras, barras ---------- */
static void linea(short x,short y,short w,u8 c){
  u16*p=(u16*)(SCR+((u32)y<<7)+((x>>2)<<1)),lleno=TC[0][c]|TC[1][c]|TC[2][c]|TC[3][c];
  short j=x&3; if(w<=0) return;
  if(j){ u16 m=0; while(j<4&&w){ m|=0xC0C0>>(j<<1); j++; w--; } *p=(*p&~m)|(lleno&m); p++; }
  while(w>=4){ *p++=lleno; w-=4; }
  if(w){ u16 m=0; for(j=0;j<w;j++) m|=0xC0C0>>(j<<1); *p=(*p&~m)|(lleno&m); }
}
static void caja(short x,short y,short w,short h,u8 c){ while(h-->0) linea(x,y++,w,c); }
static u16 glifo(char ch){ return ch>=32&&ch<=90?FUENTE[ch-32]:0; }
static void letra(short x,short y,char ch,u8 c,u8 e,u8 brillo){
  u16 b=glifo(ch); u8 r,k; if(!b) return;
  for(r=0;r<5;r++,y+=e) for(k=0;k<3;k++,b<<=1) if(b&0x4000){ if(brillo) linea(x+k*e,y,1,BLANCO); else caja(x+k*e,y,e,e,c); }
}
static void grande(short y,const char*t,u8 e,u8 c1,u8 c2){    /* titulo del Ronin: sombra, relleno y brillo */
  short n=0,x,i,s=(e+1)>>1; while(t[n]) n++;
  x=128-((n*4*e-e)>>1);
  for(i=0;i<n;i++) letra(x+i*4*e+s,y+s,t[i],c2,e,0);
  for(i=0;i<n;i++) letra(x+i*4*e,y,t[i],c1,e,0);
  for(i=0;i<n;i++) letra(x+i*4*e,y,t[i],0,e,1);
}
#ifdef Q128
static void centro(short y,const char*t,u8 c){                  /* letra doble, dos palabras por fila: mucho mas rapida */
  short n=0; u16*p; while(t[n]) n++; p=(u16*)(SCR+((u32)y<<7)+((32-n)<<1));
  for(;*t;t++,p+=2){ u16 b=glifo(*t),v,w; u16*o=p; u8 r;
    for(r=0;r<5;r++){ v=w=0; if(b&0x4000) v=TC[0][c]|TC[1][c]; if(b&0x2000) v|=TC[2][c]|TC[3][c]; if(b&0x1000) w=TC[0][c]|TC[1][c]; b<<=3; o[0]=o[64]=v; o[1]=o[65]=w; o+=128; } }
}
#else
static void centro(short y,const char*t,u8 c){ short n=0,x; while(t[n]) n++; x=128-((n*8-2)>>1); for(;*t;t++,x+=8) letra(x,y,*t,c,2,0); }
#endif
static void txt(short x,short y,const char*t,u8 c){             /* letra pequena: una palabra por fila (x multiplo de 4) */
  for(;*t;t++,x+=4){ u16 b=glifo(*t),v; u8 r; u16*p=(u16*)(SCR+((u32)y<<7)+((x>>2)<<1));
    for(r=0;r<5;r++){ v=0; if(b&0x4000) v=TC[0][c]; if(b&0x2000) v|=TC[1][c]; if(b&0x1000) v|=TC[2][c]; b<<=3; *p=v; p+=64; } }
}
static void cifras(char*o,u32 n,u8 d){ static const u32 P[6]={100000,10000,1000,100,10,1}; u8 i; if(n>999999) n=999999; for(i=6-d;i<6;i++){ char c='0'; while(n>=P[i]){ n-=P[i]; c++; } *o++=c; } *o=0; }
static void marco(u8 c){
  short y; u16 a=TC[0][c]|TC[1][c],b=a>>4,*p=(u16*)SCR; u32 l=((u32)(a|b)<<16)|(a|b);
  relleno(SCR,64,2,l); relleno(SCR+(254L<<7),64,2,l);
  for(y=2,p+=128;y<254;y++,p+=64){ p[0]=(p[0]&0x0F0F)|a; p[63]=(p[63]&0xF0F0)|b; }
}
static u32 vPts,vRec; static u8 vVid; static short vBar; static u8 vFase;
static void num(short x,u32 n,u32*v){                           /* solo repinta las cifras que cambian */
  char a[8],b[8],c[2]; u8 i; if(n==*v) return; cifras(a,n,6);
  if(*v==0xFFFFFFFF) b[0]=b[1]=b[2]=b[3]=b[4]=b[5]=0; else cifras(b,*v,6);
  *v=n; c[1]=0; for(i=0;i<6;i++) if(a[i]!=b[i]){ c[0]=a[i]; txt(x+i*4,240,c,AMARILLO); }
}
static void pie(void){ caja(4,247,248,5,NEGRO); txt(8,247,J.on&&J.esc?"SHOGUN":J.on?NIV[nivel].jefe:NIV[nivel].nombre,CIAN); vBar=-1; }
static void marcador(void){
  char t[4]; u8 v=dios?200:vidas<0?0:vidas;
  num(36,puntos,&vPts); num(212,record,&vRec);
  if(v!=vVid){ vVid=v; txt(96,240,"    ",0); if(dios) txt(96,240,"DIOS",AMARILLO); else { cifras(t,v,2); txt(96,240,t,AMARILLO); } }
  if(J.on){ const char*n=J.esc?"SHOGUN":NIV[nivel].jefe; short x=12,w,b; while(*n++) x+=4; w=248-x; b=J.v<=0?0:((u16)J.v*(u16)w+J.max-1)/(u16)J.max;    /* sin signo: 225 x 208 no cabe en 15 bits */
    if(vBar<0||vFase!=J.fase){ u8 c=J.fin?(J.fase==1?VERDE:J.fase==2?AMARILLO:ROJO):ROJO; caja(x,247,w,5,AZUL); caja(x,247,b,5,c);
      if(J.fin){ caja(x+w/3,247,1,5,BLANCO); caja(x+w*2/3,247,1,5,BLANCO); } }
    else if(b<vBar) caja(x+b,247,vBar-b,5,AZUL);
    vBar=b; vFase=J.fase; }
}
static u32 LAD[12];
static void tablero(void){                                       /* pantalla completa al empezar un nivel */
  u8 i,j; relleno(SCR,64,256,0); marco(BLANCO);
  grande(6,"ALAS DE RONIN",3,AMARILLO,ROJO); linea(4,26,248,BLANCO); linea(4,237,248,BLANCO);
  txt(8,240,"PUNTOS",BLANCO); txt(72,240,"VIDAS",BLANCO); txt(124,240,"NIVEL",BLANCO); txt(184,240,"RECORD",BLANCO);
  { char t[2]; t[0]='1'+nivel; t[1]=0; txt(148,240,nivel==FINAL?"FINAL":t,AMARILLO); }
  for(i=0;i<12;i++){ u32 a=0; for(j=0;j<8;j++){ u8 c=LADRILLO[i][j]?NIV[nivel].lad:NIV[nivel].junta; if(j==4) a<<=16; a|=TC[j&3][c]; } LAD[i]=a; }
  vPts=vRec=0xFFFFFFFF; vVid=255; pie(); marcador();
}
static void muros(u8 paso){                                       /* solo las filas del dibujo que cambian */
  u8 i,y,todo=paso!=2; muroY+=paso; if(muroY>=12) muroY-=12;
  for(i=0;i<12;i++){ if(!todo&&LAD[i]==LAD[i<10?i+2:i-10]) continue;
    y=i+muroY; if(y>=12) y-=12; murofila(SCR+((u32)(Y0+y)<<7)+2,LAD[i],y<4?18:17); }
}
static void mensaje(short y,short h){ if(hueco1){ u8 a=hueco0,b=hueco1; hueco1=0; copia(5,a,54,b-a); } if(h){ hueco0=y-Y0; hueco1=hueco0+h; relleno(SCR+((u32)y<<7)+10,54,h,0); } }

/* ---------- estrellas ---------- */
typedef struct{ u16 b,o,po,col,vel; u8 n,pn,capa,nada; } Est;   /* lo comparte rutinas.S: 14 bytes */
extern void estborra(Est*,void*buf,u16 n), estpinta(Est*,void*buf,u16 n), estcopia(Est*,void*buf,void*scr,u16 n);
static Est est[NEST];                                      /* 14 lentas, 12 medias, 8 rapidas */
static const u8 COLE[2][3]={{AZUL,CIAN,BLANCO},{AZUL,MAGENTA,AMARILLO}};
static void nuevasEst(void){ u8 i; Est*s=est; for(i=0;i<NEST;i++,s++){ s->capa=i<NEST*7/17?0:i<NEST*13/17?1:2; s->vel=128<<s->capa; s->n=s->pn=0; s->col=TC[rnd()&3][COLE[nivel==1||nivel==3][s->capa]]; s->b=((rnd()%ALTO)<<7)+((5+rnd()%54)<<1); } }
static void warpEst(void){                               /* estrellas estiradas */
  u8 i; Est*s=est; short l=warp<47-warp?warp:47-warp; if(l>14) l=14;
  for(i=0;i<NEST;i++,s++){ short n=l+1,y; u16 b=s->b+(s->vel<<2);
    if(b>=26624){ b-=26624; b=(b&0xFF80)+((5+rnd()%54)<<1); } s->b=b;
    if(s->capa) n+=l; if(s->capa==2) n+=l; y=(b>>7)-n+1; if(y<0){ n+=y; y=0; } s->o=((u16)y<<7)+(b&127); s->n=n; vpinta(BUF+s->o,n,s->col); }
}
static u8 fueWarp;
static void borraEst(void){ u8 i; Est*s=est; if(!fueWarp){ estborra(est,BUF,NEST); return; }
  for(i=0;i<NEST;i++,s++){ s->po=s->o; s->pn=s->n; if(s->n) vborra(BUF+s->o,s->n); } }
static void pintaEst(void){ if(warp){ warpEst(); return; }
  if(cuadro&1){ u8 i; Est*s=est; for(i=0;i<NEST*7/17;i++,s++) s->vel=0; estpinta(est,BUF,NEST); for(i=0,s=est;i<NEST*7/17;i++,s++) s->vel=128; } else estpinta(est,BUF,NEST); }
static void copiaCol(u16 o,u8 n){
  if(n==255) n=1;
  short y=o>>7; u8*d=SCR+((u32)Y0<<7)+o;
  if(!hueco1||y>=hueco1||y+n<=hueco0){ if(n==1) *(u16*)d=*(u16*)(BUF+o); else vcopia(d,BUF+o,n); return; }
  while(n--){ if(y<hueco0||y>=hueco1) *(u16*)d=*(u16*)(BUF+o); y++; d+=128; o+=128; }
}

/* ---------- explosiones ---------- */
static void explota(short x,short y,u8 n,u8 f){
  pvivas=1; while(n--){ Part*p=&part[ip]; u8 a=rnd(); short v=8+(rnd()&31)*f; if(++ip==NPART) ip=0;
    p->x=x<<4; p->y=y<<4; p->vx=(cos_(a)*v)>>6; p->vy=(sen(a)*v)>>6; p->v=10+(rnd()&7); p->g=f>1||(rnd()&1); }
}
static void pintaPart(void){
  u8 i; Part*p=part; short x,y; pvivas=0;
  for(i=0;i<NPART;i++,p++) if(p->v){ u8 c; u16 m,v,*w;
    pvivas=1; p->v--; p->x+=p->vx; p->y+=p->vy; x=p->x>>4; y=(p->y>>4)-Y0; if(x<X0||x>=X1||y<0||y>ALTO-2){ p->v=0; continue; }
    c=p->v>12?BLANCO:p->v>8?AMARILLO:p->v>4?ROJO:MAGENTA;
    p->po=((u16)y<<7)+((x>>2)<<1); w=(u16*)(BUF+p->po);
    if(p->g){ x&=2; m=0xF0F0>>(x<<1); v=TC[x][c]|TC[x+1][c]; *w=(*w&~m)|v; w[64]=(w[64]&~m)|v; p->np=2; }
    else { x&=3; *w=(*w&~(0xC0C0>>(x<<1)))|TC[x][c]; p->np=1; } }
}

/* ---------- partida ---------- */
static void suma(u16 n){ puntos+=n; if(puntos>=proxVida){ proxVida+=10000; if(vidas<9) vidas++; S_VIDA; } if(puntos>record) record=puntos; }
static void bala(short x,short y,u8 a,u8 v){ Bala*b=balas; u8 i; for(i=0;i<NBALA;i++,b++) if(!b->on){ b->on=1; b->x=x<<4; b->y=y<<4; b->vx=(cos_(a)*v)>>7; b->vy=(sen(a)*v)>>7; return; } }
static void apunta(short x,short y,u8 recto,u8 extra){ bala(x,y,recto?64:angulo(nave.x+8-x,nave.y+8-y),D_BALA[dif]+nivel*2+extra); }
static void abanico(short x,short y,u8 n,u8 paso,u8 a){ short i; for(i=0;i<n;i++) bala(x,y,a+(((i*2-n+1)*paso)>>1),D_BALA[dif]+nivel); }
static void golpe(void){
  if(nave.inv||!nave.viva||estado!=JUEGO) return;
  marcoF=8; S_GOLPE; nave.bl=6; if(dios){ nave.inv=20; return; }
  explota(nave.x+8,nave.y+8,24,2); nave.viva=0; nave.muerta=35; vidas--;
}
static u8 lanzaOla(const Ola*o){
  u8 i,k=0,libres=0; Ene*e; for(i=0;i<8;i++) libres+=!ene[i].on; if(libres<o->n) return 0;
  for(i=0,e=ene;i<8&&k<OLAN;i++,e++) if(!e->on){ e->on=1; e->tipo=o->tipo; e->pat=o->pat; e->k=k; e->n=OLAN; e->x0=o->x; e->d=o->d; e->t=-(short)k*SEP[o->pat]; e->x=e->y=-40; e->v=T_VIDA[o->tipo]; e->bl=0; k++; }
  return 1;
}
static void mueveEnemigo(Ene*e){
  short t=e->t++,k=e->k,d=e->d,x0=e->x0,m,u; const short S=Y0-14; if(t<0) return;
  switch(e->pat){
  case 0: u=(sen(t*4)*44)>>7; e->x=x0+(d<0?-u:u); e->y=S+2*t; break;
  case 1: m=k-(e->n>>1); e->x=x0+m*20+((sen(t*3)*14)>>7); e->y=S+((t*5)>>1)-ab(m)*11; break;
  case 2: if(t<32){ e->x=x0; e->y=S+3*t; } else if(t<96){ u=(t-32)*4; m=(cos_(u)*32)>>7; e->x=x0-d*32+(d<0?-m:m); e->y=S+96+((sen(u)*40)>>7); } else { e->x=x0; e->y=S+96+3*(t-96); } break;
  case 3: u=t&63; m=(u<32?u:64-u)*3-40; e->x=x0+(d<0?-m:m); e->y=S+2*t; break;
  case 4: { short mm=(e->n+1)>>1,f=k>=mm,sale=90+k*12;
    if(t<sale){ short b=Y0+12+f*20; e->x=120+((f?k-mm:k)*2-(f?e->n-mm:mm)+1)*14+((sen(t*3)*26)>>7); e->y=S+2*t; if(e->y>b) e->y=b; e->ys=e->y; }
    else { u=t-sale; e->y=e->ys+((u*u)>>4); if(u<24) e->x+=sg(nave.x-e->x)*2; } break; }
  case 5: e->x=d>0?4+3*t:236-3*t; e->y=x0+((sen(t*5)*20)>>7); break;
  case 6: if(t==0){ e->x=X0+10+rnd()%180; e->y=S; } e->y+=t<14?2:5; if(t>=8&&e->y<nave.y-20) e->x+=sg(nave.x-e->x)*2; break;
  case 8: e->y+=2; if(t<18) e->x+=k?3:-3; else e->x+=(sen(t*6+(k?128:0))*5)>>7; e->x=lim(e->x,X0+2,X1-18); break;   /* salen de la nodriza y se abren */
  case 7: u=(cos_(t*3)*84)>>7; e->x=120+((k&1)?u:-u); e->y=S+2*t; if(t==0&&(k&1)) e->t+=9; break;
  }
  if(e->y>Y1||(e->pat==5&&(e->x>238||e->x<0))){ e->on=0; return; }
  if(e->y>Y0&&e->y<150&&e->x>X0&&e->x<X1-16&&(rnd()&1023)<TIRO[dif][nivel]) { apunta(e->x+8,e->y+10,nivel<2,0); S_BALA; }
}
/* ---------- jefes ---------- */
static void acopla(void){                                        /* el Shogun sobre el casco, en el propio dibujo opaco */
  u8 k,y,i,n=sShogun.pal,par=n&~1; for(k=0;k<4;k+=PASOC){ const u16*o=sShogun.d[k]; u16*w=sJefe.d[k]+8;
    for(y=0;y<sShogun.alto;y++,o+=n<<1,w+=sJefe.pal) for(i=0;i<n;i++){ u8 b=i<par?((i>>1)<<2)+(i&1):i<<1; w[i]=(w[i]&o[b])|o[b+(i<par?2:1)]; } }
}
static void vistejefe(void){                                      /* la nodriza cambia de colores en cada fase */
  static const u8 F[3][8]={IGUAL,{0,2,1,3,4,6,6,7},{0,3,2,2,4,6,6,7}}; const u8*f; u8 i; static u8*bolsaParte;
  bolsa=bolsaNivel;
  if(nivel!=FINAL){ empaqueta(&sJefe,&R_JEFE[nivel],0,2,0); return; }
  if(J.fase<2){ for(i=0;i<4;i++) empaqueta(&sParte[i],&R_PARTE[i],0,i?PASOC:2,0); bolsaParte=bolsa; }     /* las piezas no cambian */
#ifdef Q128
  if(!J.sep&&J.fase>1){                                           /* mismos colores que F, cambiados en el propio dibujo */
    u16*w=sJefe.d[0],n=sJefe.pal*sJefe.alto*(4/PASOC); u8 g,ro,az;
    if(J.fase==2) for(;n;n--,w++){ g=*w>>8; ro=*w; az=(ro&0x55)<<1; ro&=0xAA; *w=(*w&0xFF00)|az|(g&ro)|((u8)(ro&(az|~g))>>1); }
    else for(;n;n--,w++){ g=*w>>8; ro=*w; az=(ro&0x55)<<1; ro&=0xAA; *w=(*w&0xFF00)|ro|az|((u8)(ro&~(az^g))>>1); }
    return; }
#endif
  f=F[J.fase?J.fase-1:0]; bolsa=bolsaParte; empaqueta(&sJefe,&R_JEFE[6],f,PASOC,1);
  if(J.sep) empaqueta(&sShogun,&R_JEFE[7],0,2,0); else { empaqueta(&sShogun,&R_JEFE[7],f,2,0); acopla(); }
}
static void sacaJefe(void){
  J.fin=nivel==FINAL; J.on=1; J.fase=1; J.bl=J.inv=J.rayo=J.muere=J.n=J.sep=J.esc=J.par=J.rayos=0; J.sale=30; J.t=0; J.cad=40;
  J.w=J.fin?112:40; J.h=J.fin?48:28; J.x=J.fin?72:108; J.y=Y0-50; J.v=J.max=(NIV[nivel].vida*(3+dif))>>2;
  J.iz=J.de=J.v/6; if(J.fin) J.v=J.max=J.iz*6; pie();
}
#ifdef Q128                                   /* solo caben tres tipos a la vez: el que toca se prepara al salir */
static u8*bolsaRan; static u8 ran[3];
static void prepara(u8 t){
  u8 i,j,k; u8*b=bolsa; for(i=0;i<3;i++) if(ran[i]==t) return;
  for(i=0;i<3;i++){ for(j=k=0;j<8;j++) k|=ene[j].on&&ene[j].tipo==ran[i]; if(!k) break; }
  if(i==3) return;
  ran[i]=t; bolsa=bolsaRan+(u16)i*960; for(j=0;j<2;j++) empaqueta(&sEne[t][j],&R_ENE[t*2+j],0,2,0); bolsa=b;
}
#endif
/* De la nodriza salen parejas: por turno, todos los enemigos de los niveles anteriores */
static void sueltaPareja(void){
  u8 i,k=0; Ene*o; for(i=0;i<8;i++) k+=ene[i].on; if(k>ESCOLTA) return;
#ifdef Q128
  prepara(J.par);
#endif
  for(i=k=0,o=ene;i<8&&k<2;i++,o++) if(!o->on){ o->on=1; o->tipo=J.par; o->pat=J.par&1?6:8; o->k=k; o->d=1; o->n=2; o->v=T_VIDA[J.par]; o->bl=0; o->x=J.x+(k?82:14); o->y=J.y+34; o->t=1; k++; }
  if(++J.par==6) J.par=0; J.sale=85-dif*10;
}
static void mueveNodriza(short t){
  short u=t-60,cx=J.x+56,cy=J.y+44; u8 e=D_ESP[dif];
  if(t<60){ J.y=Y0-50+t*56/60; return; }
  if(J.fase<3) J.x=72+((sen(J.fase==1?u:u*2)*48)>>7);
  else { if(!J.rayo&&!(t&1)) J.x+=sg(nave.x-48-J.x); J.x=lim(J.x,X0+2,122); J.y=Y0+12+((sen(u*2)*8)>>7); }
  if(J.inv) return;
  if(J.sale) J.sale--; else if(!J.rayo) sueltaPareja();
  if(J.rayo){ if(J.rayo==50) J.rx=(cx-8)&~3; if(J.rayo==26) S_RAYO;
    if(J.rayo==1) J.rayos++;
    if(--J.rayo<26&&nave.x+13>J.rx&&nave.x+3<J.rx+16&&nave.y+10>cy) golpe(); return; }
  if(--J.cad>0) return;
  S_BJEFE; J.n++;
  if(J.fase==1){ if(J.n&1){ if(J.iz>0) apunta(J.x+18,J.y+42,0,4); } else if(J.de>0) apunta(J.x+94,J.y+42,0,4); J.cad=11+(e>>1); }
  else if(J.fase==2){ abanico(cx,cy,5,13,64); J.cad=30+e; }
  else if(J.n%(J.rayos<3?2:5)==0){ J.rayo=50; J.cad=18+e; S_ALARMA; }           /* un abanico, un rayo; tras el tercero, mas espaciado */
  else { abanico(cx,cy,6,11,64+rnd()%24-12); J.cad=18+e; }
}
/* La nodriza se parte: tiembla, se suelta el Shogun y el casco cae deshaciendose a trozos de 16x8 */
#define SEP0 170
#define SEP1 125
#define SEP2 41
static short Sx,Sy;                                              /* el Shogun mientras se separa */
static void quitaTrozo(u8 n){
  u8 k,y,c=(n%7)<<2,f=(n/7)<<3; for(k=0;k<4;k+=PASOC){ u16*w=sJefe.d[k]+(u16)f*sJefe.pal+c; for(y=0;y<8;y++,w+=sJefe.pal){ w[0]=w[1]=w[2]=w[3]=0; if(PASOC==2&&c==24) w[4]=0; } }
  if(n&1) explota(J.x+(c<<2)+8,J.y+f+4,5,2);
}
static void separa(void){
  u8 i=--J.sep;
  if(i>=SEP1){                                                   /* 1. tiembla y arde */
    J.x+=(i&2)?2:-2; if(!(i&3)){ explota(J.x+6+rnd()%100,J.y+8+rnd()%36,8,2); S_PUM; } if(!(i&15)) marcoF=8;
    if(i==SEP1){ Sx=(J.x&~(PASOC-1))+32; Sy=J.y; vistejefe(); Mya=1; marcoF=8; explota(Sx+24,Sy+20,34,3); S_TORRETA; mensaje(150,20); centro(155,"EL SHOGUN ESCAPA",AMARILLO); }
  } else if(i>=SEP2){                                            /* 2. el casco cae y se deshace; el Shogun despega */
    u8 t=SEP1-i; if(t&1){ J.y++; quitaTrozo((u16)(t>>1)*25%42); } if(!(t&7)) S_PUM;
    if(t<24){ if((t&3)==1&&Sy>Y0+2) Sy--; } else { Sx+=lim(104-Sx,-2,2); Sy=Y0+6+((sen(t*6)*4)>>7); }
    if(!(t&1)) explota(Sx+((t&2)?14:34),Sy+2,1,1);
    if(i==SEP2){ J.fin=0; J.esc=1; { u8 k; for(k=0;k<4;k++) sJefe.d[k]=sShogun.d[k]; sJefe.pal=sShogun.pal; sJefe.alto=sShogun.alto; } J.x=Sx; J.y=Sy; J.w=48; J.h=24; J.v=J.max=(36*(3+dif))>>2; J.fase=1; J.bl=J.inv=J.rayo=J.n=0; pie(); S_ALARMA; }
  } else {                                                       /* 3. se encara */
    J.y=Y0+6+((sen(i*6)*4)>>7); if(i==20) S_ALARMA; if(!i){ mensaje(0,0); J.t=40; J.cad=20; } }
}
static void mueveJefe(void){
  short t=J.t++,u,mx,my,c,paso,cx,cy; u8 e=D_ESP[dif],ira,i;
  if(J.bl) J.bl--; if(J.inv) J.inv--;
  if(J.sep){ separa(); return; }
  if(J.muere){ if((J.muere&3)==0){ explota(J.x+rnd()%J.w,J.y+rnd()%J.h,8,2); S_PUM; }
    if(--J.muere==0){ explota(J.x+(J.w>>1),J.y+(J.h>>1),40,3); S_JEFE; marcoF=8; J.on=0; pie(); reloj=0; estado=LIMPIO; } return; }
  if(J.fin){ mueveNodriza(t); return; }
  if(t<40){ J.y=Y0-30+t; return; }
  u=t-40; mx=108; my=Y0+10;
  switch(nivel){
  case 0: mx+=(sen(u*2)*82)>>7; my+=(sen(u*5)*6)>>7; break;
  case 1: mx+=(sen(u*2)*80)>>7; my+=24+((sen(u*4)*26)>>7); break;
  case 2: c=u%150; mx+=(sen(u*3)*84)>>7; my=Y0+8; if(c>90) my+=(sen(((c-90)*34)>>4)*110)>>7; break;
  case 3: { static const u8 PX[6]={24,190,108,190,24,108},PY[6]={8,8,60,50,50,14}; c=(u/45)%6; mx=PX[c]; my=Y0+PY[c]; break; }
  case 4: mx+=(cos_(u*3)*78)>>7; my+=40+((sen(u*3)*42)>>7); break;
  case FINAL: c=u%170; if(c<116){ mx=104+((sen(u*3)*84)>>7); my=Y0+28+((sen(u*6)*22)>>7); }       /* ochos y picados */
    else { mx=c<132?nave.x-16:J.x; my=Y0+10+((sen(((c-116)*38)>>4)*126)>>7); if(!(c&1)) explota(J.x+((c&2)?14:34),J.y+1,1,1); } break;
  case 5: c=u%130; mx=c<80?nave.x-12:J.x; if(c>90) my+=(sen(((c-90)*51)>>4)*130)>>7; break;
  }
  paso=nivel==3||J.esc?7:5; J.x+=lim(mx-J.x,-paso,paso); J.y+=lim(my-J.y,-6,6); J.x=lim(J.x,X0+2,X1-2-J.w);
  if(--J.cad>0) return;
  S_BJEFE; cx=J.x+(J.w>>1); cy=J.y+J.h-4; ira=J.v*2<J.max;
  switch(nivel){
  case 0: if(ira) abanico(cx,cy,3,12,64); else bala(cx,cy,64,44); J.cad=26+e; break;
  case 1: bala(J.x+6,cy,64,56); bala(J.x+34,cy,64,56); if(ira) apunta(cx,cy,0,0); J.cad=24+e; break;
  case 2: abanico(cx,cy,ira?5:3,14,64); J.cad=30+e; break;
  case 3: apunta(cx,cy,0,14); J.cad=++J.n%3?5:26+e; break;
  case 4: for(i=0;i<(ira?8:6);i++) bala(cx,cy-10,i*32+t*4,40); J.cad=34+e; break;
  case FINAL: if(++J.n%4==0&&ira) for(i=0;i<8;i++) bala(cx,cy-8,i*32+t*4,44); else if(J.n&1) abanico(cx,cy,ira?5:3,11,angulo(nave.x+8-cx,nave.y-cy));
    else { bala(J.x+4,cy,64,60); bala(J.x+42,cy,64,60); } J.cad=(ira?17:23)+e; break;
  case 5: if(ira) abanico(cx,cy,4,10,angulo(nave.x+8-cx,nave.y-cy)); else apunta(cx,cy,0,10); J.cad=(ira?26:14)+e; break;
  }
}
static u8 danaJefe(short tx,short ty){
  short lx=tx-J.x; u8 da=0,i,f;
  if(J.muere||J.sep||lx<0||lx>J.w||ty>J.y+J.h-6||ty<J.y-8) return 0;
  if(!J.fin){ J.v--; J.bl=2; suma(20); if(J.v<=0){ J.muere=40; suma(2000+nivel*500); for(i=0;i<8;i++) balas[i].on=0; } return 1; }
  if(ty>J.y+36) return 0;
  if(!J.inv&&J.t>60){
    if(J.fase==1){ if(lx>6&&lx<30&&J.iz>0){ da=1; if(!--J.iz){ explota(J.x+18,J.y+36,20,2); S_TORRETA; } }
      else if(lx>82&&lx<106&&J.de>0){ da=1; if(!--J.de){ explota(J.x+94,J.y+36,20,2); S_TORRETA; } } }
    else da=lx>42&&lx<70; }
  if(!da){ explota(tx,ty+4,1,1); return 1; }
  if(J.fase==3&&J.rayos<3&&J.v<=(3-J.rayos)*(J.max/12)){ S_TOCA; return 1; }   /* aguanta hasta haber lanzado el rayo tres veces */
  J.v--; J.bl=2; suma(30); f=J.v<=0?4:J.v<=J.max/3?3:J.v<=J.max/3*2?2:1;
  if(f>J.fase){ for(i=0;i<8;i++) balas[i].on=0;
    if(f==4){ J.sep=SEP0; J.rayo=J.inv=0; suma(10000); for(i=0;i<8;i++) if(ene[i].on){ explota(ene[i].x+8,ene[i].y+6,4,1); ene[i].on=0; } }
    else { J.fase=f; J.inv=45; J.cad=50; J.n=J.rayo=0; explota(J.x+56,J.y+30,30,3); S_FASE; marcoF=8; vistejefe(); Mya=1; } }
  return 1;
}
static void mueveNave(void){
  short dx,dy; u8 i;
  if(!nave.viva){ if(--nave.muerta>0) return; if(vidas<=0){ estado=FIN; reloj=0; return; }
    nave.x=120; nave.y=206; nave.viva=1; nave.inv=60; nave.pose=0; nave.bl=0; for(i=0;i<8;i++) balas[i].on=0; return; }
  dx=kde-kiz; dy=kba-ksu;
  nave.x=lim(nave.x+dx*4,NX0,NX1); nave.y=lim(nave.y+dy*4,Y0+30,Y1-22);
  nave.pose=lim(nave.pose+(dy?dy:-sg(nave.pose)),-3,3); nave.emp=dy;
  if(nave.inv) nave.inv--; if(nave.cad) nave.cad--;
  if(kti&&!nave.cad) for(i=0;i<5;i++) if(!tiros[i].on){ tiros[i].on=1; tiros[i].x=nave.x; tiros[i].y=nave.y-6; nave.cad=5; S_TIRO; break; }
}
static void tickJuego(void){
  u8 i,j; Bala*s; Ene*e; short hx,hy;
  mueveNave();
  for(i=0,s=tiros;i<5;i++,s++) if(s->on){
    s->y-=9; if(s->y<Y0-6||(J.on&&danaJefe(s->x+8,s->y))){ s->on=0; continue; }
    for(j=0,e=ene;j<8;j++,e++) if(e->on&&e->t>0&&s->x+12>e->x&&s->x+4<e->x+16&&s->y<e->y+11&&s->y+10>e->y){ s->on=0;
      if(--e->v<=0){ e->on=0; suma(T_PTS[e->tipo]); explota(e->x+8,e->y+6,9,1); S_ENE(e->tipo); } else { e->bl=2; S_TOCA; } break; } }
  hx=nave.x+5; hy=nave.y+4;
  for(i=0,e=ene;i<8;i++,e++) if(e->on){ if(e->bl) e->bl--; mueveEnemigo(e);
    if(e->on&&e->t>0&&nave.viva&&!nave.inv&&hx+4>e->x&&hx<e->x+14&&hy+8>e->y&&hy<e->y+10){ e->on=0; explota(e->x+8,e->y+6,9,1); golpe(); } }
  for(i=0,s=balas;i<8;i++,s++) if(s->on){ short x,y; s->x+=s->vx; s->y+=s->vy; x=s->x>>4; y=s->y>>4;
    if(x<X0||x>X1-3||y<Y0||y>Y1-2) s->on=0;
    else if(nave.viva&&!nave.inv&&x+2>hx&&x<hx+6&&y+3>hy&&y<hy+9){ s->on=0; golpe(); } }
  if(J.on){ mueveJefe(); if(J.on&&!J.muere&&!J.sep&&nave.viva&&hx+1>J.x&&hx<J.x+J.w-5&&hy<J.y+J.h-5&&hy+6>J.y) golpe(); }
  else if(estado==JUEGO){ if(espOla) espOla--;
    if(nivel<FINAL&&ola<8){ if(!espOla&&lanzaOla(&NIV[nivel].ola[ola])){ espOla=NIV[nivel].ola[ola].sep-dif*8; ola++; } }
    else if(!espOla){ for(i=0;i<8;i++) if(ene[i].on) return;
      if(reloj>=0){ reloj=-50; S_ALARMA; mensaje(84,56); grande(90,"PELIGRO",5,ROJO,MAGENTA); centro(126,NIV[nivel].jefe,BLANCO); }
      else if(++reloj==-1){ mensaje(0,0); sacaJefe(); } else if(reloj==-25) S_ALARMA; } }
}

/* ---------- fondo y pintado ---------- */
static void quitaAstro(void){ if(A.on){ A.on=0; A.cambia=2; } }
static void mueveAstro(void){
  if(A.cambia||nivel==FINAL) return;                              /* con la nodriza no hay astros: es opaca */
  if(A.on){ if(warp){ quitaAstro(); astroT=60; return; } if(reloj2&1){ A.ya=A.y; A.y++; A.cambia=1; if(A.y>=ALTO){ A.on=0; A.cambia=2; astroT=150+(rnd()&127); } } }
  else if(!warp&&--astroT<=0){ Spr*s=&sAstro[(rnd()&3)||!DOSASTROS(nivel)?0:1]; A.on=1; A.pal=s->pal; A.alto=s->alto; A.d=s->d[0]; A.y=A.ya=-(short)s->alto; A.c=5+rnd()%(55-s->pal); }
}
static void pintaAstro(void){                                     /* astro entero: solo en los fotogramas en que baja */
  Rec r; short y=A.y,z=A.y+A.alto,s=0;
  if(A.ya>=0&&A.ya<ALTO) relleno(EN(A.c,A.ya),A.pal,1,0);
  if(A.cambia==2){ r.c=A.c; r.pal=A.pal; r.y=A.ya<0?0:A.ya; r.alto=lim(A.ya+A.alto+1,0,ALTO)-r.y; if(r.alto<=ALTO) relleno(EN(r.c,r.y),r.pal,r.alto,0); return; }
  if(y<0){ s=-y; y=0; } if(z>ALTO) z=ALTO; if(z>y) rect(EN(A.c,y),A.d+(u16)s*A.pal,A.pal,z-y,0);
}
static void pinta(void){
  u8 i; Rec*r; Est*s; Part*p; Bala*b; Ene*e;
#ifdef Q128
  cuadro++;
#endif
  /* 1. borrar lo del fotograma anterior (en el bufer) */
  borraEst();
  for(i=0,r=act;i<NR;i++,r++){ ant[i].on=0; if(r->on){ ant[i]=*r; if(i||!M.on) fondo(r); r->on=0; } }
  if(M.on&&!(J.on&&J.fin)){ M.on=0; ant[0]=M; ant[0].on=1; fondo(&ant[0]); }
  else if(J.on&&J.fin&&J.y>Y0-J.h&&((cuadro&1)||Mya)&&(Mya||!M.on||Mx!=(J.x&~(PASOC-1))||My!=J.y)){   /* la nodriza se mueve en fotogramas alternos */
    Rec v=M,q; short d; Mx=J.x&~(PASOC-1); My=J.y; Mya=0; pon(R_J,&sJefe,Mx,My,2); M=act[0]; ant[0]=v;
    if(v.on){ q=v; if((d=M.c-v.c)>0) q.pal=d; else { q.c=M.c+M.pal; q.pal=-d; } if(d) fondo(&q);
      q=v; if((d=M.y-v.y)>0){ q.alto=d; fondo(&q); } q=v; if((d=v.y+v.alto-M.y-M.alto)>0){ q.y+=v.alto-d; q.alto=d; fondo(&q); } } }
  else if(M.on) ant[0].on=act[0].on=0;
  if(phubo) for(i=0,p=part;i<NPART;i++,p++) if(p->np){ Rec q; q.c=(p->po&127)>>1; q.y=p->po>>7; q.pal=1; q.alto=p->np;
#ifdef Q128
    if(!A.on&&(!M.on||q.y>=My-Y0+48)){ u16*w=(u16*)(BUF+p->po); w[0]=0; if(p->np>1) w[64]=0; continue; }
#endif
    fondo(&q); }
  if(A.cambia){ Rec q; pintaAstro(); q.c=A.c; q.pal=A.pal; q.y=A.ya<0?0:A.ya; q.alto=lim(A.ya+A.alto+1,0,ALTO)-q.y; if(M.on&&q.alto>0) jefeEn(&q); }
  /* 2. dibujar: estrellas, jefe, disparos, enemigos, nave, balas, particulas */
  pintaEst();
  if(J.on&&J.y>Y0-J.h){ short x=J.x&~1,y=J.y; u8 bl=J.bl||(J.muere&2);
    if(!J.fin) pon(R_J,&sJefe,x,y,bl);
    else if(M.on){ x=Mx; y=My;
      if(!J.sep||J.sep>SEP1) for(i=0;i<2;i++){ short tx=x+(i?86:10); if((i?J.de:J.iz)>0) pon(R_P+i,&sParte[0],tx,y+28,J.fase==1&&bl);
        else if((cuadro&2)&&y>=Y0-28){ r=&act[R_P+i]; r->on=1; r->c=(tx+5)>>2; r->y=y-Y0+28; r->pal=1; r->alto=4; relleno(EN(r->c,r->y),1,4,(cuadro&4)?0x00AA00AAL:0xAAAAAAAAL); } }
      if(J.sep&&J.sep<=SEP1) pon(R_P+2,&sShogun,Sx&~1,Sy,0);
      else pon(R_P+2,&sParte[J.fase==1?1:(cuadro&4)?2:3],x+48,y+26,J.fase>1&&bl);
      if(J.rayo){ short yy=y+46-Y0; r=&act[R_RAYO]; r->on=1; r->y=yy; r->alto=ALTO-yy;
        if(J.rayo<26){ r->c=J.rx>>2; r->pal=4; rayo(EN(r->c,yy),r->alto); }
        else { r->c=(J.rx+8)>>2; r->pal=1; if(cuadro&1) for(;yy<ALTO-1;yy+=4) *(u16*)EN(r->c,yy)|=TC[0][ROJO]; } } } }
  for(i=0,b=tiros;i<5;i++,b++) if(b->on) pon(R_T+i,&sTiro,b->x+3,b->y,0);
  for(i=0,e=ene;i<8;i++,e++) if(e->on&&e->t>0) pon(R_E+i,&sEne[e->tipo][!(cuadro&4)],e->x,e->y,e->bl!=0);
  if(nave.viva&&!(nave.inv&&!nave.bl&&(nave.inv&2)&&estado==JUEGO)){
    u8 f=warp||nave.emp<0?2:nave.emp>0?0:1; if((cuadro&1)&&f) f--;
    pon(R_F,&sFuego[f],nave.x+4,nave.y+16,0); pon(R_N,&sNave[nave.pose<-1?1:nave.pose>1?2:0],nave.x,nave.y,nave.bl!=0); }
  if(nave.bl) nave.bl--;
  for(i=0,b=balas;i<8;i++,b++) if(b->on) pon(R_B+i,&sBala[(cuadro>>1)&1],(b->x>>4)-1,(b->y>>4)-1,0);
  { u16 vo[NPART]; u8 vn[NPART]; u8 hay=pvivas|phubo; if(hay){ for(i=0,p=part;i<NPART;i++,p++){ vo[i]=p->po; vn[i]=p->np; p->np=0; } pintaPart(); }
    /* 3. esperar al barrido y llevar a la pantalla solo lo cambiado */
    suena(); sincro();
    for(i=0,r=act;i<NR;i++,r++){ Rec*o=&ant[i];
      if(r->on&&o->on){ short dc=r->c-o->c,dy=r->y-o->y;
        if(ab(dc)<=2&&ab(dy)<=12){ short c=dc<0?r->c:o->c,y=dy<0?r->y:o->y,c2=r->c+r->pal,c3=o->c+o->pal,y2=r->y+r->alto,y3=o->y+o->alto; copia(c,y,(c2>c3?c2:c3)-c,(y2>y3?y2:y3)-y); continue; } }
      if(o->on) copia(o->c,o->y,o->pal,o->alto); if(r->on) copia(r->c,r->y,r->pal,r->alto); }
    if(A.cambia){ short y=A.ya<0?0:A.ya; copia(A.c,y,A.pal,A.ya+A.alto+1-y); A.cambia=0; }
    if(warp||fueWarp||hueco1){ for(i=0,s=est;i<NEST;i++,s++){ if(s->pn) copiaCol(s->po,s->pn); if(s->n) copiaCol(s->o,s->n); } fueWarp=warp; } else estcopia(est,BUF,SCR+((u32)Y0<<7),NEST);
    phubo=pvivas; if(hay) for(i=0,p=part;i<NPART;i++,p++){ if(vn[i]) copiaCol(vo[i],vn[i]); if(p->np) copiaCol(p->po,p->np); } }
#ifdef Q128
  if(warp||(cuadro&1))                                           /* un pintado si y otro no: ahorra un 6 % */
#endif
  muros(warp?5:2);
  if(marcoF){ marcoF--; if(marcoF==7) marco(ROJO); else if(marcoF==4) marco(AMARILLO); else if(!marcoF) marco(BLANCO); }
  marcador();
}

/* ---------- arranque ---------- */
static void vacia(void){ u8 i; for(i=0;i<8;i++) ene[i].on=balas[i].on=0; for(i=0;i<5;i++) tiros[i].on=0; for(i=0;i<NPART;i++) part[i].v=part[i].np=0; for(i=0;i<NR;i++) act[i].on=0; J.on=J.fase=0; M.on=Mya=0; marcoF=0; A.on=A.cambia=0; }
static u8*bolsaFija;
#ifdef Q128
static u8 enMenu;
#else
#define enMenu 0
#endif
static void entra(u8 n){
  u8 i,t; char c[8]="NIVEL 1";
  nivel=n; vacia(); hueco1=0; ola=0; espOla=20; estado=INTRO; reloj=0; astroT=60;
  relleno(BUF,64,ALTO,0); tablero(); muroY=0; muros(0);
  if(!enMenu){ c[6]='1'+n; mensaje(76,64); grande(80,n==FINAL?"FINAL":c,6,AMARILLO,ROJO); centro(124,NIV[n].nombre,CIAN);
  calla(); S_WARP; suena(); }
  bolsa=bolsaFija; if(n!=FINAL){ empaqueta(&sAstro[0],&R_ASTRO[NIV[n].astro],0,4,1);
#ifdef Q128
    if(DOSASTROS(n))                      /* desde el nivel 3 no caben dos astros con el jefe: vease memoria128.py */
#endif
    empaqueta(&sAstro[1],&R_ASTRO[(n&1)?5:6],0,4,1); }
  { u8 usa=n==FINAL?63:0;
#ifdef Q128
    if(n==FINAL){ usa=0; bolsaRan=bolsa; bolsa+=2880; ran[0]=ran[1]=ran[2]=255; }
#endif
    if(n<FINAL) for(i=0;i<8;i++) usa|=1<<NIV[n].ola[i].tipo;
    for(t=0;t<6;t++) if(usa&(1<<t)) for(i=0;i<2;i++) empaqueta(&sEne[t][i],&R_ENE[t*2+i],NIV[n].mapa,PASOE,0); }
  bolsaNivel=bolsa; vistejefe();
  nuevasEst(); fueWarp=0;
  nave.x=120; nave.y=250; nave.pose=-3; nave.emp=-1; nave.cad=nave.bl=0; nave.inv=40; nave.viva=1; nave.muerta=0;
  warp=1; ult=tics;
#ifdef Q128
  pasos=1; rep=0;
#endif
}
static void partida(void){ puntos=0; vidas=D_VIDAS[dif]; proxVida=10000;
#ifdef NIVEL0
  entra(NIVEL0);
#else
  entra(0);
#endif
}
/* truco del Ronin: Q W E R T Y durante la partida */
static void truco(char ch){ static const char q[7]="QWERTY"; if(ch==q[cidx]){ if(++cidx==6){ dios=!dios; cidx=0; S_VIDA; } } else cidx=ch=='Q'; }
static void teclas(void){
  u8 r4=keyrow(4),d; kp=k1; k1=keyrow(1); k5=keyrow(5); k6=keyrow(6);
  kiz=(k5&128)||(k1&2); kde=(r4&32)||(k1&16); ksu=(k6&8)||(k1&4); kba=(r4&16)||(k1&128); kti=(k1&64)!=0;
  d=k5&~c5; c5=k5; if(d&2) truco('W'); if(d&16) truco('R'); if(d&64) truco('Y');
  d=k6&~c6; c6=k6; if(d&8) truco('Q'); if(d&16) truco('E'); if(d&64) truco('T');
}
#ifdef AUTO                                   /* jugador automatico para medir y probar (el del prototipo) */
static void robot(void){
  short cx=nave.x+8,tx=-1,dx=0,mejor=9999,d; u8 i;
  for(i=0;i<8;i++) if(ene[i].on&&ene[i].t>0&&ene[i].y>28&&ene[i].y<nave.y-10){ d=ab(ene[i].x+8-cx)-ene[i].y/5; if(d<mejor){ mejor=d; tx=ene[i].x+8; } }
  if(J.on&&!J.muere&&!J.sep) tx=J.esc?J.x+24:J.fin?(J.fase>1?J.x+56:J.iz>0?J.x+18:J.x+94):J.x+20;
  if(tx>=0&&ab(tx-cx)>4) dx=sg(tx-cx);
  for(i=0;i<8;i++) if(balas[i].on&&balas[i].vy>0){ short x=(balas[i].x>>4)+1,y=balas[i].y>>4,t=((nave.y+8-y)<<4)/balas[i].vy; if(t>0&&t<14){ x+=(balas[i].vx*t)>>4; if(ab(x-cx)<10) dx=x>cx?-1:1; } }
  for(i=0;i<8;i++) if(ene[i].on&&ene[i].t>0&&ene[i].y>nave.y-45&&ene[i].y<nave.y+14&&ab(ene[i].x+8-cx)<18) dx=ene[i].x+8>cx?-1:1;
  if(J.on&&J.rayo&&ab(J.x+56-cx)<16) dx=cx<128?1:-1;
  kiz=dx<0; kde=dx>0; ksu=0; kba=nave.y<204; kti=1;
}
#endif
#if defined(Q128)&&!defined(AUTO)
/* Menu dentro del juego, sobre el propio campo de estrellas */
static void hoja(const char*const*t,short y){ for(;*t;t++,y+=11) centro(y,*t+1,**t-'0'); }
static u8 menu(void){                        /* 0-2 = dificultad, 3 = salir */
  static const char*const OP[2][4]={{"JUGAR","CONTROLES","AYUDA","SALIR"},{"FACIL","NORMAL","DIFICIL","VOLVER"}};
  static const char*const CON[]={"6CONTROLES","0","7O - IZQUIERDA","7P - DERECHA","7Q - ARRIBA","7A - ABAJO","7ESPACIO - DISPARAR","0","7ESC - VOLVER AL MENU","7ENTER - OTRA PARTIDA","0",
    "5DEJA PULSADO ESPACIO","5PARA NO PARAR DE DISPARAR","0","4PULSA ESPACIO",0};
  static const char*const AYU[]={"6CRUZA LAS SEIS MURALLAS","6ESPACIALES VOLANDO HACIA","6LA GRAN NAVE NODRIZA","0","5CADA NIVEL LO CIERRA UNA","5NAVE GRANDE. SU VIDA SE","5VE ABAJO.","0","5CADA 10000 PUNTOS GANAS","5UNA VIDA.","0",
    "7LA NODRIZA TIENE TRES","7FASES: DESTRUYE LAS DOS","7TORRETAS Y DISPARA AL","7NUCLEO. CUIDADO CON EL","7RAYO: AVISA CON UNA","7LINEA ROJA.",0};
  u8 cual=0,op=0,pinta1=1,v=255,t,ta; u8 i; short x=0;
  enMenu=1; entra(0); enMenu=0; calla(); warp=0; nave.inv=0; nave.pose=0; nave.y=206; caja(8,240,172,12,NEGRO);
  for(;;){
    for(i=0,ta=0;i<2;i++){ teclas(); t=(ksu?1:0)|(kba?2:0)|((k1&(1|64))?4:0)|((k1&8)?8:0); if(!i) ta=t; }
    i=0; if(t==ta){ i=t&~v; v=t; }                          /* solo valen dos lecturas seguidas iguales */

    if(cual>1){ if(i){ cual=0; pinta1=1; } }
    else if(i&3){ op=(op+((i&1)?3:1))&3; pinta1=2; S_TIRO; }
    else if(i&8&&cual){ cual=0; op=0; pinta1=1; }
    else if(i&4){ S_TOCA; if(cual){ if(op<3) return op; cual=0; op=0; } else if(op==3) return 3; else { if(op){ cual=op+1; } else { cual=1; op=dif; } } pinta1=1; }
    if(pinta1){
      if(pinta1==1){ if(cual>1){ mensaje(32,196); hoja(cual==2?CON:AYU,37); } else { mensaje(60,112); grande(66,cual?"DIFICULTAD":"MENU",4,AMARILLO,ROJO); } }
      if(cual<2) for(i=0;i<4;i++){ centro(98+i*18,OP[cual][i],i==op?AMARILLO:CIAN); caja(60,101+i*18,14,4,i==op?ROJO:NEGRO); caja(182,101+i*18,14,4,i==op?ROJO:NEGRO); }
      pinta1=0;
    }
    reloj2++; mueveAstro(); x+=pasos<<1; nave.x=(120+((sen(x)*70)>>7))&~(PASON-1); nave.emp=-1; pinta();
  }
}
#endif
int main(u16 d1){
  u8 i,j,c,esc=0,sigue; 
  dif=d1>2?0:d1;
  for(j=0;j<4;j++) for(c=0;c<8;c++) TC[j][c]=(((c&4)?0x8000:0)|((c&2)?0x80:0)|((c&1)?0x40:0))>>(j<<1);
  BUF=__image_end; bolsa=BUF+((u32)ALTO<<7)+128;
  for(i=0;i<3;i++){ empaqueta(&sNave[i],&R_NAVE[i==0?1:i==1?0:2],0,PASON,0); empaqueta(&sFuego[i],&R_FUEGO[i],0,PASON,0); }
  empaqueta(&sBala[0],&R_BALA[0],0,1,0); empaqueta(&sBala[1],&R_BALA[1],0,1,0); empaqueta(&sTiro,&R_TIRO[0],0,1,0);
  bolsaFija=bolsa;
  enlaza(1); semilla^=tics; 
#ifdef DIOS
  dios=1;
#endif
#if defined(Q128)&&!defined(AUTO)
otra:
  if((i=menu())==3) goto fin;
  dif=i; dios=cidx=esc=0;
#endif
  partida();
  for(;;){
    estad[5]=((u32)bolsa-(u32)BUF)>>4;
#ifdef Q128
    if(rep){ kp=k1; if(esc) esc++; suena(); }
    else { teclas(); if(k1&8){ if(++esc>=11) break; } else esc=0; }    /* ESC mantenido 0,4 s: volver al menu */
#else
    teclas();
    if(k1&8){ if(++esc>=5) break; } else esc=0;           /* ESC mantenido: volver al menu */
#endif
#ifdef AUTO
    robot();
#endif
#ifdef Q128
    sigue=(k1&1)&&!(kp&1)&&reloj>40;                      /* solo ENTER: con ESPACIO se salia sin querer, de tanto disparar */
#else
    sigue=((k1&(1|64))&&!(kp&(1|64)));
#endif
    reloj2++; mueveAstro(); if(warp&&++warp>46) warp=0;
    if(estado==INTRO){ reloj++; nave.y=250-reloj; if(nave.y<200) nave.y=200; if(!warp){ estado=JUEGO; reloj=0; nave.emp=0; mensaje(0,0); } }
    else if(estado==JUEGO){ tickJuego(); if(estado==FIN){ char t[16]="PUNTOS "; mensaje(84,86); grande(90,"FIN DE PARTIDA",3,ROJO,MAGENTA); cifras(t+7,puntos,6); centro(124,t,BLANCO); centro(150,"ENTER REINICIA",VERDE); S_FASE; } }
    else if(estado==LIMPIO){
      reloj++; for(i=0;i<8;i++) ene[i].on=balas[i].on=0; for(i=0;i<5;i++) if(tiros[i].on&&(tiros[i].y-=9)<Y0) tiros[i].on=0;
      if(!nave.viva){ nave.viva=1; nave.x=120; nave.y=206; nave.bl=0; } if(vidas<=0) vidas=1;
      if(reloj==20){ mensaje(94,30); grande(100,nivel==FINAL?"SHOGUN CAIDO":"NIVEL SUPERADO",3,VERDE,AZUL); }
      if(reloj==40){ warp=1; S_WARP; }
      if(reloj>50){ nave.pose=-3; nave.emp=-1; nave.y-=(reloj-50)>>1; if(nave.y<Y0-40) nave.y=Y0-40; }
      if(reloj>88){
#if defined(NIVEL0)&&!defined(SIGUE)
        if(nivel<FINAL){ entra(nivel); continue; }
#endif
        if(nivel<FINAL){ entra(nivel+1); continue; }
        { char t[16]="PUNTOS "; estado=VICTORIA; reloj=0; mensaje(64,124); grande(70,"VICTORIA",6,AMARILLO,ROJO); centro(116,"EL SHOGUN HA CAIDO",CIAN); cifras(t+7,puntos,6); centro(140,t,BLANCO); centro(168,"ENTER: MENU",VERDE);
          nave.x=120; nave.y=200; nave.pose=0; nave.emp=0; S_VIDA; } } }
    else { for(i=0;i<8;i++) if(ene[i].on&&estado==FIN) mueveEnemigo(&ene[i]);
      for(i=0;i<8;i++) balas[i].on=0; for(i=0;i<5;i++) tiros[i].on=0;
      if(estado==VICTORIA&&reloj%14==1){ explota(40+rnd()%170,Y0+4+rnd()%30,13,2); S_PUM; }
      if(++reloj>25&&sigue){ if(estado==VICTORIA) break; partida(); continue; } }
#ifdef Q128
    if(pasos>1){ pasos--; rep=1; continue; }
    rep=0;
#endif
    pinta();
  }
#if defined(Q128)&&!defined(AUTO)
  goto otra;
fin: calla();
#endif
  enlaza(0);
  return 0;
}
