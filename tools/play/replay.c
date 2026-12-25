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
enum{KST=64,KR=1,KL=2,KU=4,KD=8,KA=16,KB=32};
typedef struct{uint8_t*st;int par;uint8_t n;uint8_t q[24];int t;float d;int vis;int x,y;}Node;

int main(int c,char**v){core(v[1]);int l=atoi(v[2]);int color=atoi(v[4]);enter(l);static uint8_t K[400000];FILE*f=fopen(v[3],"rb");int n=fread(K,1,400000,f);fclose(f);
 size_t ss=p_ss();uint8_t*st=malloc(ss);p_ser(st,ss);int ho=-1;for(size_t i=0;i<ss-8;i++)if(!memcmp(st+i,"hram",5)){ho=i+5+3;break;}
 int vo=-1;for(size_t i=0;i<ss-8;i++)if(!memcmp(st+i,"vram",5)){vo=i+8;break;}
 if(vo<0||ho<0){printf("vo hram %d\n",VR,ho);return 1;}
 // hram の中の位置は、カメラの値で合わせる
 int id=M(0xc29a),lives=M(0xc66d);long bad=0,chk=0,sc=0;int lost=0,tot=0,maxl=0,goal=0,died=0;int c0=M2(0xc376);char fn[99];int psx=0,psy=0;int fb=0;
 static int sgs[30000];int ns=0,cs=0;{char b[199];sprintf(b,"%s.seg",v[3]);FILE*G=fopen(b,"r");if(G){while(fscanf(G,"%d",&sgs[ns])==1)ns++;fclose(G);}}uint8_t*s9=malloc(ss);
 for(int i=0;i<n;i++){while(cs<ns&&sgs[cs]==i){p_ser(s9,ss);p_un(s9,ss);cs++;}keys(K[i]);int a=M2(0xc376);fr(4);int d=(M2(0xc376)-a)&0xffff;if(d<=8&&M(0xc29a)==id){tot+=4;int q=d<4?4-d:0;lost+=q;if(q>maxl)maxl=q;}
  if(M(0xc600)==0x1e)goal=1;if(M(0xc66d)<lives&&!died){died=1;fprintf(stderr,"DIE %d\n",i);}
  if(color&&M(0xc29a)==id&&i%2==0){p_ser(st,ss);VR=st+vo;uint8_t*hr=st+ho+0x1a8; /* FF00-から */
   int sx=0,sy=0;sx=hr[0]; sy=hr[3];uint8_t*tb=W+0x3600;int b=0;
   for(int r=1;r<15;r++)for(int q=1;q<19;q++){int k=((sy>>3)+r&31)*32+((sx>>3)+q&31);int t=VR[0x1800+k],at=VR[0x3800+k];chk++;if((at&15)!=tb[t]&&!(t==0&&at==0))b++;}
   if(b){bad+=b;sc++;if(sc==1)fb=i;if(sc<=2&&getenv("BADSHOT")){sprintf(fn,"out/bad_%02d_%ld.ppm",l,sc);ppm(fn);}}}
 }
 keys(0);sprintf(fn,"/tmp/rp_%s_%02d",v[5],l);char g[120];int e0=M(0xc600);for(int i=0;i<6;i++){sprintf(g,"%s_%d.ppm",fn,i);ppm(g);fr(i<2?90:i<4?200:300);}
 printf("%s 面%2d 操作%d画面 ゴール%d やられ%d 色ちがい%ld/%ld(%ld場面,最初%d) 処理落ち%d/%d(最大%d) 終わり st%02x id%02x 世界%d 地図%d 記録%02x%02x%02x%02x%02x%02x%02x\n",v[1],l,n*4,goal,died,bad,chk,sc,fb*4,lost,tot,maxl,e0,M(0xc29a),M(0xc58d),M(0xc58a),M(0xc582),M(0xc583),M(0xc584),M(0xc585),M(0xc586),M(0xc587),M(0xc588));return 0;}
