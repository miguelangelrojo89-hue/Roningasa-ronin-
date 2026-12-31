/* El juego del Enterprise en el PC, para probarlo. pc compara SEMILLA PASOS [NIVEL] | pc fotos PREFIJO | pc manual PREFIJO | pc menu PREFIJO | pc auto PASOS */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
typedef unsigned char uc; typedef unsigned short us;
#define MAL(...) do{ printf(__VA_ARGS__); puts(""); exit(1); }while(0)
static void ronda(void); static void cede(void);
/* ---------- la memoria: paginas 0 y 1, las variables del programa; 2 y 3, trozos de 16 K ---------- */
extern us tr0[165];
#define BASE ((unsigned long)tr0&~0xFFFFul)
static uc*seg[256], s2=0xFC, s3; 
static uc*mem(us a){ uc*s; if(a<0x8000) return (uc*)(BASE|a); s=seg[a<0xC000?s2:s3]; if(!s) MAL("trozo %02X sin memoria",a<0xC000?s2:s3); return s+(a&0x3FFF); }
#define P8(a) mem(a)
#define DIR(p) ((us)(unsigned long)(p))
#define CEDE cede()
static uc BALD[700],DIB[2600],fina[512],TSP[320]; static us NIVEL[19]; volatile uc pide,tec[10],mando,tema,baja; volatile us tics;
#include "juego_pc.h"
#include "hoja.h"
u8 px,py,rv,lt,pans,sombr,sombi,sombd,tabla; const u8 segs=0x21,segf=0x22; u16 cs,cd,cl,lis,lis0,lis1,tr0[165];
static int nson[32],maxrect,guion,vbias,vborde; static const char*pre;
static u8 dos_(u8 c){ return (c&1?0x80:0)|(c&4?0x20:0)|(c&2?8:0)|(c&8?2:0); }
void sonido(u8 n){ if(pans<3||pans>9) MAL("sonido desde el sitio %d",pans); nson[n]++; } void pontema(u8 n){ if(n>8) MAL("tema %d",n); tema=n; }
void bias(u8 v){ vbias=v; } void borde(u8 c){ vborde=c; } void pag2(u8 s){ s2=s; } void pag3(u8 s){ s3=s; }
static void ens(void){ if(s3!=segf) MAL("la pagina 3 no tiene el fondo sino %02X",s3); if(s2!=0xFC&&s2!=0xFD) MAL("pagina 2: %02X",s2); }
static void nick(void){                                                    /* la tabla que se ve: 312 lineas y todo en su sitio */
  us a=0x8000+(tabla<<4); int n=0,k,v=0; for(k=0;;k++){ u8*q=seg[0xFC+(a>>14)]+(a&0x3FFF); int h=256-q[0],m=q[1]&0x7E; n+=h; if(k>220) MAL("tabla sin fin"); if(q[1]&0x80) v++; if(m==M16||m==M4){ us d=q[4]|q[5]<<8; if(h!=1||q[2]!=11||q[3]!=53) MAL("linea rara %d",k); if(d>=0x8000||(d&0x3FFF)>16380-84) MAL("linea %d: direccion %04x",k,d); } a+=16; if(q[1]&1) break; }
  if(n!=312) MAL("la imagen tiene %d lineas",n); if(v!=1) MAL("%d avisos",v); }
