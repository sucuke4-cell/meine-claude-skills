/* SPDX-License-Identifier: GPL-3.0-or-later */
#include <math.h>
#include <stdint.h>
/* per-texel projection of the three pictures. at: x y z | wF wB wS | fill b g r */
static inline void bil(const uint8_t*I,int w,int h,float x,float y,float*o){ if(x<0)x=0; if(y<0)y=0; if(x>w-1.001f)x=w-1.001f; if(y>h-1.001f)y=h-1.001f; int i=(int)x,j=(int)y; float a=x-i,b=y-j; const uint8_t*p=I+3*(j*w+i),*q=p+3*w; for(int c=0;c<3;c++) o[c]=(p[c]*(1-a)+p[c+3]*a)*(1-b)+(q[c]*(1-a)+q[c+3]*a)*b; }
void bake(int n,const int*F,const float*uv,const float*at,const uint8_t*fi,const uint8_t*bi,int nx,int h,const uint8_t*si,int ny,int T,uint8_t*tex,uint8_t*cov){
 for(int t=0;t<n;t++){ const float*u=uv+6*t; const float*A[3]={at+9*F[3*t],at+9*F[3*t+1],at+9*F[3*t+2]};
  float x0=fminf(u[0],fminf(u[2],u[4])),x1=fmaxf(u[0],fmaxf(u[2],u[4])),y0=fminf(u[1],fminf(u[3],u[5])),y1=fmaxf(u[1],fmaxf(u[3],u[5]));
  float den=(u[3]-u[5])*(u[0]-u[4])+(u[4]-u[2])*(u[1]-u[5]); if(fabsf(den)<1e-9f) continue;
  int a0=(int)floorf(x0),a1=(int)ceilf(x1),b0=(int)floorf(y0),b1=(int)ceilf(y1); if(a0<0)a0=0; if(b0<0)b0=0; if(a1>=T)a1=T-1; if(b1>=T)b1=T-1;
  for(int y=b0;y<=b1;y++)for(int x=a0;x<=a1;x++){ float px=x+.5f,py=y+.5f; float l0=((u[3]-u[5])*(px-u[4])+(u[4]-u[2])*(py-u[5]))/den,l1=((u[5]-u[1])*(px-u[4])+(u[0]-u[4])*(py-u[5]))/den,l2=1-l0-l1;
   int in=l0>=-1e-4f&&l1>=-1e-4f&&l2>=-1e-4f; if(!in) continue; int k=y*T+x; float v[9]; for(int c=0;c<9;c++) v[c]=l0*A[0][c]+l1*A[1][c]+l2*A[2][c];
   float wf=v[3]*v[3],wb=v[4]*v[4],ws=v[5]*v[5],s=v[3]+v[4]+v[5],q=wf+wb+ws,cf[3],cb[3],cs[3]; bil(fi,nx,h,v[0],v[2],cf); bil(bi,nx,h,v[0],v[2],cb); bil(si,ny,h,v[1],v[2],cs);
   float m=s/.04f; m=m<.35f?0:(m>1?1:(m-.35f)/.65f); for(int c=0;c<3;c++){ float r=q>1e-9f?(wf*cf[c]+wb*cb[c]+ws*cs[c])/q:0; r=r*m+v[6+c]*(1-m); tex[3*k+c]=(uint8_t)(r<0?0:r>255?255:r+.5f);} cov[k]=1; } } }
