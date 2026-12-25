// ボタン操作だけで面の最初からゴールまでの道を探す（メモリは読むだけ。書きかえない）
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <dlfcn.h>
#include <stdarg.h>
#include "libretro.h"
static uint8_t*W,*VR;static int KK;static void(*p_run)(void);static size_t(*p_ss)(void);static bool(*p_ser)(void*,size_t);static bool(*p_un)(const void*,size_t);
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
p_run=S("retro_run");p_ss=S("retro_serialize_size");p_ser=S("retro_serialize");p_un=S("retro_unserialize");W=((void*(*)(unsigned))S("retro_get_memory_data"))(RETRO_MEMORY_SYSTEM_RAM);VR=((void*(*)(unsigned))S("retro_get_memory_data"))(RETRO_MEMORY_VIDEO_RAM);}
static void fr(int n){while(n--)p_run();}
static void keys(int k){KK=k;}
static void ppm(const char*fn){shoot=1;p_run();shoot=0;FILE*f=fopen(fn,"wb");fprintf(f,"P6 160 144 255\n");for(int i=0;i<160*144;i++){int c=FB[i];uint8_t o[3]={(c>>11&31)*255/31,(c>>5&63)*255/63,(c&31)*255/31};if(pf==0){o[0]=(c>>10&31)*8;o[1]=(c>>5&31)*8;o[2]=(c&31)*8;}fwrite(o,1,3,f);}fclose(f);}
static void press(int k,int n,int w){keys(k);fr(n);keys(0);fr(w);}
// 電源を入れてから、指定した面に入るまで（地図での場所だけ指定。面の中では何も書きかえない）
static void enter(int l){fr(700);press(64,4,120);press(64,4,350);int w=l<10?0:l<18?1:l<26?2:3;static int bs[]={0,10,18,26};W[0x58d]=w;W[0x58a]=l-bs[w];fr(2);press(16,4,196);for(int i=0;i<40&&W[0x600]!=0x28;i++)fr(5);}
#define M(a) (W[(a)-0xc000])
#define M2(a) (M(a)|M((a)+1)<<8)
static uint32_t rs=1;static uint32_t rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return rs;}
static int kx(){return M2(0xc604);}static int ky(){return M2(0xc607);}
enum{KST=64,KR=1,KL=2,KU=4,KD=8,KA=16,KB=32};
typedef struct{uint8_t*st;int par;uint8_t n;uint8_t q[24];int t;float d;int vis;int x,y;}Node;


int main(int c,char**v){core(v[1]);int l=atoi(v[2]);enter(l);static uint8_t K[400000];FILE*f=fopen(v[3],"rb");int n=fread(K,1,400000,f);fclose(f);
 rs=atoi(v[4])*7919+l*31+1;int maxs=atoi(v[5]);int id=M(0xc29a);size_t ss=p_ss();enum{S=48};uint8_t*st[S];int at[S];int k=0,step=n/S+1;
 for(int i=0;i<n;i++){if(i%step==0&&k<S){st[k]=malloc(ss);p_ser(st[k],ss);at[k++]=i;}keys(K[i]);fr(4);if(M(0xc29a)==0&&id)break;}
 time_t t0=time(0);long runs=0,deaths=0,falls=0;int rep=0;static uint8_t q[4000];
 while(time(0)-t0<maxs&&rep<12){int p=rnd()%k;p_un(st[p],ss);runs++;int m=0;int lx=-1,ly=-1,ls=-1,still=0;int L0=M(0xc66d);int stop=0;int hp=0,hx=0,hy=0,mxd=0,pst=0;
  while(m<1100&&!stop){int r=rnd()%10;int kk=r<5?KR:r<7?KL:r<8?KU:r<9?KD:0;if(rnd()%4==0)kk|=KU;if(rnd()%2)kk|=KB;int jj=rnd()%2?KA:0;int sel=rnd()%25==0?32:0;int d=1+rnd()%14;
   for(int i=0;i<d&&m<1100;i++){int key=kk|(i<d-1?jj:0)|(i==0?sel:0);q[m++]=key;int a=M2(0xc376);keys(key);fr(4);
    int x=kx(),y=ky(),s=M(0xc600);
    if(s!=pst&&s==0x1c||s!=pst&&s==0x25&&pst!=0x1c){hp=M(0xc65d);hx=x;hy=y;}else if(s!=0x1c&&s!=0x25)hp=0;pst=s;
    if(M(0xc66d)<L0){deaths++;if(hp){falls++;if(falls<3)printf("LOST l%d hit x%d y%d safe x%d y%d start%d\n",l,hx,hy,M2(0xc61f),M2(0xc621),at[p]*4);}}if(M(0xc29a)==0||M(0xc29a)==0x0e||M(0xc66d)<L0||s==0x1e){stop=1;break;}
    if(x==lx&&y==ly&&s==ls)still++;else still=0;lx=x;ly=y;ls=s;
    if(still>300){rep++;printf("FREEZE l%d id%02x st%02x x%d y%d c376+%d start%d run%ld obj",l,M(0xc29a),s,x,y,(M2(0xc376)-a)&0xffff,at[p]*4,runs);for(int o=0xc0b0;o<0xc7b0;o+=0x100)printf(" %02x",M(o));printf("\n");fflush(stdout);
      char b[99];sprintf(b,"fz/%02d_%d.ppm",l,rep);ppm(b);sprintf(b,"fz/%02d_%d.key",l,rep);FILE*g=fopen(b,"wb");fwrite(K,1,at[p],g);fwrite(q,1,m,g);fclose(g);stop=1;break;}
    if(x>9000||(y>4000&&y<65000)){rep++;printf("FAR l%d st%02x x%d y%d start%d\n",l,s,x,y,at[p]*4);stop=1;break;}}}
 }
 printf("done l%d runs%ld deaths%ld lostwithpartner%ld\n",l,runs,deaths,falls);return 0;}
