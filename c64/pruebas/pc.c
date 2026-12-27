/* El juego del C64 en el PC, con el motor imitado en C, paso a paso junto al del QL. pc SEMILLA PASOS [NIVEL], o pc foto CARPETA (dibuja las pantallas), o pc manual CARPETA (las del manual) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "datos_pc.h"
#include "juego_pc.h"
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
static u8 boss; u8 PUNT[8192],PANT[1024],COLO[1024],g[480],paleta[32],paletah[32],vx[40],vy[40],vp[40],vc[40],vn,zl[4],zv[4],nz,modo0,ax,ay,px,pl,ph,pt,lx,ly,la,lw,lh,lv,tec[8],tema; volatile u8 joy; volatile u16 tics; const u8*cs; u8*cd; static int oye,nson[32],maxsp,tapados,tapaj,sucesos,encendida;
static struct{ int n,l[80],h[80],x[80],y[80],p[80],c[80],m0; } L; u8 cell(void){ return ax>=28||ay>=15?'=':g[ay*32+ax]; } static u8 dura_(u8 c){ return c=='#'||c=='='||c=='r'||c=='x'; } u8 solid(void){ return dura_(cell()); } u8 supp(void){ u8 c=cell(); if(c=='H'||c=='-') return 1; ay++; c=cell(); ay--; return c=='H'||dura_(c); }
void sid_tema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; } void sid_efecto(u8 n){ if(n>17) MAL("efecto %d",n); nson[n]++; if(oye) printf("E %d %d\n",(int)tics,n); } void leetec(void){} void espera(u8 t){} void apaga(void){ encendida=0; } void enciende(void){ encendida=1; }
static void cuadro(int f,int c,const u8*q){ int i; if(q[0]==255) return; if(f>24||c>39) MAL("cuadro %d,%d",f,c); for(i=0;i<3;i++) if(q[i]>22) MAL("tinta %d",q[i]); PANT[f*40+c]=paletah[q[0]]|paleta[q[1]]; COLO[f*40+c]=paleta[q[2]]; }
void pieza(void){ const u8*q=BALD+pt*18; int y; if(pt>=NBAL||px>39||pl+ph>200) MAL("pieza %d en %d,%d",pt,px,pl); for(y=0;y<ph;y++) PUNT[((pl+y)>>3)*320+px*8+((pl+y)&7)]=q[y]; cuadro(pl>>3,px,q+12); if(ph>=12) cuadro((pl>>3)+1,px,q+15); }
void letra(u8 c){ if(c<32||c>95||lx>39||ly>24||(c!=32&&!memcmp(LETRAS+(c-32)*8,LETRAS,8))) MAL("letra %d en %d,%d",c,lx,ly); memcpy(PUNT+ly*320+lx*8,LETRAS+(c-32)*8,8); PANT[ly*40+lx]=la; lx++; }
void llena(void){ int x,y; if(lx+lw>40||ly+lh>25||!lw) MAL("caja %d,%d %dx%d",lx,ly,lw,lh); for(y=ly;y<ly+lh;y++) for(x=lx;x<lx+lw;x++){ memset(PUNT+y*320+x*8,lv,8); PANT[y*40+x]=la; } }
void deslz(void){ const u8*s=cs; u8*d=cd; if(encendida) MAL("descomprime con la pantalla encendida"); for(;;){ int t=*s++,l,o; if(t==127) return; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l--;d++) *d=d[-o]; } }
void ponfilas(void){ int y; for(y=0;y<15;y++) memcpy(g+32*y,cs+28*y,28); }
/* el mismo reparto que motor.s: los tres primeros fijos y los demas, por altura, en los otros cinco sprites */
static void zonas_(int a,int*z){ while(*z<nz&&zl[*z]<a){ L.l[L.n]=zl[*z]; L.h[L.n]=128; L.p[L.n++]=zv[*z]; ++*z; } }
void monta(void){ int o[40],n=0,i,j,z=0,s=3,ik=0,ha[8]={0}; L.n=0; L.m0=modo0; for(i=0;i<3&&i<vn;i++) if(vy[i]){ L.l[L.n]=0; L.h[L.n]=i; L.x[L.n]=vx[i]+64; L.y[L.n]=vy[i]; L.p[L.n]=vp[i]; L.c[L.n++]=vc[i]; }
  for(i=3;i<vn;i++){ for(j=n;j>0&&vy[i]<vy[o[j-1]];j--) o[j]=o[j-1]; o[j]=i; n++; } if(n>maxsp) maxsp=n;
  for(j=0;j<n;j++){ int l=0; i=o[j]; if(ik>=5){ if(ha[s]+2>=vy[i]){ tapados+=!boss; tapaj+=boss; continue; } l=ha[s]; } zonas_(l,&z); L.l[L.n]=l; L.h[L.n]=s; L.x[L.n]=vx[i]+64; L.y[L.n]=vy[i]; L.p[L.n]=vp[i]; L.c[L.n++]=vc[i]; ha[s]=vy[i]+21; ik++; if(++s>7) s=3; } zonas_(249,&z); if(L.n>62) MAL("sucesos %d",L.n); if(L.n>sucesos) sucesos=L.n; }
