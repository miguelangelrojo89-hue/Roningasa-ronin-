/* El juego del CPC en el PC, para probarlo. pc compara SEMILLA PASOS | pc fotos PREFIJO | pc menu PREFIJO */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#define BASE ((unsigned long)tr0&~0xFFFFul)
static void ronda(void);
static void traza(void);
#include "juego_pc.h"
#include "hoja.h"
volatile u16 tics; static int guion; static const char*pre; volatile u8 tec[10],tema,baja; u8 px,py,cb,ph,rc,ry,rw,rh,rv,lx,ly,lt,lh; u16 cs,cd,ts,lis,lis0,lis1,tr0[192],tr1[192]; u8 BALD[2048]; u16 FUENTE[59];
static u8*vram,*fondo,chip[16],visto; static int nson[32],maxrect;
#define H8(a) ((u8*)(BASE|(u16)(a)))
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
static u16 l16(u16 a){ return H8(a)[0]|H8(a)[1]<<8; }
static void vale(u16 a){ if(a<0x8000||(a&0x7FF)>=2016) MAL("escribe fuera de la pantalla: %04x",a); }
static u8 dos_(u8 c){ return (c&1?0x80:0)|(c&4?0x20:0)|(c&2?8:0)|(c&8?2:0); }
void sonido(u8 n){ nson[n]++; } void pontema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; }
void crtc12(u8 v){ visto=v==0x30; traza(); } void crtcreg(u8 r,u8 v){} void borde(u8 c){}  void tinta(u8 n,u8 c){ chip[n]=c; }
void pon(u8 n){ int x,y,w=HOJA[n].w,h=HOJA[n].h; if(n>=sizeof HOJA/sizeof*HOJA) MAL("dibujo %d",n); if(px+w/2>84||py+h>166+(state?20:0)) MAL("dibujo %d fuera: %d,%d",n,px,py);
  u16 t=ts+2*py; u8*q=H8(lis); q[0]=t; q[1]=t>>8; q[2]=px; q[3]=w/2; q[4]=h; lis+=5; if(lis-lis0>240) MAL("lista llena");
  for(y=0;y<h;y++) for(x=0;x<w;x++){ s8 c=HOJA[n].d[y*w+x]; if(c>=0){ u16 a=l16(ts+2*(py+y))+px+x/2; vale(a); vram[a]=x&1?vram[a]&0xAA|dos_(c)>>1:vram[a]&0x55|dos_(c); } } }
void borra(void){ u16 l; int y,n=0; for(l=lis0;l!=lis1;l+=5,n++){ u8*q=H8(l); u16 t=q[0]|q[1]<<8; if(q[3]>12) MAL("ancho %d",q[3]); for(y=0;y<q[4];y++){ u16 a=l16(t+2*y)+q[2]; vale(a); vale(a+q[3]-1); memcpy(vram+a,fondo+(a&0x3FFF),q[3]); } } if(n>maxrect) maxrect=n; if(n>48) MAL("demasiados"); }
void baldosa(void){ int y; for(y=0;y<11;y++) memcpy(fondo+((tr0[py+y]+px)&0x3FFF),H8(cs)+3*y,3); }
void aplica(void){ memcpy(vram+ph*256,fondo,16384); } void guarda(void){ memcpy(fondo,vram+ph*256,16384); }
void deslz(void){ const u8*s=(cb==0xC4?B4:cb==0xC5?B5:B7)+cs-0x4000; u8*d=cd==0xC000?vram+cd:H8(cd),*d0=d; for(;;){ u8 t=*s++; int l,o; if(t==127) break; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l;l--,d++) *d=d[-o]; } if(d-d0!=(cd==0xC000?16128:480)&&d-d0!=165*84) MAL("lz %ld",(long)(d-d0)); }
void ordena(void){ int y; for(y=0;y<192;y++) memcpy(vram+tr0[y],vram+0xC000+84*y,84); }
void rect(void){ int y; if(rc+rw>84||ry+rh>192) MAL("caja fuera %d %d %d %d",rc,ry,rw,rh); for(y=0;y<rh;y++){ memset(vram+tr0[ry+y]+rc,rv,rw); memset(vram+tr1[ry+y]+rc,rv,rw); } }
void letra(u8 c){ int r,i,j; u16 b; if(c<32||c>90||(c!=32&&!FUENTE[c-32])) MAL("letra %c",c); if(lx>82||ly+5*lh>192) MAL("letra fuera %d %d",lx,ly); b=FUENTE[c-32]<<1;
  for(r=0;r<5;r++){ u8 k=b>>13; b<<=3; for(j=0;j<lh;j++) for(i=0;i<2;i++){ u16 a=0x4000*i+tr0[ly+r*lh+j]+lx; vram[a]=lt&((k&4?170:0)|(k&2?85:0)); vram[a+1]=lt&(k&1?170:0); } } }
