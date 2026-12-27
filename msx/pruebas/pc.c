/* El juego del MSX en el PC, con el motor imitado en C, paso a paso junto al del QL. pc SEMILLA PASOS [NIVEL] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "datos_pc.h"
#include "juego_pc.h"
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
static u8 V[16384]; volatile u16 tics; volatile u8 tec[9],joy,tema,baja; u8 rc,ry,rh,ly,lt,pares[48],bb[7][2][24]; unsigned long cs,cd; u16 tope; static int nson[32],maxsp,lento,encendida;
void sonido(u8 n){ if(n>17) MAL("efecto %d",n); nson[n]++; } void pontema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; } void espera(u16 n){} void leetec(void){} void apaga(void){ encendida=0; } void enciende(void){ encendida=1; }
#define B(p) ((const u8*)(p))
void vcopia(u8 n){ int i,m=n?n:256; if(cd+m>16384) MAL("vcopia %lx",cd); for(i=0;i<m;i++) V[cd+i]=B(cs)[i]; }
void vrell(u8 v,u8 n){ int i,m=n?n:256; if(cd+m>16384) MAL("vrell %lx",cd); memset(V+cd,v,m); }
void vlee(u16 n){ memcpy((void*)cd,V+cs,n); }
void colum(u8 b){ int y; if(rc>31||ry+rh>192) MAL("columna fuera %d %d",rc,ry); for(y=0;y<rh;y++){ u8 v=B(cs)[y]; if(b&&v>=NPAR) MAL("pareja %d",v); V[(b<<8)+(((ry+y)>>3)<<8)+rc*8+((ry+y)&7)]=b?pares[v]:v; } }
void deslz(void){ const u8*s=B(cs); u16 d=cd; if(encendida) MAL("descomprime con la pantalla encendida"); for(;;){ u8 t; int l,o; if(d>tope) break; t=*s++; if(t==127) break; if(t<127){ for(l=0;l<=t;l++) V[d++&16383]=*s++; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l--;d++) V[d&16383]=V[(u16)(d-o)&16383]; } }
void negro(void){ if(encendida) MAL("negro con la pantalla encendida"); memset(V,0,0x1800); memset(V+0x2000,0xF1,0x1800); } void cero(void){ memset(bb,0,336); }
u8 som(u8 a){ static const u8 S[16]={0,1,12,2,4,4,6,5,6,8,10,10,12,13,14,14}; return S[a>>4]<<4|a&15; }
void letra(u8 c,u8 x){ if(c<32||c>90||(c!=32&&!FUENTE[c-32])||x>31||ly>23) MAL("letra %d en %d,%d",c,x,ly); memset(V+ly*256+x*8,c,8); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p.x; o[n++]=p.y; o[n++]=p.face; o[n++]=p.air; o[n++]=p.prone; o[n++]=p.swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=en[i].x; o[n++]=en[i].y; o[n++]=en[i].face; o[n++]=en[i].dir; o[n++]=en[i].dead; o[n++]=en[i].cd; }
  for(i=0;i<4;i++){ o[n++]=pb[i].on?pb[i].xf*2+(pb[i].d>0)+pb[i].y*4096:-1; o[n++]=eb[i].on?eb[i].xf*2+(eb[i].d>0)+eb[i].y*4096:-1; o[n++]=bp[i].on?bp[i].xf*4+(bp[i].d>0)*2+bp[i].kind:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
/* lo que se ve de fondo tiene que ser lo mismo que si se volviera a pintar entero: ni casillas sin cambiar ni rastros del Shogun */
static void limpio(void){
  static u8 a[16384],b[16384]; int i,x,y; u8 bp0=bpx; if(nc) MAL("quedan casillas por cambiar"); memcpy(a,V,16384); memset(V,0,0x1800);
  if(boss){ for(x=3;x<GW;x++) casilla(x,GH-1); memcpy(b,V,16384); for(y=96;y<152;y++) for(x=5;x<30;x++) if(!(bp0!=255&&x>=bp0+2&&x<bp0+5)&&a[(y>>3)*256+x*8+(y&7)]) MAL("rastro del Shogun en %d,%d",x,y); }
  else { for(y=0;y<GH;y++) for(x=0;x<GW;x++) casilla(x,y); for(y=0;y<160;y++) for(x=2;x<30;x++){ i=(y>>3)*256+x*8+(y&7); if(a[i]!=V[i]||(a[i]&&a[i+0x2000]!=V[i+0x2000])) MAL("fondo distinto en %d,%d nivel %d",x,y,lvl+1); } }
  memcpy(V,a,16384); }
static void mirasp(void){ int i; if(nsp>maxsp) maxsp=nsp; if(nsp>28) MAL("sprites %d",nsp); for(i=0;i<32;i++) if(sp[4*i]==208) MAL("sprite en la linea 208"); }
static void prepara(void){ if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } }
static void compara(int semilla,int pasos,int desde){                  /* en el MSX la victoria vuelve al menu; en el QL empieza otra: aqui tambien */
  int lvl_salto=1;
  int a[128],b[128],i,j,q=0,dura=0,visto1[21]={0},est[5]={0},hecho[4]={0},tope=0,golpes=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p.x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p.x+3>=bx0-1&&p.x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(bp[j].on&&abs((bp[j].xf>>5)-p.x)<5) k=bp[j].kind?128:4; }
    if(lvl_salto&&desde&&state==0){ lvl_salto=0; lvl=desde-1; p.x=doorx; p.y=doory; quietos(); haskey=1; cambia(doorx,doory); ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                       /* el disparo para seguir es cosa de esta version */
    ql_teclas(k); ql_paso(); tick(); if(fin){ fin=0; hecho[0]++; lvl=0; load(1); lvl_salto=1; } est[state]++; visto1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: MSX %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else { pinta(); mirasp(); } if(i%97==0&&state==0) limpio();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p.x=doorx; p.y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; cambia(doorx,doory); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; sprites %d; pasos por nivel",semilla,pasos,hecho[0],maxsp); for(i=0;i<20;i++) printf(" %d",visto1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
int main(int c,char**v){
  u8 i,r; for(i=0;i<GH*12;i++) rowof[i]=i/12; for(i=0;i<GH*12+20;i++){ r=i%36; lin[i]=i/36*32+(r<24?r:24+((r-24)*2+1)/3); } rs=0xACE1; musica=1; tope=0xFFFF;
  pila=malloc(1<<20); getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[1]),atoi(v[2]),c>3?atoi(v[3]):0); return 0; }