static const u8 RGB[16][3]={{0,0,0},{255,255,255},{129,51,56},{117,206,200},{142,60,151},{86,172,77},{46,44,155},{237,241,113},{142,80,41},{85,56,0},{196,108,113},{74,74,74},{123,123,123},{169,255,159},{112,109,235},{178,178,178}};
static void foto(const char*car,const char*nom){ static u8 im[200][320]; char f[300]; FILE*o; int x,y,i,m=L.m0; for(y=0;y<200;y++){ int r=y+51; m=L.m0; for(i=0;i<L.n;i++) if(L.h[i]==128&&r>=L.l[i]+2) m=L.p[i];
    for(x=0;x<320;x++){ int c=(y>>3)*40+(x>>3),b=PUNT[(y>>3)*320+(x&~7)+(y&7)]; if(m&16){ int v=b>>(6-(x&6))&3; im[y][x]=v==0?0:v==1?PANT[c]>>4:v==2?PANT[c]&15:COLO[c]&15; } else im[y][x]=b>>(7-(x&7))&1?PANT[c]>>4:PANT[c]&15; } }
  for(i=L.n-1;i>=0;i--) if(L.h[i]<8){ const u8*q=SPR+(L.p[i]-16)*64; int j,k; if((L.p[i]-16)*64>=(int)sizeof SPR) MAL("bloque %d",L.p[i]); for(j=0;j<21;j++){ unsigned v=q[3*j]<<16|q[3*j+1]<<8|q[3*j+2]; for(k=0;k<24;k++){ int c=0; if(L.c[i]&128){ int w=v>>(22-(k&~1))&3; c=w==0?-1:w==1?10:w==2?(L.c[i]&15):11; } else c=v>>(23-k)&1?L.c[i]:-1; x=L.x[i]-24+k; y=L.y[i]-50+j; if(c>=0&&x>=0&&x<320&&y>=0&&y<200) im[y][x]=c; } } }
  sprintf(f,"%s/%s.ppm",car,nom); o=fopen(f,"wb"); fprintf(o,"P6 384 256 255\n"); for(y=-28;y<228;y++) for(x=-32;x<352;x++) fwrite(RGB[x<0||y<0||x>319||y>199?0:im[y][x]],1,3,o); fclose(o); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p_x; o[n++]=p_y; o[n++]=p_face; o[n++]=p_air; o[n++]=p_prone; o[n++]=p_swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=e_x[i]; o[n++]=e_y[i]; o[n++]=e_face[i]; o[n++]=e_dir[i]; o[n++]=e_dead[i]; o[n++]=e_cd[i]; }
  for(i=0;i<4;i++){ o[n++]=a_on[i]?a_xf[i]*2+(a_d[i]>0)+a_y[i]*4096:-1; o[n++]=a_on[i+4]?a_xf[i+4]*2+(a_d[i+4]>0)+a_y[i+4]*4096:-1; o[n++]=b_on[i]?b_xf[i]*4+(b_d[i]>0)*2+b_kind[i]:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
/* el fondo tiene que ser el mismo que si se pintara entero otra vez */
static void limpio(void){ static u8 a[8192],b[1024],c[1024]; int x,y,i; if(nc) MAL("quedan casillas por cambiar"); if(boss) return; memcpy(a,PUNT,8192); memcpy(b,PANT,1024); memcpy(c,COLO,1024); for(y=0;y<GH;y++) for(x=0;x<GW;x++) if(CELL(x,y)!=' '||(y%3==0)) casilla(x,y); 
  for(y=0;y<160;y++) for(x=6;x<34;x++){ i=(y>>3)*320+x*8+(y&7); if(a[i]!=PUNT[i]||(a[i]&&(b[(y>>3)*40+x]!=PANT[(y>>3)*40+x]||c[(y>>3)*40+x]!=COLO[(y>>3)*40+x]))) MAL("fondo distinto en %d,%d nivel %d",x,y,lvl+1); } memcpy(PUNT,a,8192); memcpy(PANT,b,1024); memcpy(COLO,c,1024); }
static void mirasp(void){ int i; if(nv>40) MAL("sprites %d",nv); for(i=0;i<L.n;i++) if(L.h[i]<8&&(L.p[i]<16||L.p[i]>=16+(int)sizeof SPR/64)) MAL("bloque %d",L.p[i]); }
static void prepara(void){ if(nuevo==2){ nuevo=0; entrada(); } else if(nuevo){ nuevo=0; aviso(); } }
static void compara(int semilla,int pasos,int desde){                  /* en el MSX la victoria vuelve al menu; en el QL empieza otra: aqui tambien */
  int lvl_salto=1;
  int a[128],b[128],i,j,q=0,dura=0,visto1[21]={0},est[5]={0},hecho[4]={0},tope=0,golpes=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p_x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p_x+3>=bx0-1&&p_x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(b_on[j]&&abs((b_xf[j]>>5)-p_x)<5) k=b_kind[j]?128:4; }
    if(lvl_salto&&desde&&state==0){ lvl_salto=0; lvl=desde-1; p_x=doorx; p_y=doory; quietos(); haskey=1; cambia(doorx,doory); ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                       /* el disparo para seguir es cosa de esta version */
    ql_teclas(k); ql_paso(); tick(); if(fin){ fin=0; hecho[0]++; lvl=0; load(1); lvl_salto=1; } est[state]++; visto1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: C64 %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else { pinta(); mirasp(); } tics++; if(i%97==0&&state==0) limpio();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p_x=doorx; p_y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; cambia(doorx,doory); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; sprites %d; pasos por nivel",semilla,pasos,hecho[0],maxsp); for(i=0;i<20;i++) printf(" %d",visto1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
static void paso_(int n,int q){ while(n--){ k=q; lives=3; tick(); prepara(); if(state==0) pinta(); tics++; } }
static void fotos(const char*c){ int i,t; char s[40]; encendida=0; memcpy(PUNT,PORTP,8000); memcpy(PANT,PORTM,1000); memcpy(COLO,PORTK,1000); L.n=0; L.m0=0x18; foto(c,"00_portada"); menupic(1); enciende(); for(i=0;i<4;i++){ const char*o[]={"JUGAR","CONTROLES","COMO SE JUEGA","MUSICA: SI"}; caja(11,19+i,18,1,0,i?0:BROJ); centro(19+i,o[i],i?BLA:BROJ); } for(i=0;i<170;i++) paseo(); foto(c,"01_menu"); hoja(CON); foto(c,"02_controles"); hoja(AYU); foto(c,"03_ayuda");
  for(i=0;i<19;i++){ lvl=i; load(i==0); prepara(); encendida=1; cheat=0; lives=3; score=1700*i; coins=(7*i)%50; hud=1; for(t=0;t<46+i*7&&state==0;t++){ k=(t%40<26?16:2)|(t%17<4?64:0); tick(); if(nuevo) break; pinta(); tics++; } nuevo=0; sprintf(s,"n%02d",i+1); foto(c,s); }
  state=1; wc=0; aviso(); foto(c,"p_superado"); lvl=4; load(0); prepara(); state=2; score=12300; aviso(); foto(c,"p_fin"); lvl=19; load(0); prepara(); encendida=1; foto(c,"s0_cartel"); paso_(151,0); nuevo=0; score=31200; coins=24; hud=3; paso_(118,0); foto(c,"s1_fase"); bphase=2; bhp=5; hud=1; paso_(66,0); foto(c,"s2_fase"); bphase=3; bhp=2; bst=0; batk=1; hud=1; for(i=0;i<4;i++) b_on[i]=0; for(i=0;i<400&&bst!=3&&state==0;i++) paso_(1,p_x<14?4:0); paso_(20,0); foto(c,"s3_fase"); state=4; score=40300; aviso(); foto(c,"z_victoria"); }
/* las escenas del manual */
static void pon_(int n,int x,int y,int f){ int i; for(i=0;i<8;i++) a_on[i]=0; lives=3; lvl=n-1; state=0; load(1); nuevo=0; entrada(); p_x=x; p_y=y; p_face=f; }
static void tira_(int i,int x,int d){ a_on[i]=1; a_d[i]=d; a_xf[i]=x*4; a_y[i]=13*12+5; }
static void para_(const char*c,const char*n){ p_mx=p_my=0; fc=2; ec=9; pinta(); foto(c,n); }
static void manual_(const char*c){ int i; char s[20]; cheat=0;
  memcpy(PUNT,PORTP,8000); memcpy(PANT,PORTM,1000); memcpy(COLO,PORTK,1000); L.n=0; L.m0=0x18; foto(c,"carga"); menupic(1); enciende(); for(i=0;i<4;i++){ const char*o[]={"JUGAR","CONTROLES","COMO SE JUEGA","MUSICA: SI"}; caja(11,19+i,18,1,0,i?0:BROJ); centro(19+i,o[i],i?BLA:BROJ); } for(i=0;i<200;i++) paseo(); foto(c,"menu1");
  for(i=1;i<20;i++){ pon_(i,0,0,1); load(1); entrada(); quietos(); sprintf(s,"nivel%d",i); para_(c,s); }
  pon_(4,4,6,1); quietos(); para_(c,"escalera"); pon_(10,16,9,1); quietos(); para_(c,"cuerda"); pon_(10,5,9,-1); quietos(); para_(c,"rocas");
  pon_(1,21,13,1); e_x[nen-1]=22; quietos(); p_air=3; p_ja=3; para_(c,"salto");
  pon_(1,11,13,1); p_prone=1; e_x[nen-1]=15; e_face[nen-1]=-1; tira_(4,13*8+2,-1); quietos(); para_(c,"agacha");
  pon_(1,10,13,1); p_swing=3; e_x[nen-1]=14; e_face[nen-1]=-1; tira_(0,12*8+4,1); quietos(); para_(c,"disparo");
  for(i=1;i<4;i++){ pon_(20,6,13,1); state=0; bshow=1; entrada(); bx0=i==3?19:21; bphase=i; bhp=i==1?9:i==2?5:2; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1; quietos();
    if(i==1){ b_on[0]=1; b_kind[0]=0; b_d[0]=-1; b_xf[0]=14*32; p_air=3; } if(i==2){ b_on[0]=1; b_kind[0]=1; b_d[0]=-1; b_xf[0]=15*32; p_prone=1; bjt=4; } if(i==3){ bst=3; bt1=60; p_swing=2; tira_(0,11*8,1); } sprintf(s,"fase%d",i); para_(c,s); }
  score=40300; state=4; aviso(); foto(c,"victoria"); }
#include "guion.h"
/* La matriz del C64 no tiene diodos: con tres teclas en esquina aparece una cuarta que nadie pulsa. Se prueban todas las combinaciones de hasta cuatro teclas del juego */
static int teclado_(void){
  static const u8 T_[11][2]={{4,6},{5,1},{7,6},{1,2},{7,4},{0,2},{0,7},{1,7},{6,4},{0,1},{4,4}}; int m,i,j,q,n,f,falsas=0,mal=0,to=0; u8 v[8],w[8];
  for(m=1;m<2048;m++){ for(n=i=0;i<11;i++) n+=m>>i&1; if(n>4) continue; memset(v,0,8); for(i=0;i<11;i++) if(m>>i&1) v[T_[i][0]]|=1<<T_[i][1];
    memcpy(w,v,8); do{ f=0; for(i=0;i<8;i++) for(j=0;j<8;j++) if((w[i]&w[j])&&(w[i]|w[j])!=w[i]){ w[i]|=w[j]; f=1; } }while(f);
    for(q=0;q<8;q++) tec[q]=0; joy=0; teclas(); cambioM=0; for(q=0;q<8;q++) tec[q]=w[q]; teclas(); to++; if(!(m>>10&1)){ if(w[4]&16) falsas++; if(cambioM) mal++; } else if(m==1024&&!cambioM) mal++;
    if(!(m&8)&&!(m&64)&&!(m>>10&1)&&(k&128)) mal++; }
  printf("teclado: %d combinaciones; en %d aparece una M falsa; mal: %d\n",to,falsas,mal); return mal!=0; }
static const char*volca;
void sucesos_(void){ int i; for(i=0;i<=L.n;i++){ int f=i==L.n; suma(f?250:L.l[i]); suma(f?255:L.h[i]); if(f) break; suma(L.p[i]); if(L.h[i]<8){ suma(L.x[i]); suma(L.x[i]>>8); suma(L.y[i]); suma(L.c[i]); } } }
void apunta(u8 q){ if(volca&&q==1){ FILE*f=fopen(volca,"wb"); fwrite(PUNT,1,8000,f); fwrite(PANT,1,1000,f); fwrite(COLO,1,1000,f); fclose(f); exit(0); } if(q<10) printf("%u nivel %u: %04x %04x\n",q,lvl+1,s1,s2); }
int main(int c,char**v){
  if(!strcmp(v[1],"teclas")) return teclado_(); oye=c>4&&!strcmp(v[4],"efectos");              /* pc SEMILLA PASOS NIVEL efectos: los apunta, con su fotograma */
  if(!strcmp(v[1],"guion")){ volca=c>5?v[5]:0; guion(atoi(v[2]),atoi(v[3]),atoi(v[4])); return 0; } tablas(); if(!strcmp(v[1],"foto")){ fotos(v[2]); return 0; } if(!strcmp(v[1],"manual")){ manual_(v[2]); return 0; }
  pila=malloc(1<<20); getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[1]),atoi(v[2]),c>3?atoi(v[3]):0); printf("  tapados %d, con el jefe %d, sucesos %d\n",tapados,tapaj,sucesos); return 0; }
