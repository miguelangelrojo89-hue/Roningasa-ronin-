/* El compresor de cpc/src/genera.py (lz), en C para el programa entero: mismo formato, reparto mas corto. lz < datos > comprimido */
#include <stdio.h>
#include <stdlib.h>
static unsigned char d[70000],o[80000]; static int co[70001],lit[70001],kl[70001],ko[70001],sig[70000],ult[65536];
int main(void){ int n=fread(d,1,65536,stdin),p,q,l,i,w=0; for(i=0;i<65536;i++) ult[i]=-1;
  for(p=0;p<n;p++){ int h; sig[p]=-1; if(p+1<n){ h=d[p]|d[p+1]<<8; sig[p]=ult[h]; ult[h]=p; } }
  for(p=n-1;p>=0;p--){ int r=lit[p+1],b=co[p+1]+(r>0&&r<127?1:2),ba=2,bl=0,bo=0,tl=0,m0=0;
    for(q=sig[p],i=0;q>=0&&i<4000;q=sig[q],i++){ int of=p-q,ex=of>255; l=2; if(l<=m0&&ex&&d[q+m0]!=d[p+m0]) continue; while(p+l<n&&l<318&&d[p+l]==d[q+l]) l++;
      if(l<=m0) continue; { int a; for(a=m0<2?2:m0+1;a<=l;a++){ int v=2+ex+(a-2>=63)+co[p+a]; if(v<b){ b=v; bl=a; bo=of; } } } m0=l; if(l>=318) break; }
    (void)ba; (void)tl; co[p]=b; kl[p]=bl; ko[p]=bo; lit[p]=bl?0:r%127+1; }
  for(p=0;p<n;){ if(!kl[p]){ q=p; while(q<n&&!kl[q]&&q-p<127) q++; o[w++]=q-p-1; while(p<q) o[w++]=d[p++]; } else { int x=kl[p]-2,ex=ko[p]>255; o[w++]=128|64*ex|(x<63?x:63); if(x>=63) o[w++]=x-63; o[w++]=ko[p]; if(ex) o[w++]=ko[p]>>8; p+=kl[p]; } }
  o[w++]=127; fwrite(o,1,w,stdout); return 0; }