static void cede(void){ if(pide){ pide=0; nick(); } else tics++; }
static void ejecuta(u8 n,u16 d){                                           /* el dibujo compilado, orden a orden, contra la hoja: debe quedar lo mismo */
  static u8*cop; u8*pan=seg[s2],*t,a=0,D,E,m,ih=0,il=0; u16 h=d,bc=0; int x,y,cor=px&1,w=HOJA[n].w,al=HOJA[n].h; if(!cop) cop=malloc(16384); memcpy(cop,pan,16384);
  for(y=0;y<al;y++) for(x=0;x<w;x++){ int c=HOJA[n].d[y*w+x],o=(d&0x3FFF)+y*84+(x+cor)/2; if(!c) continue; c=HOJA[n].c==1&&c==13?sombi:dos_(c); if((x+cor)&1) cop[o]=cop[o]&0xAA|c>>1; else cop[o]=cop[o]&0x55|c; }
  t=TSP+n*8+4*cor; { u16 p=t[0]|t[1]<<8; if(p<0x4000||p>0x7FFF) MAL("dibujo %d en %04x",n,p); t=seg[segs]+p-0x4000; }
#define V (h<0x8000||h>=0x8000+GRANDE?(printf("dibujo %d escribe en %04x\n",n,h),exit(1),pan):pan+(h&0x3FFF))
  for(;;){ switch(*t++){ case 0x23: h++; break; case 0x0E: bc=bc&0xFF00|*t++; break; case 6: bc=bc&255|*t++<<8; break; case 9: h+=bc; break; case 1: bc=t[0]|t[1]<<8; t+=2; break; case 0x11: E=*t++; D=*t++; break; case 0x16: D=*t++; break;
    case 0x73: *V=E; break; case 0x72: *V=D; break; case 0x36: *V=*t++; break; case 0x7E: a=*V; break; case 0x3E: a=*t++; break; case 0xE6: a&=*t++; break; case 0xF6: a|=*t++; break; case 0x77: *V=a; break;
    case 0x3A: a=*P8(t[0]|t[1]<<8); t+=2; break; case 0x5F: E=a; break; case 0xFD: m=*t++; if(m==0x2A){ il=*P8(t[0]|t[1]<<8); ih=sombd; t+=2; } else if(m==0xB5) a|=il; else if(m==0xB4) a|=ih; else MAL("orden FD %02x",m); break;
    case 0xC9: if(memcmp(pan,cop,16384)) MAL("el dibujo %d compilado no sale igual (punto %d)",n,cor); return; default: MAL("orden %02x en el dibujo %d",t[-1],n); } } }
void pon(u8 n){ int w,h; u16 d; u8*q; ens(); if(n>=NDIB) MAL("dibujo %d",n); w=HOJA[n].w; h=HOJA[n].h; if(px+w>168||py+h>165) MAL("dibujo %d fuera: %d,%d",n,px,py); if((HOJA[n].c==2||HOJA[n].c==3&&w==10)&&px&1) MAL("Shogun o humo en punto impar");
  d=tr0[py]+px/2; q=P8(lis); q[0]=d; q[1]=d>>8; q[2]=TSP[n*8+4*(px&1)+2]; q[3]=TSP[n*8+4*(px&1)+3]; if(q[3]!=h||q[2]<(w+(px&1)+1)/2) MAL("medidas de %d",n); lis+=4; if(lis-lis0>200) MAL("lista llena"); ejecuta(n,d); }
