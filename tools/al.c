#include <stdio.h>
#include <stdlib.h>
#include <string.h>
// affine-gap alignment, band +-B ; prints us->jp map
#define N 0x4000
#define B 700
static int H[2][2*B+3],E[2*B+3]; static unsigned char tb[N+1][2*B+3];
int main(int c,char**v){unsigned char*u=malloc(N),*j=malloc(N);int b=atoi(v[3]);FILE*f=fopen(v[1],"rb");fseek(f,b*N,0);fread(u,1,N,f);f=fopen(v[2],"rb");fseek(f,b*N,0);fread(j,1,N,f);
 int O=14,X=1; const int INF=1e8; 
 static int M[N+1][1]; 
 int *P=malloc(sizeof(int)*(2*B+3)),*Q=malloc(sizeof(int)*(2*B+3)),*G=malloc(sizeof(int)*(2*B+3));
 for(int k=0;k<2*B+3;k++)P[k]=INF,G[k]=INF;
 // k=j-i+B+1
 for(int i=0;i<=N;i++){int F=INF; for(int k=0;k<2*B+3;k++)Q[k]=INF;
  for(int k=1;k<=2*B+1;k++){int y=i+k-B-1; if(y<0||y>N)continue; int t=0;
   if(i==0&&y==0){Q[k]=0;G[k]=INF;F=INF;continue;}
   int d=INF; if(i&&y) d=P[k]+(u[i-1]==j[y-1]?-2:2);
   int e=INF; if(i){int a=P[k+1]+O,bb=G[k+1]+X; if(bb<=a){e=bb;t|=4;}else e=a;}
   { int a=Q[k-1]+O,bb=F+X; if(y){ if(bb<=a){F=bb;t|=8;}else F=a;} else F=INF; }
   int h=d,s=0; if(e<h){h=e;s=1;} if(F<h){h=F;s=2;}
   G[k]=e; Q[k]=h; tb[i][k]=t|s; }
  int*T=P;P=Q;Q=T; }
 int i=N,y=N,st=0; static int map[N]; for(int a=0;a<N;a++)map[a]=-1;
 while(i||y){int k=y-i+B+1; int t=tb[i][k]; if(st==0)st=t&3; 
  if(st==0){i--;y--;map[i]=y;}
  else if(st==1){ if(!(t&4))st=0; i--; }
  else { if(!(t&8))st=0; y--; } }
 for(int a=0;a<N;a++)printf("%d\n",map[a]);
}
