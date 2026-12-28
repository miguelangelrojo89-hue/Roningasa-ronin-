/* El juego del Oric en el PC, con el motor imitado en C, paso a paso junto al del QL. pc SEMILLA PASOS [NIVEL], pc foto CARPETA, pc manual CARPETA, o pc guion DESDE HASTA PASOS (para compararlo con sim65) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "datos_pc.h"
#include "juego_pc.h"
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
#define NS 25
u8 PANT[8000],TEXTO[120],g[512],vn[NS],vx[NS],vy[NS],buf[84*12],ax,ay,px,pl,pt,lx,ly,lw,lh,lv,tec[8],joy,joyt,tema,baja; volatile u16 tics; const u8*cs; u8*cd; static int nson[32],maxnd,saltados; static u8 suc[15][28],ov[NS],ox[NS],oy_[NS];
static u8 cas(void){ return ax>=28||ay>=15?B_COL1:g[ay*32+ax]; } u8 cell(void){ return CARS[cas()]; } u8 solid(void){ return DURA[cas()]&1; } u8 supp(void){ u8 r; if(DURA[cas()]&2) return 1; ay++; r=(DURA[cas()]&5)!=0; ay--; return r; }
void pontema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; } void sonido(u8 n){ if(n>17) MAL("efecto %d",n); nson[n]++; } void leetec(void){} void espera(u8 t){}
static void pon_(int x,int y,u8 v){ if(x<0||x>39||y<0||y>199) MAL("fuera de la pantalla: %d,%d nivel %d",x,y,lvl+1); if(!(v&0x60)&&(v&0x18)>16) MAL("cambio de modo"); PANT[y*40+x]=v; }
void pieza(void){ int y; if(pt>=NBAL) MAL("pieza %d",pt); for(y=0;y<12;y++) pon_(px,pl+y,BALD[pt*12+y]); }
void letra(u8 c){ int y; if(c<32||c>95) MAL("letra %d",c); for(y=0;y<8;y++) pon_(lx,ly+y,0x40|LETRAS[(c-32)*8+y]); lx++; }
void llena(void){ int x,y; if(!lw||!lh) MAL("caja vacia"); for(y=0;y<lh;y++) for(x=0;x<lw;x++) pon_(lx+x,ly+y,lv); }
void deslz(void){ const u8*s=cs; u8*d=cd; for(;;){ int t=*s++,l,o; if(t==127) return; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l--;d++) *d=d[-o]; } }
static int n_; static void ensucia(int c,int f){ if(c<0||c>27||f<0||f>14||suc[f][c]||(DURA[g[f*32+c]]&1)) return; suc[f][c]=1; n_++; }
void cambia(void){ g[ay*32+ax]=pt; if(!suc[ay][ax]) n_++; suc[ay][ax]=1; }
void vaciad(void){ memset(vn,255,NS); memset(ov,255,NS); memset(suc,0,sizeof suc); n_=0; }
static void ocupa(int n,int x,int y){ int c,f; if(n>=NSPR) MAL("dibujo %d",n); for(f=y/12;f<=(y+SPRA[n]-1)/12;f++) for(c=0;c<SPRW[n];c++) ensucia(x+c-1,f); }
void dibuja(void){ int i,f,c,y; for(i=0;i<NS;i++){ int n=vn[i],x=0,yy=0; if(n!=255){ if(vx[i]>191||vy[i]+SPRA[n]>191) MAL("dibujo %d (%d) en %d,%d nivel %d",i,n,vx[i],vy[i],lvl+1); n+=vx[i]%6/2; x=vx[i]/6; yy=vy[i]; if(n==ov[i]&&x==ox[i]&&yy==oy_[i]) continue; if(n_>=60){ saltados++; continue; } } else if(ov[i]==255) continue;
    if(ov[i]!=255) ocupa(ov[i],ox[i],oy_[i]); ov[i]=n; ox[i]=x; oy_[i]=yy; if(n!=255) ocupa(n,x,yy); } if(n_>84) MAL("demasiadas casillas: %d",n_); if(n_>maxnd) maxnd=n_;
  for(f=0;f<15;f++) for(c=0;c<28;c++) if(suc[f][c]) for(y=0;y<12;y++){ u8 v=BALD[g[f*32+c]*12+y]; for(i=NS-1;i>=0;i--) if(ov[i]!=255){ int n=ov[i],k=c+1-ox[i],l=f*12+y-oy_[i]; if(k<0||k>=SPRW[n]||l<0||l>=SPRA[n]) continue; v=(v&SPRP[n][k*2*SPRA[n]+l])|SPRP[n][(k*2+1)*SPRA[n]+l]; } PANT[(Y0+f*12+y)*40+6+c]=v; }
  memset(suc,0,sizeof suc); n_=0; }
static void PUERTA_(void){ ax=doorx; ay=doory; pt=B_PUERTAA; cambia(); }
/* la pantalla, como la pinta el chip del Oric: 224 lineas de 40 columnas; cada una empieza en blanco sobre negro */
static void foto(const char*car,const char*nom){ char f[300]; FILE*o; int x,y,i; static u8 im[224][240]; for(y=0;y<224;y++){ int t=7,p=0; for(x=0;x<40;x++){ u8 c=y<200?PANT[y*40+x]:TEXTO[(y-200)/8*40+x],q=0; if(!(c&0x60)){ if((c&0x18)==0) t=c&7; else if((c&0x18)==16) p=c&7; } else q=y<200?c&63:LETRAS[((c&127)-32)*8+(y&7)]; for(i=0;i<6;i++){ int v=q>>(5-i)&1?t:p; im[y][x*6+i]=c&128?7-v:v; } } }
  sprintf(f,"%s/%s.ppm",car,nom); o=fopen(f,"wb"); fprintf(o,"P6 264 240 255\n"); for(y=-8;y<232;y++) for(x=-12;x<252;x++){ int c=x<0||y<0||x>239||y>223?0:im[y][x]; u8 q[3]={c&1?255:0,c&2?255:0,c&4?255:0}; fwrite(q,1,3,o); } fclose(o); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p_x; o[n++]=p_y; o[n++]=p_face; o[n++]=p_air; o[n++]=p_prone; o[n++]=p_swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=e_x[i]; o[n++]=e_y[i]; o[n++]=e_face[i]; o[n++]=e_dir[i]; o[n++]=e_dead[i]; o[n++]=e_cd[i]; }
  for(i=0;i<4;i++){ o[n++]=a_on[i]?a_xf[i]*2+(a_d[i]>0)+a_y[i]*4096:-1; o[n++]=a_on[i+4]?a_xf[i+4]*2+(a_d[i+4]>0)+a_y[i+4]*4096:-1; o[n++]=b_on[i]?b_xf[i]*4+(b_d[i]>0)*2+b_kind[i]:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
/* el fondo tiene que ser el mismo que si se pintara entero otra vez: se quitan los personajes y se mira */
static void limpio(void){ int x,y,l; u8 a[NS]; if(boss) return; memcpy(a,vn,NS); memset(vn,255,NS); dibuja(); for(y=0;y<GH;y++) for(x=0;x<GW;x++) for(l=0;l<12;l++) if(PANT[(Y0+y*12+l)*40+6+x]!=BALD[g[y*32+x]*12+l]) MAL("fondo distinto en %d,%d nivel %d",x,y,lvl+1); memcpy(vn,a,NS); dibuja(); }
static void prepara(void){ if(nuevo==2){ nuevo=0; if(boss&&bshow){ quitacartel(); marcador(); mensaje(); } else entrada(); } else if(nuevo){ nuevo=0; aviso(); } }
static void compara(int semilla,int pasos,int desde){                  /* aqui la victoria vuelve al menu; en el QL empieza otra: aqui tambien */
  int lvl_salto=1;
  int a[128],b[128],i,j,q=0,dura=0,visto1[21]={0},est[5]={0},hecho[4]={0},tope=0,golpes=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p_x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p_x+3>=bx0-1&&p_x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(b_on[j]&&abs((b_xf[j]>>5)-p_x)<5) k=b_kind[j]?128:4; }
    if(lvl_salto&&desde&&state==0){ lvl_salto=0; lvl=desde-1; p_x=doorx; p_y=doory; quietos(); haskey=1; PUERTA_(); ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                       /* el disparo para seguir es cosa de esta version */
    ql_teclas(k); ql_paso(); tick(); if(fin){ fin=0; hecho[0]++; lvl=0; load(1); lvl_salto=1; } est[state]++; visto1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: Oric %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else { pinta();  } tics++; if(i%97==0&&state==0) limpio();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p_x=doorx; p_y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; PUERTA_(); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; rehechas %d; pasos por nivel",semilla,pasos,hecho[0],maxnd); for(i=0;i<20;i++) printf(" %d",visto1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
static void paso_(int n,int q){ while(n--){ k=q; lives=3; tick(); prepara(); if(state==0) pinta(); tics++; } }
static void fotos(const char*c){ int i,t; char s[40]; menupic(); for(i=0;i<5;i++){ const char*o[]={"JUGAR","CONTROLES","COMO SE JUEGA","JOYSTICK: NO","MUSICA: SI"}; caja(9,158+i*8,1,8,i?16:16+ROJ); centro(158+i*8,o[i],i?BLA:AMA); caja(30,158+i*8,1,8,16); } for(i=0;i<130;i++) paseo(); foto(c,"01_menu"); hoja(CON); foto(c,"02_controles"); hoja(AYU); foto(c,"03_ayuda");
  for(i=0;i<19;i++){ lvl=i; load(i==0); prepara(); cheat=0; lives=3; score=1700*i; coins=(7*i)%50; hud=1; for(t=0;t<46+i*7&&state==0;t++){ k=(t%40<26?16:2)|(t%17<4?64:0); tick(); if(nuevo) break; pinta(); tics++; } nuevo=0; sprintf(s,"n%02d",i+1); foto(c,s); }
  state=1; wc=0; aviso(); foto(c,"p_superado"); lvl=4; load(0); prepara(); state=2; score=12300; aviso(); foto(c,"p_fin"); lvl=19; load(0); prepara(); foto(c,"s0_cartel"); for(i=0;i<151;i++){ k=0; tick(); if(nuevo){ nuevo=0; quitacartel(); marcador(); mensaje(); } } score=31200; coins=24; hud=3; paso_(118,0); foto(c,"s1_fase"); bphase=2; bhp=5; msg=hud=1; paso_(66,0); foto(c,"s2_fase"); bphase=3; bhp=2; bst=0; batk=1; msg=hud=1; for(i=0;i<4;i++) b_on[i]=0; for(i=0;i<400&&bst!=3&&state==0;i++) paso_(1,p_x<14?4:0); paso_(20,0); foto(c,"s3_fase"); state=4; score=40300; aviso(); foto(c,"z_victoria"); }
/* las escenas del manual */
static void coloca_(int n,int x,int y,int f){ int i; for(i=0;i<8;i++) a_on[i]=0; lives=3; lvl=n-1; state=0; load(1); nuevo=0; entrada(); p_x=x; p_y=y; p_face=f; }
static void tira_(int i,int x,int d){ a_on[i]=1; a_d[i]=d; a_xf[i]=x*4; a_y[i]=13*12+5; }
static void para_(const char*c,const char*n){ p_mx=p_my=0; fc=2; ec=9; pinta(); foto(c,n); }
static void manual_(const char*c){ int i; char s[20]; cheat=0;
  menupic(); for(i=0;i<5;i++){ const char*o[]={"JUGAR","CONTROLES","COMO SE JUEGA","JOYSTICK: NO","MUSICA: SI"}; caja(9,158+i*8,1,8,i?16:16+ROJ); centro(158+i*8,o[i],i?BLA:AMA); caja(30,158+i*8,1,8,16); } for(i=0;i<200;i++) paseo(); foto(c,"menu1");
  for(i=1;i<20;i++){ coloca_(i,0,0,1); load(1); entrada(); quietos(); sprintf(s,"nivel%d",i); para_(c,s); }
  coloca_(4,4,6,1); quietos(); para_(c,"escalera"); coloca_(10,16,9,1); quietos(); para_(c,"cuerda"); coloca_(10,5,9,-1); quietos(); para_(c,"rocas");
  coloca_(1,21,13,1); e_x[nen-1]=22; quietos(); p_air=3; p_ja=3; para_(c,"salto");
  coloca_(1,11,13,1); p_prone=1; e_x[nen-1]=15; e_face[nen-1]=-1; tira_(4,13*8+2,-1); quietos(); para_(c,"agacha");
  coloca_(1,10,13,1); p_swing=3; e_x[nen-1]=14; e_face[nen-1]=-1; tira_(0,12*8+4,1); quietos(); para_(c,"disparo");
  for(i=1;i<4;i++){ coloca_(20,6,13,1); state=0; bshow=1; entrada(); quitacartel(); bx0=i==3?19:21; bphase=i; bhp=i==1?9:i==2?5:2; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1; quietos();
    if(i==1){ b_on[0]=1; b_kind[0]=0; b_d[0]=-1; b_xf[0]=14*32; p_air=3; } if(i==2){ b_on[0]=1; b_kind[0]=1; b_d[0]=-1; b_xf[0]=15*32; p_prone=1; } if(i==3){ bst=3; bt1=60; p_swing=2; tira_(0,11*8,1); } sprintf(s,"fase%d",i); para_(c,s); }
  score=40300; state=4; aviso(); foto(c,"victoria"); }
#include "guion.h"
void apunta(u8 q){ if(q<10) printf("%u nivel %u: %04x %04x\n",q,lvl+1,s1,s2); }
int main(int c,char**v){ tablas(); if(!strcmp(v[1],"foto")){ fotos(v[2]); return 0; } if(!strcmp(v[1],"manual")){ manual_(v[2]); return 0; } if(!strcmp(v[1],"guion")){ guion(atoi(v[2]),atoi(v[3]),atoi(v[4])); return 0; }
  if(!strcmp(v[1],"ver")){ FILE*f=fopen(v[2],"rb"); fread(PANT,1,8000,f); fread(TEXTO,1,120,f); foto(v[3],v[4]); return 0; } if(!strcmp(v[1],"v")){ FILE*f; lvl=atoi(v[2]); load(1); nuevo=0; entrada(); f=fopen(v[4],"wb"); fwrite(PANT,1,8000,f); fwrite(TEXTO,1,120,f); fclose(f); return 0; }
  pila=malloc(1<<20); getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[1]),atoi(v[2]),c>3?atoi(v[3]):0); if(saltados) printf("  %d dibujos aplazados\n",saltados); return 0; }
