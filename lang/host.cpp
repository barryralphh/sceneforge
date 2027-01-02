#include "gen.h"
#include <immintrin.h>
alignas(32) static float T[9][NT];
#ifdef ISPC
#include "tri_ispc.h"
#endif
int main(){
  for(int i=0;i<NT;i++){for(int k=0;k<3;k++)T[k][i]=rnd()*10.0f;for(int k=3;k<9;k++)T[k][i]=rnd()*2.0f-1.0f;}
  uint64_t hits=0,sum=0;
  for(int r=0;r<NR;r++){
    float ox=rnd()*10.0f,oy=rnd()*10.0f,oz=-5.0f,dx=rnd()-0.5f,dy=rnd()-0.5f,dz=1.0f,best=1e30f;
#ifdef ISPC
    ispc::trace(T,ox,oy,oz,dx,dy,dz,best);
#else
    typedef __m256 V;
    auto s=[](float x){return _mm256_set1_ps(x);};
    V Ox=s(ox),Oy=s(oy),Oz=s(oz),Dx=s(dx),Dy=s(dy),Dz=s(dz),B=s(1e30f),Z=s(0),O=s(1),E=s(1e-7f),NE=s(-1e-7f);
    for(int i=0;i<NT;i+=8){
      V L[9];for(int k=0;k<9;k++)L[k]=_mm256_load_ps(&T[k][i]);
      V px=Dy*L[8]-Dz*L[7],py=Dz*L[6]-Dx*L[8],pz=Dx*L[7]-Dy*L[6];
      V det=L[3]*px+L[4]*py+L[5]*pz,inv=O/det,sx=Ox-L[0],sy=Oy-L[1],sz=Oz-L[2];
      V u=(sx*px+sy*py+sz*pz)*inv;
      V qx=sy*L[5]-sz*L[4],qy=sz*L[3]-sx*L[5],qz=sx*L[4]-sy*L[3];
      V v=(Dx*qx+Dy*qy+Dz*qz)*inv,d=(L[6]*qx+L[7]*qy+L[8]*qz)*inv;
      V bad=_mm256_and_ps(_mm256_cmp_ps(det,E,_CMP_LT_OQ),_mm256_cmp_ps(det,NE,_CMP_GT_OQ));
      bad=_mm256_or_ps(bad,_mm256_cmp_ps(u,Z,_CMP_LT_OQ));bad=_mm256_or_ps(bad,_mm256_cmp_ps(u,O,_CMP_GT_OQ));
      bad=_mm256_or_ps(bad,_mm256_cmp_ps(v,Z,_CMP_LT_OQ));bad=_mm256_or_ps(bad,_mm256_cmp_ps(u+v,O,_CMP_GT_OQ));
      V ok=_mm256_andnot_ps(bad,_mm256_cmp_ps(d,Z,_CMP_GT_OQ));
      B=_mm256_min_ps(B,_mm256_blendv_ps(s(1e30f),d,ok));
    }
    alignas(32) float out[8];_mm256_store_ps(out,B);for(int k=0;k<8;k++)if(out[k]<best)best=out[k];
#endif
    if(best<1e30f){hits++;sum+=(uint64_t)(best*1000.0f);}
  }
  printf("%llu %llu\n",(unsigned long long)hits,(unsigned long long)sum);
}
