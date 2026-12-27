/* El juego de verdad (cc65 + motor.s) en sim65: guion DESDE HASTA PASOS */
#define main principal
#include "../src/juego.c"
#undef main
#pragma static-locals(off)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "guion.h"
extern u8 e_li[]; u8 ultima(void); void mototab(void); u8 tema; void __fastcall__ sid_tema(u8 n){ tema=n; } void __fastcall__ sid_efecto(u8 n){ n=n; }

static const char*volca;
void sucesos_(void){ u8*q=((u8*)e_li)+ultima(); u8 i; for(i=0;i<60;++i,++q){ suma(q[0]); suma(q[128]); if(q[128]==255) break; suma(q[640]); if(q[128]<8){ suma(q[256]); suma(q[384]); suma(q[512]); suma(q[768]); } } }
void apunta(u8 q){ if(volca&&q==1){ FILE*f=fopen(volca,"wb"); fwrite(PUNT,1,8000,f); fwrite(PANT,1,1000,f); fwrite(COLO,1,1000,f); fclose(f); exit(0); } if(q<10) printf("%u nivel %u: %04x %04x\n",q,lvl+1,s1,s2); }
/* la interrupcion: D012 es aqui una casilla de memoria, asi que al salir contiene la linea en la que se la volveria a llamar. Cada sprite tiene que estar puesto antes de su linea y no tocarse hasta que acaba */
void unairq(void); void __fastcall__ ponev(u8 n);
#define R(a) (*(volatile u8*)(a))
static u8 fl[70],fr[70][8][6],fm[70]; static unsigned long rep;
static void mal(const char*q,u8 a,u8 b){ printf("MAL %s %u %u nivel %u\n",q,a,b,lvl+1); exit(1); }
static void barrido(void){ u8 n=0,i,j,h,y,b=ultima(),x; const u8*q; R(0xD012)=250; q=e_li+b; while(q[128]!=255) ++q; ponev((u8)(q-e_li)); do{ fl[n]=n?R(0xD012):0; if(n&&fl[n]<fl[n-1]) mal("orden",fl[n],fl[n-1]); unairq(); for(i=0;i<8;++i){ fr[n][i][0]=R(0xD000+2*i); fr[n][i][1]=R(0xD001+2*i); fr[n][i][2]=(R(0xD010)>>i)&1; fr[n][i][3]=R(0xC3F8+i); fr[n][i][4]=R(0xD027+i)&15; fr[n][i][5]=(R(0xD01C)>>i)&1; } fm[n]=R(0xD016); if(++n>=70) mal("no acaba",0,0); } while(R(0xD012)!=250);
  for(q=e_li+b;(h=q[128])!=255;++q){ if(h==128){ for(i=n;i&&fl[i-1]>q[0];--i); x=fm[i-1]; if(x!=q[640]) mal("modo",q[0],x); continue; } y=q[512]; if(!((R(0xD015)>>h)&1)) mal("apagado",h,y);
    for(i=0;i<n;++i){ if(fl[i]>=y+20) break; if(i+1<n&&fl[i+1]<y) continue; if(i&&fl[i]+2>y&&fl[i]<y&&memcmp(fr[i][h],fr[i-1][h],6)) mal("tarde",fl[i],y); if(fl[i]>=y&&i==0) mal("nada",0,y);
      if(fr[i][h][0]!=q[256]||fr[i][h][1]!=y||fr[i][h][2]!=q[384]||fr[i][h][3]!=q[640]||fr[i][h][4]!=(q[768]&15)||fr[i][h][5]!=q[768]>>7) mal("sprite",h,y); } ++rep; } }
/* En sim65 el haz no se mueve: aqui se estima. Unos 125 ciclos por sprite, 60 de entrada, y unos LIBRES ciclos por linea (33: con la bateria digital sonando; lo demas se lo llevan sprites y lineas malas) */
#define LIBRES 33
static u16 tarde,peor,total; static u16 porniv[21];
static void haz(void){ const u8*q=e_li+ultima(); u16 t=0,l; while(!q[0]) ++q; for(;q[128]!=255;++q){ l=(u16)q[0]*LIBRES; if(t+129<l||!t) t=l+60; t+=q[128]==128?45:125; if(q[128]==128) continue; ++total; l=(u16)q[512]*LIBRES; if(t>l){ ++tarde; ++porniv[lvl]; l=(t-l+LIBRES-1)/LIBRES; if(l>peor) peor=l; } } }
static void irqs(void){ u8 l; u16 i; tablas(); mototab(); for(l=0;l<20;++l){ lvl=l; load(1); lvl=l; nuevo=0; entrada(); if(state==3) wc=149; for(i=0;i<250;++i){ k=azar()&0xD6; lives=3; tick(); if(nuevo){ nuevo=0; state=0; bshow=1; } pinta(); barrido(); haz(); } } for(l=0;l<20;++l) if(porniv[l]) printf("nivel %u: %u tarde\n",l+1,porniv[l]); printf("haz (estimado): %u de %u sprites repartidos llegan tarde, el peor %u lineas\n",tarde,total,peor); menupic(1); for(i=0;i<260;++i){ paseo(); barrido(); } printf("interrupcion: %lu sprites en su sitio\n",rep); }
int main(int c,char**v){ mototab(); if(*v[1]=='i'){ irqs(); return 0; } if(*v[1]=='m'){ medir(atoi(v[2]),atoi(v[3]),atoi(v[4])); return 0; } volca=c>4?v[4]:0; guion(atoi(v[1]),atoi(v[2]),atoi(v[3])); return 0; }