void borra(void){ u16 l; int y,n=0; ens(); for(l=lis0;l!=lis1;l+=4,n++){ u8*q=P8(l); int d=(q[0]|q[1]<<8)&0x3FFF; if(q[2]>12||!q[2]||!q[3]) MAL("ancho %d",q[2]); for(y=0;y<q[3];y++,d+=84) memcpy(seg[s2]+d,seg[segf]+d,q[2]); } if(n>maxrect) maxrect=n; if(n>50) MAL("demasiados"); }
void baldosa(void){ int x,y; u8*s=P8(cs); ens(); for(y=0;y<11;y++) for(x=0;x<3;x++,s++){ u8*d=P8(cd+84*y+x),m=(*s&0xAA?0:0xAA)|(*s&0x55?0:0x55); *d=*d&m|*s; } }
void copia(void){ int n=cl; if(n<16) MAL("copia corta"); ens(); memcpy(P8(cd),P8(cs),n); }
void relle(void){ if(cd<0x8000||(cd&0x3FFF)+cl>16384) MAL("relleno fuera"); memset(P8(cd),rv,cl); }
void deslz(void){ const u8*s; u8*d=P8(cd),*d0=d; int l,o; if(cs<0x8000) s=NV[cs-0x7E00].d; else s=P8(cs); for(;;){ u8 t=*s++; if(t==127) break; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l;l--,d++) *d=d[-o]; } l=d-d0; if(cd<0x8000?l!=480:(l%84||l>GRANDE)) MAL("lz %d",l); }
void letra(u8 c){ int r,i; if(c<32||c>95) MAL("letra %c",c); if((cd&0x3FFF)>16384-600) MAL("letra fuera %04x",cd); for(r=0;r<8;r++) for(i=0;i<2;i++){ u8 v=fina[(c-32)*8+r]; v=i?v&15:v>>4; P8(cd)[r*84+i]=(v|v<<4)&lt; } cd+=2; }
/* ---------- la imagen, como la saca el Nick ---------- */
static void rgb(u8 c,u8*o){ int r=(c&1)<<2|(c>>3&1)<<1|c>>6&1,g=(c>>1&1)<<2|(c>>4&1)<<1|c>>7&1,b=(c>>2&1)<<1|c>>5&1; o[0]=r*255/7; o[1]=g*255/7; o[2]=b*255/3; }
static void foto(const char*n){ FILE*f=fopen(n,"wb"); us a=0x8000+(tabla<<4); int x,k,i; u8 col[3]; if(pide) cede(); nick(); fprintf(f,"P6 672 %d 255\n",2*197);
  for(k=0;k<197;k++){ static u8 l[672*3]; u8*q=seg[0xFC+(a>>14)]+(a&0x3FFF); us d=q[4]|q[5]<<8; a+=16; for(x=0;x<336;x++){ u8 v=seg[0xFC+(d>>14)][(d&0x3FFF)+(x>>2)]; if((q[1]&0x7E)==M16){ if(x>>1&1) v<<=1; i=(v>>7)|(v>>5&1)<<2|(v>>3&1)<<1|(v>>1&1)<<3; } else { v<<=x&3; i=(v>>7)|(v>>3&1)<<1; } rgb(i<8?q[8+i]:vbias<<3|i-8,col); for(i=0;i<2;i++) memcpy(l+(x*2+i)*3,col,3); } fwrite(l,1,672*3,f); fwrite(l,1,672*3,f); } fclose(f); }
/* ---------- el del QL, en su propio hilo ---------- */
int ql_main(void); void ql_teclas(u8); void ql_lee(int*); void ql_pon(int,int,int,int,int); int ql_puerta(void);
static ucontext_t aqui,alla; static char*pila; void ql_cede(void){ swapcontext(&alla,&aqui); } static void ql_paso(void){ swapcontext(&aqui,&alla); }
static void lee(int*o){ int i,n=0; o[n++]=state; o[n++]=score; o[n++]=lives; o[n++]=coins; o[n++]=coinstot; o[n++]=haskey; o[n++]=lvl; o[n++]=rs; o[n++]=p.x; o[n++]=p.y; o[n++]=p.face; o[n++]=p.air; o[n++]=p.prone; o[n++]=p.swing; o[n++]=fireq;
  for(i=0;i<nen;i++){ o[n++]=en[i].x; o[n++]=en[i].y; o[n++]=en[i].face; o[n++]=en[i].dir; o[n++]=en[i].dead; o[n++]=en[i].cd; }
  for(i=0;i<4;i++){ o[n++]=pb[i].on?pb[i].xf*2+(pb[i].d>0)+pb[i].y*4096:-1; o[n++]=eb[i].on?eb[i].xf*2+(eb[i].d>0)+eb[i].y*4096:-1; o[n++]=bp[i].on?bp[i].xf*4+(bp[i].d>0)*2+bp[i].kind:-1; }
  if(boss){ o[n++]=bx0; o[n++]=bhp; o[n++]=bphase; o[n++]=bst; o[n++]=bjt; o[n++]=batk; o[n++]=bq; o[n++]=bflash; } o[n]=-99; }
