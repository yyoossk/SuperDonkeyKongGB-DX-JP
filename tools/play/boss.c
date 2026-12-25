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
int main(int c,char**v){core(v[1]);int l=atoi(v[2]);L0=l;uint32_t seed=atoi(v[4]);rs=seed*7919+1;int maxs=atoi(v[5]);int ha=strtol(v[6],0,16);enter(l);
 id0=M(0xc29a);lives0=M(0xc66d);ss=p_ss();static uint8_t*S[64];static uint8_t path[64][9000];static int L[64];for(int i=0;i<64;i++)S[i]=malloc(ss);
 p_ser(S[0],ss);int k=0,b0=H(ha);time_t t0=time(0);long tries=0;int cleared=0;
 while(time(0)-t0<maxs&&!cleared){p_un(S[k],ss);b0=H(ha);static uint8_t q[9000];int n=0;tries++;int len=60+rnd()%340;int ok=0;
  int bt=-1;for(int o=0xc0b0;o<0xc7b0;o+=0x100)if(M(o)==strtol(v[7],0,16))bt=o;
  while(n<len&&!ok){int bx=bt>0?M2(bt+5):80;int r=rnd()%100;int h=r<45?(bx>kx()?KR:KL):r<65?KR:r<85?KL:0;int kk=rnd()%2?KA:0;int d=2+rnd()%14;
   for(int i=0;i<d&&n<len;i++){int key=h|(i<d-1?kk:0);q[n++]=key;keys(key);fr(4);
    if(M(0xc66d)<lives0||M(0xc29a)!=id0&&k<3){n=len+1;break;}
    if(M(0xc29a)!=id0||M(0xc600)==0x1e){ok=2;break;}
    if(H(ha)!=b0&&(l==17||H(ha)==((b0+1)&255))){ok=1;for(int w=0;w<6;w++){q[n++]=0;keys(0);fr(4);}if(M(0xc66d)<lives0)ok=0;break;}}
   if(n>len)break;}
  if(ok&&k<62){k++;p_ser(S[k],ss);memcpy(path[k],q,n);L[k]=n;fprintf(stderr,"当たり %d (値%d) %d画面 試行%ld %lds 物体%02x id%02x st%02x\n",k,M(ha),n*4,tries,(long)(time(0)-t0),bt>0?M(bt):0,M(0xc29a),M(0xc600));if(ok==2)cleared=1;tries=0;}
  else if(tries>4000&&k>0){k--;tries=0;fprintf(stderr,"1つ戻る %d\n",k);}
 }
 FILE*f=fopen(v[3],"wb");int T=0;for(int i=1;i<=k;i++){fwrite(path[i],1,L[i],f);T+=L[i];}fclose(f);
 printf("面%d %s 当たり%d %d画面\n",l,cleared?"クリア":"未",k,T*4);p_un(S[k],ss);ppm("/tmp/boss_last.ppm");return 0;}
