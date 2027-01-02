#include "gen.h"
typedef struct { float ax,ay,az,bx,by,bz,cx,cy,cz; } Tri;
static Tri T[NT];
int main(void){
  for(int i=0;i<NT;i++){Tri*t=&T[i];t->ax=rnd()*10.0f;t->ay=rnd()*10.0f;t->az=rnd()*10.0f;
    t->bx=rnd()*2.0f-1.0f;t->by=rnd()*2.0f-1.0f;t->bz=rnd()*2.0f-1.0f;
    t->cx=rnd()*2.0f-1.0f;t->cy=rnd()*2.0f-1.0f;t->cz=rnd()*2.0f-1.0f;}
  uint64_t hits=0,sum=0;
  for(int r=0;r<NR;r++){
    float ox=rnd()*10.0f,oy=rnd()*10.0f,oz=-5.0f,dx=rnd()-0.5f,dy=rnd()-0.5f,dz=1.0f,best=1e30f;
    for(int i=0;i<NT;i++){const Tri*t=&T[i];
      float px=dy*t->cz-dz*t->cy,py=dz*t->cx-dx*t->cz,pz=dx*t->cy-dy*t->cx;
      float det=t->bx*px+t->by*py+t->bz*pz;
      if(det<1e-7f&&det>-1e-7f)continue;
      float inv=1.0f/det,sx=ox-t->ax,sy=oy-t->ay,sz=oz-t->az;
      float u=(sx*px+sy*py+sz*pz)*inv; if(u<0.0f||u>1.0f)continue;
      float qx=sy*t->bz-sz*t->by,qy=sz*t->bx-sx*t->bz,qz=sx*t->by-sy*t->bx;
      float v=(dx*qx+dy*qy+dz*qz)*inv; if(v<0.0f||u+v>1.0f)continue;
      float d=(t->cx*qx+t->cy*qy+t->cz*qz)*inv; if(d>0.0f&&d<best)best=d;}
    if(best<1e30f){hits++;sum+=(uint64_t)(best*1000.0f);}
  }
  printf("%llu %llu\n",(unsigned long long)hits,(unsigned long long)sum);
}
