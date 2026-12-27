/* El juego del Spectrum en el PC, con el motor imitado en C. pc compara SEMILLA PASOS [NIVEL] | pc auto FOTOGRAMA... | pc menu PREFIJO */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include <sys/mman.h>
static unsigned char*M;                                                    /* la memoria de 4000 a 89FF, en 30000000 */
#define FONDO 0x5D00
#define TRAB 0x7100
#define ATF (M+0x8500)
#define ATT (M+0x8780)
#define PATR (M+0x5800)
#define LISTA(n) ((n)?0x5B80:0x5B00)
static void ronda(void);
#include "datos_pc.h"
#include "juego_pc.h"
volatile u16 tics; volatile u8 tec[9],tema,baja,ay; u8 px,py,t1,t2,uno,rc,ry,rw,rh,rv,ra,lx,ly,lt; u16 cs,cd,lis,lis0,lis1,lisn,ult; static int nson[32],maxrect,guion; static const char*pre;
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
static u8*H8(u16 a){ return a>=0x4000&&a<0x8A00?M+a:(u8*)(0x20000000ul|a); }
void sonido(u8 n){ if(n>17) MAL("efecto %d",n); nson[n]++; } void pontema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; } void leetec(void){} void espera(u8 n){}
void pon(u8 n){ const struct Dib*d; int x,y,s=(px&6)/2,w,h,c,r,k; if(n>=sizeof DIB/sizeof*DIB) MAL("dibujo %d",n); d=&DIB[n]; w=d->w[s]; h=d->h; c=px>>3;
  if(c+w>32||py+h>160) MAL("dibujo %d fuera: %d,%d",n,px,py);
  u8*q=H8(lis); q[0]=c; q[1]=py; q[2]=w; q[3]=h; q[4]=0; lis+=5; k=(lis&0x7F)/5; if((lis&0x7F)>=125||(lis&0x7F)==0) MAL("lista llena"); if(k>maxrect) maxrect=k;
  for(y=0;y<h;y++) for(x=0;x<w;x++){ u8*p=M+TRAB+(py+y)*32+c+x; const u8*e=d->d[s]+2*(y*w+x); *p=*p&e[0]|e[1]; }
  if(!t1) return; { int a=uno?(px+3)>>3:(px+4)>>3,b=uno?a:(px+11)>>3; for(r=py>>3;r<=(py+h-1)>>3;r++) for(x=a;x<=b;x++) if(!(ATT[r*32+x]&0x38)) ATT[r*32+x]=(r==py>>3&&(py&7)>=3)?t1:t2; } }
