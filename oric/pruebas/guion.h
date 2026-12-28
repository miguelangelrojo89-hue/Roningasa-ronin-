/* La misma partida en el PC y en el 6502: por cada nivel, unos pasos con teclas al azar y sumas de comprobacion de estado y pantalla */
static u16 az=0x1234; static u16 azar(void){ az^=az<<7; az^=az>>9; az^=az<<8; return az; }
static u16 s1,s2; static void suma(u8 v){ s1+=v; s1=(s1<<1)|(s1>>15); s2^=s1; s2+=v; }
static void sumas(const u8*p,u16 n,u8 mas){ while(n--) suma(*p++&mas); }
static void estado(void){ u8 i; suma(state); suma(score); suma(score>>8); suma(lives); suma(coins); suma(haskey); suma(lvl); suma(rs); suma(rs>>8); suma(p_x); suma(p_y); suma(p_face); suma(p_air); suma(p_prone); suma(fireq);
  for(i=0;i<nen;++i){ suma(e_x[i]); suma(e_y[i]); suma(e_face[i]); suma(e_dead[i]); suma(e_cd[i]); } for(i=0;i<8;++i) if(a_on[i]){ suma(a_xf[i]); suma(a_xf[i]>>8); suma(a_y[i]); } for(i=0;i<4;++i) if(b_on[i]){ suma(b_xf[i]); suma(b_xf[i]>>8); } if(boss){ suma(bx0); suma(bhp); suma(bphase); suma(bst); suma(bjt); } }
/* medir: solo el juego, sin sumas; parte: 1 las reglas, 2 el dibujo, 3 todo */
static void medir(u8 l,u16 n,u8 parte){ u16 i; u8 dura=0; tablas(); lvl=l; load(1); nuevo=0; entrada(); if(state==3) wc=149;
  for(i=0;i<n;++i){ if(!dura){ u16 r=azar(); k=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) k|=4; if((r>>6&7)<1) k|=128; if(r>>9&1) k|=64; dura=2+(r>>12); } --dura; lives=3; if(parte&1) tick(); if(nuevo){ nuevo=0; state=0; bshow=1; } if(parte&2) pinta();  } }
void apunta(u8 que);
static void pantalla_(void){ sumas(PANT,8000,255); sumas(TEXTO,119,255); }
static void guion(u8 desde,u8 hasta,u16 pasos){ u16 i; u8 l,dura; tablas(); for(i=0;i<8000;++i) PANT[i]=0; for(i=0;i<120;++i) TEXTO[i]=0;
  for(l=desde;l<hasta;++l){ lvl=l; load(1); lvl=l; nuevo=0; entrada(); pantalla_(); apunta(1); if(state==3) wc=149; dura=0;
    for(i=0;i<pasos;++i){ if(!dura){ u16 r=azar(); k=(r&7)<4?16:(r&7)<6?2:0; if((r>>3&7)<3) k|=4; if((r>>6&7)<1) k|=128; if(r>>9&1) k|=64; dura=2+(r>>12); } --dura; if((azar()&3)==0) k&=~64; if(lives<3) lives=3;
      apunta(10); tick(); estado(); if(nuevo==2){ nuevo=0; if(boss&&bshow){ quitacartel(); marcador(); mensaje(); } else entrada(); } else if(nuevo){ nuevo=0; aviso(); break; } else { apunta(11); pinta(); apunta(12); } if((i&31)==31){ pantalla_(); apunta(2); } }
    pantalla_(); apunta(3); } 
  menupic(); pantalla_(); for(i=0;i<300;++i){ paseo(); } hoja(CON); pantalla_(); state=4; aviso(); pantalla_(); apunta(4); }
