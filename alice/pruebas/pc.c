/* Repite en el PC, con las reglas ya comprobadas de la version del Oric, la partida que ha apuntado el 6803 y mira que cada paso sea igual. pc NIVEL SALTA < apuntes */
#include <stdio.h>
#include <stdlib.h>
#include "datos_pc.h"
#include "juego_pc.h"
u8 PANT[8000],TEXTO[120],g[512],vn[25],vx[25],vy[25],buf[1100],ax,ay,px,pl,pt,lx,ly,lw,lh,lv,tec[8],joy,joyt,tema,baja; volatile u16 tics; const u8*cs; u8*cd; static int nson[32];
static u8 cas(void){ return ax>=28||ay>=15?B_COL1:g[ay*32+ax]; } u8 cell(void){ return CARS[cas()]; } u8 solid(void){ return DURA[cas()]&1; } u8 supp(void){ u8 r; if(DURA[cas()]&2) return 1; ay++; r=(DURA[cas()]&5)!=0; ay--; return r; }
void pontema(u8 n){} void sonido(u8 n){ nson[n]++; } void leetec(void){} void espera(u8 t){} void pieza(void){} void letra(u8 c){} void llena(void){} void vaciad(void){} void dibuja(void){}
void cambia(void){ g[ay*32+ax]=pt; }
void deslz(void){ const u8*s=cs; u8*d=cd; for(;;){ int t=*s++,l,o; if(t==127) return; if(t<127){ memcpy(d,s,t+1); d+=t+1; s+=t+1; continue; } l=t&63; if(l==63) l+=*s++; o=*s++; if(t&64) o|=*s++<<8; for(l+=2;l--;d++) *d=d[-o]; } }
static u16 az=0x1234; static u16 azar(void){ az^=az<<7; az^=az>>9; az^=az<<8; return az; }
static const u8 TAB[16]={16,16,20,20,16,20,144,16,2,2,6,6,130,4,0,128};
#define IG(q,a,b) if((int)(a)!=(int)(b)){ printf("DISTINTO paso %d nivel %d %s: PC %d, 6803 %d\n",n,lvl+1,q,(int)(a),(int)(b)); return 1; }
#define Z(d) b[(d)-0x80]
int main(int c,char**v){ int n=0,salta=atoi(v[2]),resta=0,i,dura=0,dir=0,toca=0,est[5]={0}; u8 b[208],z[20]; int gol[4]={0}; tablas(); lvl=atoi(v[1]); state=0; load(1); nuevo=0; pk=64; rs=0xAC01; fc=ec=wc=0;
  while(fread(b,1,208,stdin)==208){ n++;
    if(!toca){ toca=2; if(!dura){ u16 r=azar(); dir=TAB[r&15]; dura=2+(r>>8&15); } --dura; k=dir; if(!(azar()&3)) k|=64; }
    tick(); --toca; est[state]++; if(nuevo){ nuevo=0; toca=0; } 
#ifndef JEFE
    if(lvl==19) break;
#endif

    IG("tecla",k,Z(0x80)) IG("x",p_x,Z(0x83)) IG("y",p_y,Z(0x84)) IG("aire",p_air,Z(0x87)) IG("jl",p_jl,Z(0x88)) IG("tumbado",p_prone,Z(0x89)) IG("tira",p_swing,Z(0x8A)) IG("cara",(u8)p_face,Z(0x8C)) IG("mx",(u8)p_mx,Z(0x8D)) IG("my",(u8)p_my,Z(0x8E)) IG("nen",nen,Z(0x8F)) IG("estado",state,Z(0x90)) IG("monedas",coins,Z(0x91)) IG("llave",haskey,Z(0x92)) IG("disparo",fireq,Z(0x94)) IG("nivel",lvl,Z(0x95)) IG("vidas",(u8)lives,Z(0x96)) IG("puntos",score,Z(0x97)<<8|Z(0x98)) IG("azar",rs,Z(0x99)<<8|Z(0x9A)) IG("fc",fc,Z(0x9F)) IG("ec",ec,Z(0xA0)) IG("wc",wc,Z(0xA1))
    for(i=0;i<nen;i++){ u8*e=b+48+16*i; IG("ex",e_x[i],e[0]) IG("ey",e_y[i],e[1]) IG("ecd",e_cd[i],e[4]) IG("edead",e_dead[i],e[5]) IG("epaso",e_paso[i],e[6]) IG("eface",(u8)e_face[i],e[7]) IG("edir",(u8)e_dir[i],e[8]) IG("emx",(u8)e_mx[i],e[9]) IG("emy",(u8)e_my[i],e[10]) }
    for(i=0;i<8;i++){ u8*e=b+144+8*i; IG("aon",a_on[i],e[0]) if(a_on[i]){ IG("axf",a_xf[i],e[2]<<8|e[3]) IG("ay",a_y[i]/12,e[1]) IG("ad",(u8)a_d[i],e[4]) } }
#ifdef JEFE
    if(fread(z,1,20,stdin)!=20) break; if(boss&&state!=3){ IG("bhp",bhp,z[0]) IG("fase",bphase,z[1]) IG("bst",bst,z[2]) if(bst==1||bst==3) IG("bt1",bt1,z[3]) IG("bjt",bjt,z[4]) if(bjt) IG("bjf",bjf,z[5]) IG("batk",batk,z[8]) IG("bq",bq,z[9]) if(bq) IG("bqt",bqt,z[10]) IG("bwalk",bwalk&1,z[12]) IG("bflash",bflash,z[13]) IG("bkind",bkind,z[14]) IG("bx0",bx0,z[15]) IG("bdir",(u8)bdir,z[16]) IG("azar",rs,z[18]<<8|z[19])
      for(i=0;i<4;i++){ u8*e=b+48+16*i; IG("onda",b_on[i],e[0]) if(b_on[i]){ IG("clase",b_kind[i],e[1]) IG("onda x",(u16)b_xf[i],e[2]<<8|e[3]) IG("onda d",(u8)b_d[i],e[4]) } } gol[bphase]++; }
#endif
    if(lives<3) lives=3;
    if(salta&&!boss&&n%512==0&&state==0){ p_x=doorx; p_y=doory; haskey=1; g[doory*32+doorx]=B_PUERTAA; }
  }
  printf("nivel %s: %d pasos iguales (jugando %d, superado %d); acaba en el %d con %d puntos; el Shogun, %d %d %d por fases\n",v[1],n,est[0],est[1],lvl+1,score,gol[1],gol[2],gol[3]); return n<100; }
