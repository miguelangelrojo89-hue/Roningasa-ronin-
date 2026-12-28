/* El juego de verdad (cc65 + motor.s) en sim65: sim DESDE HASTA PASOS | sim m NIVEL PASOS PARTE (para medir) | sim v NIVEL 0 FICHERO (la pantalla) | sim t TEMA CUADROS o sim e EFECTO CUADROS (lo que va al AY) */
#define main principal
#include "juego.c"
#undef main
#pragma static-locals(off)
#include <stdio.h>
#include <stdlib.h>
#include "guion.h"
extern u8 regs[]; void toca_ay(void);
void apunta(u8 q){ if(q<10) printf("%u nivel %u: %04x %04x\n",q,lvl+1,s1,s2); }
int main(int c,char**v){ u16 i,n; u8 j; n=c>3?atoi(v[3]):0; joyt=0; for(i=0;i<(u16)(&cuadros+1-&p_x);++i) (&p_x)[i]=0;
  if(*v[1]=='m'){ medir(atoi(v[2]),n,atoi(v[4])); return 0; }
  if(*v[1]=='t'||*v[1]=='e'){ pontema(*v[1]=='t'?atoi(v[2]):0); if(*v[1]=='e') sonido(atoi(v[2])); for(i=0;i<n;++i){ toca_ay(); if(c<5){ for(j=0;j<11;++j) printf("%u ",regs[j]); puts(""); } } return 0; }
  if(*v[1]=='v'){ FILE*f; tablas(); lvl=atoi(v[2]); load(1); nuevo=0; entrada(); f=fopen(v[4],"wb"); fwrite(PANT,1,8000,f); fwrite(TEXTO,1,120,f); fclose(f); return 0; }
  guion(atoi(v[1]),atoi(v[2]),n); return 0; }