void repon(void){ u16 l; int y,r; for(l=lis0;l!=lis1;l+=5){ u8*q=H8(l); if(q[2]>5||q[0]+q[2]>32||q[1]+q[3]>160) MAL("rectangulo raro"); for(y=0;y<q[3];y++){ int a=(q[1]+y)*32+q[0]; memcpy(M+TRAB+a,M+FONDO+a,q[2]); } for(r=q[1]>>3;r<=(q[1]+q[3]-1)>>3;r++) memcpy(ATT+r*32+q[0],ATF+r*32+q[0],q[2]); } }
static u8*linea(int y){ return M+(0x4000|(y&7)<<8|(y>>3&7)<<5|(y>>6)<<11); }
static void copia1(u16 a,u16 b){ u16 l; int y,r; for(l=a;l!=b;l+=5){ u8*q=H8(l); for(y=0;y<q[3];y++) memcpy(linea(q[1]+y)+q[0],M+TRAB+(q[1]+y)*32+q[0],q[2]); for(r=q[1]>>3;r<=(q[1]+q[3]-1)>>3;r++) memcpy(PATR+r*32+q[0],ATT+r*32+q[0],q[2]); } }
void copia(void){ copia1(lis0,lis1); copia1(lisn,lis); }
void apaga(void){ memset(PATR,0,640); } void vuelca(u8 n){ int y; for(y=0;y<n;y++) memcpy(linea(y),M+TRAB+32*y,32); }
void ensena(void){ memcpy(M+TRAB,M+FONDO,5120); memcpy(ATT,ATF,640); vuelca(160); memcpy(PATR,ATT,640); }
void baldosa(void){ int y; if(rc>31||ry+rh>160) MAL("casilla fuera %d %d",rc,ry); for(y=0;y<rh;y++) M[FONDO+32*(ry+y)+rc]=H8(cs)[y]; }
static void cuad(int c,int f,const u8*d,u8 a){ int y; if(c<0||c>31||f<0||f>23) MAL("cuadro fuera %d %d",c,f); for(y=0;y<8;y++) linea(f*8+y)[c]=d[y]; PATR[f*32+c]=a; }
void rect(void){ int x,y; u8 d[8]; memset(d,rv,8); for(y=0;y<rh;y++) for(x=0;x<rw;x++) cuad(rc+x,ry+y,d,ra); }
static const char QF[]="MNVW";
void letra(u8 c){ u8 d[8]={0}; int r,i,y=0; u16 b; if(c<32||c>90||(c!=32&&!FUENTE[c-32])) MAL("letra %c",c); b=FUENTE[c-32]; if(strchr(QF,c)){ memcpy(d,FINAS+7*(strchr(QF,c)-QF),7); } else for(r=0;r<5;r++){ u8 k=b>>(12-3*r)&7,v=((k&4?0x30:0)|(k&2?0xC:0)|(k&1?3:0))<<1; for(i=0;i<=(r&1);i++) d[y++]=v; } cuad(lx,ly,d,lt); }
void deslz(void){ const u8*s=H8(cs); u8*d=H8(cd); for(;;){ u8 t=*s++; int l,o; if(t==127) break; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l--;d++) *d=d[-o]; } }
static void vuelcapantalla(FILE*f){ fwrite(M+0x4000,1,6912,f); }
static void foto(const char*n){ FILE*f=fopen(n,"wb"); vuelcapantalla(f); fclose(f); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p.x; o[n++]=p.y; o[n++]=p.face; o[n++]=p.air; o[n++]=p.prone; o[n++]=p.swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=en[i].x; o[n++]=en[i].y; o[n++]=en[i].face; o[n++]=en[i].dir; o[n++]=en[i].dead; o[n++]=en[i].cd; }
  for(i=0;i<4;i++){ o[n++]=pb[i].on?pb[i].xf*2+(pb[i].d>0)+pb[i].y*4096:-1; o[n++]=eb[i].on?eb[i].xf*2+(eb[i].d>0)+eb[i].y*4096:-1; o[n++]=bp[i].on?bp[i].xf*4+(bp[i].d>0)*2+bp[i].kind:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
/* al quitar lo movil tiene que quedar el fondo limpio, en la pantalla de verdad */
static void limpio(void){ int y; lis0=LISTA(cual); lis1=lfin; repon(); copia1(lis0,lis1); lfin=LISTA(cual); for(y=0;y<160;y++) if(memcmp(linea(y),M+FONDO+32*y,32)) MAL("queda rastro en la linea %d, nivel %d",y,lvl+1); if(memcmp(PATR,ATF,640)) MAL("queda color, nivel %d",lvl+1); }
static void mirabarra(void){ int i; for(i=0;i<10;i++) if((PATR[23*32+10+2*i]!=0)!=(i<bhp)) MAL("la barra del Shogun no dice %d",bhp); }
static void compara(int semilla,int pasos,int desde){                  /* en el Spectrum la victoria vuelve al menu; en el QL empieza otra: aqui tambien */
  int lvl_salto=1;
  int a[128],b[128],i,j,q=0,dura=0,visto1[21]={0},est[5]={0},hecho[4]={0},tope=0,golpes=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p.x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p.x+3>=bx0-1&&p.x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(bp[j].on&&abs((bp[j].xf>>5)-p.x)<5) k=bp[j].kind?128:4; }
    if(lvl_salto&&desde&&state==0){ lvl_salto=0; lvl=desde-1; p.x=doorx; p.y=doory; quietos(); haskey=1; ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                       /* el disparo para seguir es cosa de esta version */
    ql_teclas(k); ql_paso(); tick(); if(fin){ fin=0; hecho[0]++; lvl=0; load(1); lvl_salto=1; } est[state]++; visto1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: Spectrum %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else if(i&1) pinta(); if(i%97==0&&state==0) limpio(); if(boss&&state==0&&!hud&&!msg) mirabarra();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p.x=doorx; p.y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; cambia(doorx,doory); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; rectangulos %d; pasos por nivel",semilla,pasos,hecho[0],maxrect); for(i=0;i<20;i++) printf(" %d",visto1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
static void vermenu(void){ guion=1; menu(); printf("sale del menu; musica %d, joystick %d, tema %d\n",musica,joy,tema); }
int main(int c,char**v){
  int i; char s[300]; M=mmap((void*)0x30000000,0x10000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0); pila=malloc(1<<20); memcpy(BALD,BALD0,sizeof BALD0); memcpy(NIVELES,NIV0,sizeof NIV0); memcpy(MENU,MENU0,sizeof MENU0); inicia();
  if(!strcmp(v[1],"compara")){ getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[2]),atoi(v[3]),c>4?atoi(v[4]):0); return 0; }
#ifdef AUTO
  if(!strcmp(v[1],"auto")){ int k=0; i=2; empieza(); for(;;){ k++; while(i<c&&atoi(v[i])==k){ vuelcapantalla(stdout); i++; } if(i>=c) return 0; if(vuelta()) empieza(); } }
#endif
  if(!strcmp(v[1],"fotos")){                                                /* escenas preparadas, para capturas */
#define FOTO(...) do{ quietos(); fc=2; ec=9; pinta(); sprintf(s,"%s_",v[2]); sprintf(s+strlen(s),__VA_ARGS__); strcat(s,".scr"); foto(s); }while(0)
#define PON(n,a,b,f) do{ lvl=n-1; load(1); prepara(); p.x=a; p.y=b; p.face=f; }while(0)
#define YA(n) do{ prepara(); sprintf(s,"%s_%s.scr",v[2],n); foto(s); }while(0)
    for(i=1;i<20;i++){ lvl=i-1; load(1); prepara(); FOTO("nivel%d",i); }
    PON(4,4,6,1); FOTO("escalera"); PON(10,16,9,1); FOTO("cuerda"); PON(10,5,9,-1); FOTO("rocas");
    PON(1,21,13,1); en[nen-1].x=22; p.air=3; quietos(); p.ja=3; fc=2; ec=9; pinta(); sprintf(s,"%s_salto.scr",v[2]); foto(s);
    PON(1,11,13,1); p.prone=1; en[nen-1].x=15; en[nen-1].face=-1; eb[0].on=1; eb[0].d=-1; eb[0].xf=(13*8+2)*4; eb[0].y=13*12+5; FOTO("agacha");
    PON(1,10,13,1); p.swing=3; en[nen-1].x=14; en[nen-1].face=-1; pb[0].on=1; pb[0].d=1; pb[0].xf=(12*8+4)*4; pb[0].y=13*12+5; FOTO("disparo");
    PON(20,5,13,1); YA("final");
    for(i=1;i<4;i++){ PON(20,6,13,1); state=0; bshow=1; nuevo=2; prepara(); bx0=i==3?19:21; bphase=i; bhp=i==1?9:i==2?5:2; lives=3; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1; if(i==1){ bp[0].on=1; bp[0].kind=0; bp[0].d=-1; bp[0].xf=14*32; p.air=3; } if(i==2){ bp[0].on=1; bp[0].kind=1; bp[0].d=-1; bp[0].xf=15*32; p.prone=1; bjt=4; } if(i==3){ bst=3; bt1=60; p.swing=2; pb[0].on=1; pb[0].d=1; pb[0].xf=11*32; pb[0].y=13*12+5; } FOTO("fase%d",i); }
    bhp=1; bossDamage(); YA("victoria"); PON(3,9,13,1); FOTO("x"); state=1; nuevo=1; YA("superado"); PON(4,9,13,1); FOTO("x"); state=2; score=8700; nuevo=1; YA("derrota"); return 0; }
  if(!strcmp(v[1],"menu")){ pre=v[2]; vermenu(); }
  return 0;
}
static void ronda(void){                                                   /* recorrido del menu: F fuego, A abajo, numeros foto */
  static const char G[]=".1.A.F.2.F.A.F.3.F.A.F.A.F.4.A.F"; static int f; char s[300]; memset((void*)tec,0,9); if(f%6==0){ char q=G[f/6]; if(!q) MAL("menu sin salida"); if(q>='0'&&q<='9'){ sprintf(s,"%s_menu%c.scr",pre,q); foto(s); } if(q=='F') tec[7]=1; if(q=='A') tec[1]=1; } f++; }