static void limpio(void){ int b,d,i; for(b=0;b<2;b++){ usa(buf^1); borra(); lfin[buf]=lis0; } for(b=0;b<2;b++) if(memcmp(seg[0xFC+b],seg[segf],GRANDE)){ for(d=0;seg[0xFC+b][d]==seg[segf][d];d++); MAL("queda rastro en la linea %d columna %d, nivel %d",d/84,d%84,lvl+1); }
  if(!boss) for(i=0;i<165;i++) if(memcmp(seg[0xFE]+128+16*i+6,seg[0xFE]+128+16*(203+i)+6,10)) MAL("colores distintos en la linea %d",i); }
static void mirabarra(void){ int i; for(i=0;i<10;i++) if((seg[0xFC][(HU(21,10)&0x3FFF)+i*6]!=0)!=(i<bhp)) MAL("la barra del Shogun no dice %d",bhp); }
static void compara(int semilla,int pasos,int desde){                      /* aqui la victoria vuelve al menu; en el QL empieza otra: en la prueba tambien */
  int salto=1,a[128],b[128],i,j,q=0,dura=0,v1[21]={0},hecho[4]={0},tope=0; srand(semilla); lvl=0; load(1); prepara();
  for(i=0;i<pasos;i++){
    if(!dura){ int r=rand(); q=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) q|=4; if((r>>6&7)<1) q|=128; if(r>>9&1) q|=64; if((r>>10&31)==0) q|=1; dura=2+(r>>16)%24; } dura--; k=q; if((rand()&3)==0) k&=~64;
    if(boss&&state==0&&(i>>9&1)){ k=bst==3||bphase<3?(p.x<bx0?16:2)|(i%6<3?64:0):0; if(k&&(p.x+3>=bx0-1&&p.x<=bx0+4)) k=(k&64); for(j=0;j<4;j++) if(bp[j].on&&abs((bp[j].xf>>5)-p.x)<5) k=bp[j].kind?128:4; }
    if(salto&&desde&&state==0){ salto=0; lvl=desde-1; p.x=doorx; p.y=doory; quietos(); haskey=1; ql_pon(desde-1,doorx,doory,1,-1); }
    if(state==2||state==4) k&=~64;                                         /* el disparo para seguir es cosa de esta version */
    ql_teclas(k); ql_paso(); tick(); tics++; if(fin){ fin=0; hecho[0]++; lvl=0; load(1); salto=1; } v1[lvl]++; ql_lee(b); lee(a);
    for(j=0;a[j]!=-99||b[j]!=-99;j++) if(a[j]!=b[j]) MAL("DISTINTO en el paso %d, nivel %d, dato %d: %d, QL %d",i,lvl+1,j,a[j],b[j]);
    if(nuevo) prepara(); else if(state==0&&rand()%5) pinta(); if(i%97==0&&state==0) limpio(); if(boss&&state==0&&!hud&&!msg) mirabarra();
    if(++tope>900&&state==0&&!boss){ int d=doorx|doory<<8; tope=0; if(rand()%3==0){ p.x=doorx; p.y=doory; quietos(); if(ql_puerta()!=d) MAL("puerta"); if(!haskey){ haskey=1; cambia(doorx,doory); } ql_pon(-1,doorx,doory,1,-1); hecho[1]++; } }
    if(state==0&&lives<3){ lives=5; ql_pon(-1,-1,-1,-1,5); }
  }
  printf("semilla %d: %d pasos iguales; victorias %d; rectangulos %d; pasos por nivel",semilla,pasos,hecho[0],maxrect); for(i=0;i<20;i++) printf(" %d",v1[i]); printf("; sonidos"); for(i=0;i<18;i++) printf(" %d",nson[i]); puts("");
}
static void tecla(int t,int n){ while(n--){ k=t; tick(); if(nuevo) prepara(); else pinta(); } }
#define FOTO(...) do{ sprintf(s,__VA_ARGS__); foto(s); }while(0)
int main(int c,char**v){
  int i; char s[200]; for(i=0;i<6;i++) seg[(int[]){0xFC,0xFD,0xFE,0xFF,segs,segf}[i]]=calloc(1,16384);
  memcpy(BALD,BALD0,sizeof BALD0); memcpy(DIB,DIB0,sizeof DIB0); memcpy(fina,FINA0,512); memcpy(seg[0xFE],NEGRO0,sizeof NEGRO0); memcpy(seg[0xFF],SFF,sizeof SFF); memcpy(seg[0xFD]+16384-2524,SFD,sizeof SFD); for(i=0;i<19;i++) NIVEL[i]=0x7E00+i;
  if(DIR(lista)+480>0x7E00||DIR(BALD)+700>0x7E00||DIR(g)+480>0x7E00||(unsigned long)lista>>16!=BASE>>16) MAL("las variables no caben donde se finge: %p",lista);
  inicia(); if(!strcmp(v[1],"menu")){ ponmenu(1); centro(ALMENU+18,"AFILANDO LAS SHURIKEN...",BLA_); muestra(0); sprintf(s,"%s_carga.ppm",v[2]); foto(s); pag2(0xFC); } compila(); printf("dibujos compilados: %d bytes\n",(int)(op-seg[segs])); if(op-seg[segs]>16384) MAL("no caben");
  if(!strcmp(v[1],"compara")){ pila=malloc(1<<20); getcontext(&alla); alla.uc_stack.ss_sp=pila; alla.uc_stack.ss_size=1<<20; alla.uc_link=&aqui; makecontext(&alla,(void(*)(void))ql_main,0); ql_paso(); compara(atoi(v[2]),atoi(v[3]),c>4?atoi(v[4]):0); return 0; }
  if(!strcmp(v[1],"fotos")){ srand(3);
    for(i=0;i<20;i++){ lvl=i; load(1); prepara(); if(i==19){ FOTO("%s_final.ppm",v[2]); tecla(0,152); lives=9; } tecla(16,14); tecla(64,1); tecla(16,12+i); tecla(20,6); tecla(64,3); lives=9; FOTO("%s_%02d.ppm",v[2],i+1); }
    lvl=0; load(1); prepara(); p.x=27; p.y=11; quietos(); tecla(4,9); FOTO("%s_sube1.ppm",v[2]); tecla(4,8); FOTO("%s_sube2.ppm",v[2]); lvl=1; load(1); prepara(); p.x=0; p.y=8; quietos(); tecla(4,13); FOTO("%s_sube3.ppm",v[2]);
    lvl=2; load(1); prepara(); tecla(16,20); haskey=1; cambia(doorx,doory); cambia(doorx-1,doory); hud|=1; msg=1; tecla(0,3); FOTO("%s_abierta.ppm",v[2]); lvl=19; load(1); prepara(); tecla(0,152); lives=9;
    bphase=2; bhp=5; bflash=30; pinta(); bflash=0; tecla(0,60); lives=9; FOTO("%s_f2.ppm",v[2]); bphase=3; bhp=1; bflash=30; pinta(); bflash=0; bst=3; bt1=70; tecla(0,20); FOTO("%s_f3.ppm",v[2]);
    bflash=0; bossDamage(); prepara(); FOTO("%s_victoria.ppm",v[2]); lvl=3; load(1); prepara(); tecla(16,9); state=1; score=4500; nuevo=1; prepara(); FOTO("%s_superado.ppm",v[2]); state=2; nuevo=1; prepara(); FOTO("%s_derrota.ppm",v[2]); }
#ifdef AUTO
  if(!strcmp(v[1],"auto")){ i=atoi(v[2]); empieza(); while(i--) if(vuelta()) empieza(); printf("bien\n"); }
#endif
  if(!strcmp(v[1],"traza")){ int n=atoi(v[2]),q; unsigned z=n*7919+1; lvl=n; load(1); nuevo=0;   /* teclas al azar y, tras cada paso, como queda todo: para rutinas.py r */
    for(i=0;i<atoi(v[3]);i++){ if(!(i%6)){ z=z*1103515245u+12345u; q=(z>>16)&15; k=(q&1?16:q&2?2:0)|((q&12)==4?4:(q&12)==8?128:0)|((z>>21)&1?64:0); } if(!(i&255)){ haskey=1; lives=5; } pk=(i&7)?pk:0; q=k; tick(); nuevo=0; printf("%02x%02x%02x%02x%02x%02x%02x%02x\n",q,(uc)p.x,(uc)p.y,(uc)en[0].x+(uc)en[1].x*16&255,score&255,(rs>>8^rs)&255,(uc)(lvl+state*32),(uc)(lives+bhp*8+bx0)); } return 0; }
  if(!strcmp(v[1],"manual")){                                              /* fotos para enterprise/manual */
#define YA(...) do{ quietos(); fc=2; ec=9; pinta(); pinta(); FOTO(__VA_ARGS__); }while(0)
#define PON(n,a,b,f) do{ lvl=n-1; load(1); prepara(); p.x=a; p.y=b; p.face=f; }while(0)
    for(i=1;i<20;i++){ lvl=i-1; load(1); prepara(); YA("%s_nivel%d.ppm",v[2],i); }
    PON(4,4,6,1); YA("%s_escalera.ppm",v[2]); PON(10,16,9,1); YA("%s_cuerda.ppm",v[2]);
    PON(1,21,13,1); en[nen-1].x=22; p.air=3; quietos(); p.ja=3; fc=2; ec=9; pinta(); p.ja=3; pinta(); FOTO("%s_salto.ppm",v[2]);
    PON(1,11,13,1); p.prone=1; en[nen-1].x=15; en[nen-1].face=-1; eb[0].on=1; eb[0].d=-1; eb[0].xf=(13*8+2)*4; eb[0].y=13*12+5; YA("%s_agacha.ppm",v[2]);
    PON(1,10,13,1); p.swing=3; en[nen-1].x=14; en[nen-1].face=-1; pb[0].on=1; pb[0].d=1; pb[0].xf=(12*8+4)*4; pb[0].y=13*12+5; YA("%s_disparo.ppm",v[2]); PON(10,5,9,-1); YA("%s_rocas.ppm",v[2]);
    PON(3,doorx-2,doory,1); haskey=1; cambia(doorx,doory); cambia(doorx-1,doory); YA("%s_abierta.ppm",v[2]);
    for(i=1;i<4;i++){ lvl=19; load(1); prepara(); tecla(0,152); for(int b=2;b<=i;b++){ bphase=b; bhp=b==2?5:2; bflash=30; pinta(); bflash=0; tecla(0,60); } vacia(); state=0; bphase=i; p.x=6; p.y=13; p.face=1; p.air=p.prone=0; bx0=i==3?19:21; bjt=0; bhp=i==1?9:i==2?5:2; lives=3; score=i==1?32900:i==2?34100:35000; coins=24; hud=3; msg=1;
      if(i==1){ bp[0].on=1; bp[0].kind=0; bp[0].d=-1; bp[0].xf=14*8*4; } if(i==2){ bjt=4; bp[0].on=1; bp[0].kind=1; bp[0].d=-1; bp[0].xf=13*8*4; } if(i==3){ bst=3; bt1=50; btx=20; p.x=11; } YA("%s_fase%d.ppm",v[2],i); }
    bhp=1; bossDamage(); prepara(); FOTO("%s_victoria.ppm",v[2]); }
  if(!strcmp(v[1],"menu")){ guion=1; pre=v[2]; menu(); printf("sale del menu; musica %d, tema %d\n",musica,tema); }
  return 0;
}
static void ronda(void){                                                   /* recorrido del menu: F fuego, A abajo, numeros foto */
  static const char G[]="..1.AF.2.F.AAF.3.F.AAAF.4.F.AAF..."; static int f; char s[200]; memset((void*)tec,0,10); if(f%6==0){ char c=G[f/6]; if(!c) MAL("menu sin salida"); if(c>='0'&&c<='9') FOTO("%s_menu%c.ppm",pre,c); } else if(f%6<4){ char c=G[f/6]; tec[8]=c=='F'?64:0; tec[1]=c=='A'?64:0; } f++; }
