/* Toca un tema (o todos los efectos, tema 0) con sid.s y saca 26 bytes por fotograma: los registros del SID y la muestra que empieza. toca TEMA FOTOGRAMAS MODELO
   Con cuatro argumentos y 'p', por la entrada llega una partida: por fotograma, cuantos efectos empiezan y cuales */
#include <stdlib.h>
#include <unistd.h>
extern unsigned char SIDR[25], sid_modelo; void __fastcall__ sid_tema(unsigned char); void __fastcall__ sid_efecto(unsigned char); void sid_init(void); void paso(void); extern unsigned char lamues;
static unsigned char b[26];
static void uno(void){ unsigned char i; paso(); for(i=0;i<25;++i) b[i]=SIDR[i]; b[25]=lamues; write(1,b,26); }
int main(int c,char**v){ unsigned n=atoi(v[2]); unsigned char k; unsigned char t=atoi(v[1]);
  sid_init(); if(c>4&&*v[4]=='p'){ static unsigned char q[17]; sid_modelo=atoi(v[3]); sid_tema(t); while(n--){ if(read(0,q,1)!=1) break; if(*q){ read(0,q+1,*q); for(k=1;k<=*q;++k) sid_efecto(q[k]); } uno(); } return 0; } if(c>4){ sid_modelo=1; sid_tema(t); while(n--) paso(); return 0; } sid_modelo=atoi(v[3]); if(t){ sid_tema(t); while(n--) uno(); } else for(k=0;k<18;++k){ sid_efecto(k); for(n=0;n<(k==14||k==15?130:75);++n) uno(); } return 0; }
