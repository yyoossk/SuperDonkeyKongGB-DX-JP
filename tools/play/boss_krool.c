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
typedef struct{uint8_t*st;int par;uint8_t n;uint8_t q[24];int t;float d;int vis;int x,y;}Node;
#define MAXN 26000
static Node N[MAXN];static int nn;static int*hash;
#define HS (1<<20)
static uint32_t rs=1;static uint32_t rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return rs;}
static int gx,gy;static int id0,lives0;static size_t ss;static float wy=1;
static int kx(){return M2(0xc604);}static int ky(){return (int16_t)M2(0xc607);}
static uint32_t key(){int x=kx()>>4,y=(ky()+64)>>4;int s=M(0xc600);int c=(s==0x28||s==0x23||s==0x25)?0:(s==0x29)?1:2;return (x*4099u+y*3u*65537u+c*7919u*13u+(M(0xc481)?1:0));}
static int look(uint32_t k,int*slot){uint32_t h=(k*2654435761u)>>12;while(hash[h]>=0){int i=hash[h];if(((uint32_t*)0==0)&&N[i].vis>=0&&(*(uint32_t*)&N[i].q[20])==k)return i;h=(h+1)&(HS-1);}*slot=h;return -1;}
static float dist(){float dx=fabsf((float)kx()-gx),dy=fabsf((float)ky()-gy);return dx+wy*dy;}

static int L0;static int H(int ha){if(L0==17)return (M(0xc2b5)*31+M(0xc2b8)*7+M(0xc2b0)*5+M(0xc0b0))&0xffff;return M(ha);}
static int snap(int*st,int*x){int n=0;for(int o=0xc0b0;o<0xc7b0;o+=0x100)if(M(o))n++;return n;}

typedef struct{uint8_t*st;int par,n,h,t;uint8_t q[90];}Q;static Q P[9000];
int main(int c,char**v){core(v[1]);int l=atoi(v[2]);L0=l;rs=atoi(v[4])*7919+1;int maxs=atoi(v[5]);int ha=strtol(v[6],0,16),ty=strtol(v[7],0,16);enter(l);id0=M(0xc29a);lives0=M(0xc66d);ss=p_ss();
 int np=1,lv=0,ls=0;P[0].st=malloc(ss);p_ser(P[0].st,ss);P[0].par=-1;time_t t0=time(0);int end=-1;
 while(time(0)-t0<maxs&&end<0&&np<8990){int cnt=np-ls;int p=rnd()%2?np-1-rnd()%(cnt<30?cnt:30):ls+rnd()%cnt;if(lv&&rnd()%40==0)p=rnd()%np;
  p_un(P[p].st,ss);int b0=H(ha);uint8_t q[90];int n=0,len=12+rnd()%50,bad=0,hit=0;int bt=-1;for(int o=0xc0b0;o<0xc7b0;o+=0x100)if(M(o)==ty)bt=o;
  while(n<len&&!bad&&!hit){int bx=bt>0?M2(bt+5):80;int r=rnd()%100;int h=r<40?(bx>kx()?KR:KL):r<60?(bx>kx()?KL:KR):r<70?KR:r<80?KL:0;int kk=rnd()%5<2?KA:0;int d=2+rnd()%12;
   for(int i=0;i<d&&n<len;i++){int k=h|(i<d-1?kk:0);q[n++]=k;keys(k);fr(4);if(M(0xc66d)<lives0||M(0xc600)==0x25){bad=1;break;}if(M(0xc29a)!=id0){hit=2;break;}if(H(ha)==((b0+1)&255)){hit=1;break;}}}
  if(bad)continue;if(hit==2&&P[p].h<4)continue;
  Q*z=&P[np];z->st=malloc(ss);p_ser(z->st,ss);z->par=p;z->n=n;z->h=P[p].h+(hit?1:0);z->t=P[p].t+n*4;memcpy(z->q,q,n);np++;
  if(z->h>lv){lv=z->h;ls=np-1;fprintf(stderr,"当たり%d %d画面 %lds 節%d\n",lv,z->t,(long)(time(0)-t0),np);}
  if(hit==2)end=np-1;}
 static uint8_t o[90000];int L=0;static int st[9000];int sn=0;int e=end<0?np-1:end;for(int i=e;i>0;i=P[i].par)st[sn++]=i;while(sn--){memcpy(o+L,P[st[sn]].q,P[st[sn]].n);L+=P[st[sn]].n;}
 FILE*f=fopen(v[3],"wb");fwrite(o,1,L,f);fclose(f);printf("面%d %s 当たり%d %d画面\n",l,end<0?"未":"クリア",lv,L*4);return 0;}
