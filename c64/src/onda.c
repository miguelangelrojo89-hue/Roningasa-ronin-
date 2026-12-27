/* Sintetizador para oir en el PC lo que manda sid.s: tres osciladores con sus ondas, envolventes, anillo, sincronia, filtro y las muestras por el volumen.
   Es una aproximacion del chip (el 6581, con su filtro mas sordo). onda MODELO MUESTRAS < registros > wav */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CLK 985248.0
#define PASO 8                                   /* ciclos por muestra interna */
static const double AT[16]={.002,.008,.016,.024,.038,.056,.068,.08,.1,.25,.5,.8,1,3,5,8};
static unsigned char mu[3][8192];
int main(int c,char**v){
  int mod=atoi(v[1]),j,k,n=0,cap=0,act=-1,i; FILE*f=fopen(v[2],"rb"); unsigned char r[26]; unsigned fa[3]={0},lf[3]={0x7ffff8,0x7ffff8,0x7ffff8}; double en[3]={0},lo=0,ba=0,y1=0,ac=0,dc=0,mp=0; int fas[3]={0},ga[3]={0}; short*o=0; double t=0,tw=CLK/44100;
  fread(mu,1,sizeof mu,f);
  while(fread(r,1,26,stdin)==26){
    double fc,q,w; int fr=r[22]; for(k=0;k<3;k++) if(r[25]&(16<<k)) ga[k]=0; r[25]&=15; if(r[25]){ act=r[25]-1; mp=0; }
    if(mod){ static const double xs[]={0,40,64,84,104,126,150,176,208,255},ys[]={200,230,300,480,900,1800,3600,6200,9500,14000}; for(k=0;k<8&&fr>xs[k+1];k++); fc=ys[k]*pow(ys[k+1]/ys[k],(fr-xs[k])/(xs[k+1]-xs[k])); } else fc=30+fr*47.;
    q=1./(.7+(r[23]>>4)/(mod?9.:7.)); w=2*sin(M_PI*fc*PASO/CLK/1.); 
    for(j=0;j<(int)(CLK/50/PASO);j++){
      double s=0,sf=0,vol; unsigned ant[3]; int sube[3]; double x;
      for(k=0;k<3;k++){ unsigned fq=r[7*k]|r[7*k+1]<<8; ant[k]=fa[k]; fa[k]=(fa[k]+fq*PASO)&0xFFFFFF; sube[k]=!(ant[k]&0x800000)&&(fa[k]&0x800000);
        if(((ant[k]>>19)&1)==0&&((fa[k]>>19)&1)) lf[k]=((lf[k]<<1)|(((lf[k]>>22)^(lf[k]>>17))&1))&0x7FFFFF; }
      for(k=0;k<3;k++) if((r[7*k+4]&2)&&sube[(k+2)%3]) fa[k]=0;
      for(k=0;k<3;k++){ unsigned char ct=r[7*k+4]; int g=ct&1,ww=4095,al=0; double su=(r[7*k+6]>>4)/15.,ta; unsigned p=fa[k]>>12; int pw=(r[7*k+2]|r[7*k+3]<<8)&4095;
        if(g&&!ga[k]) fas[k]=0; if(!g&&ga[k]) fas[k]=2; ga[k]=g;
        if(fas[k]==0){ en[k]+=PASO/CLK/AT[r[7*k+5]>>4]; if(en[k]>=1){ en[k]=1; fas[k]=1; } }
        else { ta=AT[(fas[k]==1?r[7*k+5]:r[7*k+6])&15]*3; ta=PASO/CLK/ta*(en[k]>.365?1:en[k]>.21?.5:en[k]>.1?.25:en[k]>.055?.125:en[k]>.023?.0625:.0333)*3/1.; if(fas[k]==2||en[k]>su){ en[k]-=ta; if(en[k]<0) en[k]=0; if(fas[k]==1&&en[k]<su) en[k]=su; } }
        if(ct&16){ unsigned a=fa[k]; if(ct&4) a^=fa[(k+2)%3]&0x800000; ww&=((a&0x800000?~a:a)>>11)&4095; al=1; } if(ct&32){ ww&=p; al=1; } if(ct&64){ ww&=(int)p>=pw?4095:0; al=1; }
        if(ct&128){ unsigned l=lf[k]; ww&=((l>>22&1)<<11)|((l>>20&1)<<10)|((l>>16&1)<<9)|((l>>13&1)<<8)|((l>>11&1)<<7)|((l>>7&1)<<6)|((l>>4&1)<<5)|((l>>2&1)<<4); al=1; }
        if(!al) ww=2048; x=(ww-(mod?900:2048))/2048.*en[k]; if(r[23]>>k&1) sf+=x; else if(!(k==2&&(r[24]&128))) s+=x; }
      { double h=sf-lo-q*ba; ba+=w*h; lo+=w*ba; if(ba>4) ba=4; if(ba<-4) ba=-4; if(r[24]&16) s+=lo; if(r[24]&32) s+=ba; if(r[24]&64) s+=h; }
      vol=r[24]&15; if(act>=0){ vol=mu[act][(int)mp]; mp+=PASO/246.; if(mp>=8191) act=-1; }
      x=(s+(mod?.9:.05))*vol/15.; y1+=(x-y1)*.5; ac+=y1; i=1; t+=PASO; n++; 
      if(t>=tw){ static double cu=0; static int nc=0; double y=ac/n; t-=tw; ac=0; n=0; dc+=(y-dc)*.002; y=(y-dc)*9500; if(y>32000) y=32000; if(y<-32000) y=-32000; if(cap%65536==0) o=realloc(o,2*(cap+65536)); o[cap++]=y; (void)cu; (void)nc; }
    }
  }
  { unsigned h[11]={0x46464952,36+cap*2,0x45564157,0x20746d66,16,0x00010001,44100,88200,0x00100002,0x61746164,cap*2}; fwrite(h,4,11,stdout); fwrite(o,2,cap,stdout); } return 0; }
