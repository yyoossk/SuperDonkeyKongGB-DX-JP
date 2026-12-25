// ボタン操作だけで面の最初からゴールまでの道を探す（メモリは読むだけ。書きかえない）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <dlfcn.h>
#include <stdarg.h>
#include "libretro.h"
static uint8_t*W;static int KK;static void(*p_run)(void);static size_t(*p_ss)(void);static bool(*p_ser)(void*,size_t);static bool(*p_un)(const void*,size_t);
static uint16_t FB[160*144];static int shoot=0;static int pf=2;
static void vid(const void*d,unsigned w,unsigned h,size_t p){if(d&&shoot)for(int y=0;y<144;y++)for(int x=0;x<160;x++){if(pf==1){uint32_t c=((uint32_t*)((char*)d+p*y))[x];FB[y*160+x]=(c>>19&31)<<11|(c>>10&63)<<5|(c>>3&31);}else FB[y*160+x]=((uint16_t*)((char*)d+p*y))[x];}}
static void as(int16_t l,int16_t r){}static size_t ab(const int16_t*d,size_t f){return f;}static void ip(void){}
static int16_t is(unsigned p,unsigned d,unsigned i,unsigned id){if(id==256)return 0;switch(id){case 7:return KK&1;case 6:return !!(KK&2);case 4:return !!(KK&4);case 5:return !!(KK&8);case 8:return !!(KK&16);case 0:return !!(KK&32);case 3:return !!(KK&64);case 2:return !!(KK&128);}return 0;}
static void lgf(enum retro_log_level l,const char*f,...){if(getenv("LG")){va_list a;va_start(a,f);vfprintf(stderr,f,a);va_end(a);}}
static bool env(unsigned c,void*d){switch(c){case RETRO_ENVIRONMENT_GET_CAN_DUPE:*(bool*)d=1;return 1;case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:pf=*(int*)d;return 1;case RETRO_ENVIRONMENT_GET_VARIABLE:((struct retro_variable*)d)->value=0;return 0;case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:*(const char**)d="/tmp";return 1;case RETRO_ENVIRONMENT_GET_LOG_INTERFACE:((struct retro_log_callback*)d)->log=lgf;return 1;case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:*(bool*)d=0;return 1;}return 0;}
static void core(const char*rom){void*h=dlopen("gamb/gambatte_libretro.so",RTLD_NOW);if(!h){puts(dlerror());exit(1);}
#define S(n) dlsym(h,n)
((void(*)(retro_environment_t))S("retro_set_environment"))(env);((void(*)(retro_video_refresh_t))S("retro_set_video_refresh"))(vid);((void(*)(retro_audio_sample_t))S("retro_set_audio_sample"))(as);((void(*)(retro_audio_sample_batch_t))S("retro_set_audio_sample_batch"))(ab);((void(*)(retro_input_poll_t))S("retro_set_input_poll"))(ip);((void(*)(retro_input_state_t))S("retro_set_input_state"))(is);
((void(*)(void))S("retro_init"))();FILE*f=fopen(rom,"rb");fseek(f,0,2);long n=ftell(f);rewind(f);char*b=malloc(n);fread(b,1,n,f);fclose(f);struct retro_game_info gi={rom,b,n,0};if(!((bool(*)(const struct retro_game_info*))S("retro_load_game"))(&gi)){puts("load fail");exit(1);}
p_run=S("retro_run");p_ss=S("retro_serialize_size");p_ser=S("retro_serialize");p_un=S("retro_unserialize");W=((void*(*)(unsigned))S("retro_get_memory_data"))(RETRO_MEMORY_SYSTEM_RAM);}
static void fr(int n){while(n--)p_run();}
static void keys(int k){KK=k;}
static void ppm(const char*fn){shoot=1;p_run();shoot=0;FILE*f=fopen(fn,"wb");fprintf(f,"P6 160 144 255\n");for(int i=0;i<160*144;i++){int c=FB[i];uint8_t o[3]={(c>>11&31)*255/31,(c>>5&63)*255/63,(c&31)*255/31};if(pf==0){o[0]=(c>>10&31)*8;o[1]=(c>>5&31)*8;o[2]=(c&31)*8;}fwrite(o,1,3,f);}fclose(f);}
static void press(int k,int n,int w){keys(k);fr(n);keys(0);fr(w);}
// 電源を入れてから、指定した面に入るまで（地図での場所だけ指定。面の中では何も書きかえない）
static void enter(int l){fr(700);press(64,4,120);press(64,4,350);int w=l<10?0:l<18?1:l<26?2:3;static int bs[]={0,10,18,26};W[0x58d]=w;W[0x58a]=l-bs[w];fr(2);press(16,4,196);for(int i=0;i<40&&W[0x600]!=0x28;i++)fr(5);}
#define M(a) (W[(a)-0xc000])
#define M2(a) (M(a)|M((a)+1)<<8)
enum{KST=64,KR=1,KL=2,KU=4,KD=8,KA=16,KB=32};
typedef struct{uint8_t*st;int par;uint8_t n;uint8_t q[24];int t;float d;int vis;int x,y;int w;}Node;
#define MAXN 26000
static Node N[MAXN];static int nn;static int*hash;
#define HS (1<<20)
static uint32_t rs=1;static uint32_t rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return rs;}
static int gx,gy,minx=0;static int id0,lives0;static size_t ss;static float wy=1;
static int kx(){return M2(0xc604);}static int ky(){return (int16_t)M2(0xc607);}
static int cw;
static uint32_t key(){int x=kx()>>4,y=(ky()+64)>>4;int s=M(0xc600);int c=(s==0x28||s==0x23||s==0x25)?0:(s==0x29)?1:2;return (x*4099u+y*3u*65537u+c*7919u*13u+(M(0xc481)?1:0))+cw*999983u;}
static int look(uint32_t k,int*slot){uint32_t h=(k*2654435761u)>>12;while(hash[h]>=0){int i=hash[h];if(((uint32_t*)0==0)&&N[i].vis>=0&&(*(uint32_t*)&N[i].q[20])==k)return i;h=(h+1)&(HS-1);}*slot=h;return -1;}
static int WX[99],WY[99],wn=0,cw=0;static float WR[99];
static float dist(){if(wn){while(cw<wn-1&&hypotf(kx()-WX[cw],ky()-WY[cw])<56)cw++;return hypotf(kx()-WX[cw],ky()-WY[cw])+WR[cw];}float dx=fabsf((float)kx()-gx),dy=fabsf((float)ky()-gy);return dx+wy*dy;}
int main(int c,char**v){ // play rom boot state goalx goaly out seed maxsec wy
  core(v[1]);enter(atoi(v[3]));gx=atoi(v[4]);gy=atoi(v[5]);rs=atoi(v[7])*7919+1;int maxs=atoi(v[8]);int wait=getenv("WAIT")?atoi(getenv("WAIT")):0;if(getenv("MINX"))minx=atoi(getenv("MINX"));int nov=getenv("NOV")?atoi(getenv("NOV")):0;if(c>9)wy=atof(v[9]);
  if(getenv("SHOT"))ppm(getenv("SHOT"));hash=malloc(sizeof(int)*HS);memset(hash,255,sizeof(int)*HS);ss=p_ss();
  id0=M(0xc29a);if(getenv("WP")){FILE*f=fopen(getenv("WP"),"r");while(fscanf(f,"%d %d",&WX[wn],&WY[wn])==2)wn++;fclose(f);WR[wn-1]=0;for(int i=wn-2;i>=0;i--)WR[i]=WR[i+1]+hypotf(WX[i]-WX[i+1],WY[i]-WY[i+1]);}int dim=M2(0xc1a2);keys(0);fr(2);lives0=M(0xc66d);
  static uint8_t pre[400000];int npre=0;if(getenv("PRE")){FILE*f=fopen(getenv("PRE"),"rb");npre=fread(pre,1,400000,f);fclose(f);if(getenv("CUT"))npre-=atoi(getenv("CUT"));for(int i=0;i<npre;i++){keys(pre[i]);fr(4);dist();}lives0=M(0xc66d);}
  N[0].st=malloc(ss);p_ser(N[0].st,ss);N[0].par=-1;N[0].d=dist();N[0].w=cw;N[0].x=kx();N[0].y=ky();{uint32_t k=key();int s;look(k,&s);*(uint32_t*)&N[0].q[20]=k;hash[s]=0;}nn=1;
  time_t t0=time(0);long tf=0,it=0;int best=0,goal=-1;uint8_t gq[24];int gn=0,gp=0;int lastp=0;
  while(goal<0&&time(0)-t0<maxs){ it++;
    int p=-1;float bs=1e18;int T=(rnd()%4==0)?3:(rnd()%3==0?200:24); // 近い所・あまり試していない所を選ぶ
    for(int i=0;i<T;i++){int k=(rnd()%3==0&&nn>200)?nn-1-rnd()%200:rnd()%nn;float s=N[k].d*(1+0.0f)+N[k].vis*55.f+(rnd()%60);if(s<bs){bs=s;p=k;}}
    if(rnd()%6==0){float s=N[best].d+N[best].vis*18.f;if(s<bs)p=best;}
    if(nov&&rnd()%100<nov){static int bl[4096],bn[4096];static uint16_t bi[4096];int nb=0;memset(bn,0,sizeof bn);memset(bl,0,sizeof bl);
      for(int i=0;i<nn;i++){int b=((N[i].x>>7)&63)|(((N[i].y+128)>>6)&63)<<6;if(!bn[b])bi[nb++]=b;bn[b]++;bl[b]+=N[i].vis;}
      float bb=1e18;int sb=0;for(int i=0;i<nb;i++){int b=bi[i];float s=bl[b]+(rnd()%16);if(s<bb){bb=s;sb=b;}}
      int k=rnd()%bn[sb],bv=1<<30;for(int i=0;i<nn;i++){int b=((N[i].x>>7)&63)|(((N[i].y+128)>>6)&63)<<6;if(b==sb){int s=N[i].vis*8+rnd()%8;if(s<bv){bv=s;p=i;}}}}
    N[p].vis++;p_un(N[p].st,ss);cw=N[p].w;
    int dx=(wn?WX[cw]:gx)-N[p].x,dyy=(wn?WY[cw]:gy)-N[p].y,toward=dx>=0?KR:KL,away=dx>=0?KL:KR;int cur=p;uint8_t q[24];int n=0;int seg=2+rnd()%5;int t=N[p].t;
    for(int sgi=0;sgi<seg&&goal<0;sgi++){
      int r=rnd()%100,h=r<62?toward:r<78?away:r<88?0:(r<94?KU:KD);if(rnd()%14==0&&(h&3))h|=rnd()%2?KU:KD;
      if(wn&&rnd()%3==0){int u=dyy<0?KU:KD;h=abs(dyy)>abs(dx)?u|(rnd()%2?toward:0):toward|(rnd()%2?u:0);}int b=rnd()%10;int bt=b<3?0:b<7?KA:b<8?KB:b<9?(KA|KB):0;int tap=(rnd()%5==0);int run=(rnd()%3==0)?KB:0;int dur=1+rnd()%(rnd()%3?7:16);
      if(wait&&(int)(rnd()%100)<wait){h=bt=run=0;tap=0;dur=6+rnd()%12;}for(int i=0;i<dur;i++){int k=h|bt|run;if(tap&&(i&1))k&=~KA; if(!tap&&i==dur-1)k&=~KA; q[n++]=k;keys(k);fr(4);tf+=4;t+=4;
        int st=M(0xc600);
        if(st==0x1e&&kx()>=minx){goal=1;gp=cur;memcpy(gq,q,n);gn=n;break;}
        if(M(0xc29a)!=id0||M(0xc66d)<lives0||ky()>M2(0xc1a2)+260||kx()>12000){if(getenv("WHY")){int r=M(0xc29a)!=id0?1:M(0xc66d)<lives0?2:M2(0xc1a2)!=dim?3:4;fprintf(stderr,"why %d x%d y%d id%02x dim%d st%02x\n",r,kx(),ky(),M(0xc29a),M2(0xc1a2),st);}sgi=99;break;}
        dist();uint32_t kk=key();int slot,e=look(kk,&slot);
        if(e<0&&nn<MAXN){Node*z=&N[nn];z->st=malloc(ss);p_ser(z->st,ss);z->par=cur;z->n=n;memcpy(z->q,q,n);*(uint32_t*)&z->q[20]=kk;z->t=t;z->d=dist();z->x=kx();z->y=ky();z->vis=0;z->w=cw;hash[slot]=nn;if(z->d<N[best].d)best=nn;cur=nn;nn++;n=0;}
        else if(n>=19){sgi=99;break;}
      }}
    if(time(0)-lastp>=20){lastp=time(0);fprintf(stderr,"%s %lds 節 %d 最短 %.0f (%d,%d) %ldk画面\n",v[6],(long)(time(0)-t0),nn,N[best].d,N[best].x,N[best].y,tf/1000);}
    if(nn>=MAXN-40){fprintf(stderr,"満杯\n");break;}
  }
  if(goal<0){static uint8_t pp[400000];int L=0;static int st[26000];int sn=0;for(int i=best;i>0;i=N[i].par)st[sn++]=i;memcpy(pp,pre,npre);L=npre;while(sn--){Node*z=&N[st[sn]];memcpy(pp+L,z->q,z->n);L+=z->n;}char b[99];sprintf(b,"%s.part",v[6]);FILE*f=fopen(b,"wb");fwrite(pp,1,L,f);fclose(f);p_un(N[best].st,ss);sprintf(b,"%s.ppm",v[6]);ppm(b);}
  if(goal<0){printf("%s 届かず 残り %.0f (%d,%d) 節%d %lds\n",v[6],N[best].d,N[best].x,N[best].y,nn,(long)(time(0)-t0));return 2;}
  static uint8_t path[400000];int L=npre;memcpy(path,pre,npre);static int st[26000];int sn=0;for(int i=gp;i>0;i=N[i].par)st[sn++]=i;
  while(sn--){Node*z=&N[st[sn]];memcpy(path+L,z->q,z->n);L+=z->n;}memcpy(path+L,gq,gn);L+=gn;
  FILE*f=fopen(v[6],"wb");fwrite(path,1,L,f);fclose(f);printf("%s ゴール %d画面(%.1f秒) 探索%lds 節%d %ldk画面\n",v[6],L*4,L*4/60.,(long)(time(0)-t0),nn,tf/1000);return 0;}