static void foto(const char*n){ FILE*f=fopen(n,"wb"); int x,y,i; fprintf(f,"P6 672 384 255\n"); for(y=0;y<384;y++) for(x=0;x<168;x++){ u8 v=vram[tr0[y/2]+(visto?0x4000:0)+x/2]; if(x&1) v<<=1; i=(v>>7)|(v>>5&1)<<2|(v>>3&1)<<1|(v>>1&1)<<3; for(int k=0;k<4;k++) fwrite(CHIP[chip[i]&31],1,3,f); } fclose(f); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p.x; o[n++]=p.y; o[n++]=p.face; o[n++]=p.air; o[n++]=p.prone; o[n++]=p.swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=en[i].x; o[n++]=en[i].y; o[n++]=en[i].face; o[n++]=en[i].dir; o[n++]=en[i].dead; o[n++]=en[i].cd; }
  for(i=0;i<4;i++){ o[n++]=pb[i].on?pb[i].xf*2+(pb[i].d>0)+pb[i].y*4096:-1; o[n++]=eb[i].on?eb[i].xf*2+(eb[i].d>0)+eb[i].y*4096:-1; o[n++]=bp[i].on?bp[i].xf*4+(bp[i].d>0)*2+bp[i].kind:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
static void limpio(void){ int b,y; for(b=0;b<2;b++){ usa(buf^1); borra(); } for(b=0;b<2;b++) for(y=0;y<165;y++) if(memcmp(vram+(b?tr1:tr0)[y],fondo+(tr0[y]&0x3FFF),84)) MAL("queda rastro en la linea %d, nivel %d",y,lvl+1); }
static void mirabarra(void){ int b,i; for(b=0;b<2;b++) for(i=0;i<10;i++) if((vram[(b?tr1:tr0)[186]+19+i*6]!=0)!=(i<bhp)) MAL("la barra del Shogun no dice %d",bhp); }
static void compara(int semilla,int pasos,int desde){                  /* en el CPC la victoria vuelve al menu; en el QL empieza otra: aqui tambien */
  int lvl_salto=1;
  int a[128],b[128],i,j,q=0,dura=0,visto1[21]={0},est[5]={0},hecho[4]={0},tope=0,golpes=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p.x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p.x+3>=bx0-1&&p.x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(bp[j].on&&abs((bp[j].xf>>5)-p.x)<5) k=bp[j].kind?128:4; }
    if(lvl_salto&&desde&&state==0){ lvl_salto=0; lvl=desde-1; p.x=doorx; p.y=doory; quietos(); haskey=1; ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                       /* el disparo para seguir es cosa del CPC */
    ql_teclas(k); ql_paso(); tick(); if(fin){ fin=0; hecho[0]++; lvl=0; load(1); lvl_salto=1; } est[state]++; visto1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: CPC %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else if(i&1) pinta(); if(i%97==0&&state==0) limpio(); if(boss&&state==0&&!hud&&!msg) mirabarra();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p.x=doorx; p.y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; cambia(doorx,doory); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; rectangulos %d; pasos por nivel",semilla,pasos,hecho[0],maxrect); for(i=0;i<20;i++) printf(" %d",visto1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
static int ntr=-1,otr; static void traza(void){ if(ntr<0) return; if(ntr&&ntr%25==0) printf("T %d %d %d %d %d %d %d\n",ntr,score,p.x&255,p.y&255,rs,lvl,lives&255); if(ntr++>otr) exit(0); }
static void tecla(int t,int n){ while(n--){ k=t; tick(); if(nuevo) prepara(); else if(n&1) pinta(); } }
int main(int c,char**v){
  int i; char s[200]; vram=calloc(1,65536); fondo=calloc(1,16384); pila=malloc(1<<20); memcpy(BALD,BALD0,sizeof BALD0); memcpy(FUENTE,FUENTE0,sizeof FUENTE0); inicia();
  if(!strcmp(v[1],"compara")){ getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[2]),atoi(v[3]),c>4?atoi(v[4]):0); return 0; }
  if(!strcmp(v[1],"fotos")){ srand(3);
    for(i=0;i<20;i++){ lvl=i; load(1); prepara(); if(i==19){ sprintf(s,"%s_final.ppm",v[2]); foto(s); tecla(0,152); lives=9; } tecla(16,14); tecla(64,1); tecla(16,12+i); tecla(20,6); tecla(64,3); lives=9; sprintf(s,"%s_%02d.ppm",v[2],i+1); foto(s); }
    bphase=2; bhp=5; bflash=30; pinta(); bflash=0; tecla(0,60); lives=9; sprintf(s,"%s_f2.ppm",v[2]); foto(s); bphase=3; bhp=1; bflash=30; pinta(); bflash=0; bst=3; bt1=70; tecla(0,20); sprintf(s,"%s_f3.ppm",v[2]); foto(s);
    bflash=0; bossDamage(); prepara(); sprintf(s,"%s_victoria.ppm",v[2]); foto(s); lvl=3; load(1); prepara(); tecla(16,9); state=1; score=4500; nuevo=1; prepara(); sprintf(s,"%s_superado.ppm",v[2]); foto(s); state=2; nuevo=1; prepara(); sprintf(s,"%s_derrota.ppm",v[2]); foto(s); }
#ifdef AUTO
  if(!strcmp(v[1],"auto")){ otr=atoi(v[2]); ntr=0; for(;;){ empieza(); while(!vuelta()); } }
#endif
  if(!strcmp(v[1],"manual")){                                              /* fotos para cpc/manual */
#define FOTO(...) do{ quietos(); fc=2; ec=9; pinta(); sprintf(s,__VA_ARGS__); foto(s); }while(0)
#define PON(n,a,b,f) do{ lvl=n-1; load(1); prepara(); p.x=a; p.y=b; p.face=f; }while(0)
    for(i=1;i<20;i++){ lvl=i-1; load(1); prepara(); FOTO("%s_nivel%d.ppm",v[2],i); }
    PON(4,4,6,1); FOTO("%s_escalera.ppm",v[2]); PON(10,16,9,1); FOTO("%s_cuerda.ppm",v[2]);
    PON(1,21,13,1); en[nen-1].x=22; p.air=3; quietos(); p.ja=3; fc=2; ec=9; pinta(); sprintf(s,"%s_salto.ppm",v[2]); foto(s);
    PON(1,11,13,1); p.prone=1; en[nen-1].x=15; en[nen-1].face=-1; eb[0].on=1; eb[0].d=-1; eb[0].xf=(13*8+2)*4; eb[0].y=13*12+5; FOTO("%s_agacha.ppm",v[2]);
    PON(1,10,13,1); p.swing=3; en[nen-1].x=14; en[nen-1].face=-1; pb[0].on=1; pb[0].d=1; pb[0].xf=(12*8+4)*4; pb[0].y=13*12+5; FOTO("%s_disparo.ppm",v[2]); PON(10,5,9,-1); FOTO("%s_rocas.ppm",v[2]);
    for(i=1;i<4;i++){ PON(20,6,13,1); state=0; bshow=1; nuevo=2; prepara(); bx0=i==3?19:21; bphase=i; bhp=i==1?9:i==2?5:2; lives=3; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1; if(i==1){ bp[0].on=1; bp[0].kind=0; bp[0].d=-1; bp[0].xf=14*8*4; } if(i==2){ bjt=4; bp[0].on=1; bp[0].kind=1; bp[0].d=-1; bp[0].xf=13*8*4; } if(i==3){ bst=3; bt1=50; btx=20; p.x=11; }
      tintas(TFASE[i-1]); FOTO("%s_fase%d.ppm",v[2],i); }
    bhp=1; bossDamage(); prepara(); sprintf(s,"%s_victoria.ppm",v[2]); foto(s); return 0; }
  if(!strcmp(v[1],"menu")){ guion=1; pre=v[2]; menu(); printf("sale del menu; musica %d, tema %d\n",musica,tema); }
  return 0;
}
static void ronda(void){                                                   /* recorrido del menu: F fuego, A abajo, numeros foto */
  static const char G[]="..1.AF.2.F.AAF.3.F.AAAF.4.F.AAF..."; static int f; char s[200]; memset((void*)tec,0,10); if(f%6==0){ char c=G[f/6]; if(!c) MAL("menu sin salida"); if(c>='0'&&c<='9'){ visto=0; sprintf(s,"%s_menu%c.ppm",pre,c); foto(s); } } else if(f%6<4){ char c=G[f/6]; tec[5]=c=='F'?128:0; tec[8]=c=='A'?32:0; } f++; }
