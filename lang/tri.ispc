export void trace(uniform float T[9][1024], uniform float ox, uniform float oy, uniform float oz,
                  uniform float dx, uniform float dy, uniform float dz, uniform float &out) {
  float best = 1e30;
  foreach (i = 0 ... 1024) {
    float cx=T[6][i], cy=T[7][i], cz=T[8][i], bx=T[3][i], by=T[4][i], bz=T[5][i];
    float px=dy*cz-dz*cy, py=dz*cx-dx*cz, pz=dx*cy-dy*cx;
    float det=bx*px+by*py+bz*pz;
    float inv=1.0/det, sx=ox-T[0][i], sy=oy-T[1][i], sz=oz-T[2][i];
    float u=(sx*px+sy*py+sz*pz)*inv;
    float qx=sy*bz-sz*by, qy=sz*bx-sx*bz, qz=sx*by-sy*bx;
    float v=(dx*qx+dy*qy+dz*qz)*inv;
    float d=(cx*qx+cy*qy+cz*qz)*inv;
    bool ok = !(det<1e-7 && det>-1e-7) && !(u<0.0 || u>1.0) && !(v<0.0 || u+v>1.0) && d>0.0;
    best = min(best, ok ? d : 1e30);
  }
  out = reduce_min(best);
}
