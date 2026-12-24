/* SPDX-License-Identifier: GPL-3.0-or-later */
/* helpers for any_to_3d.py: soft volume carving and picture projection. V is [x][z][y], y fastest. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
void blur3(float*V,int nx,int nz,int ny,float s){
 int r=(int)ceilf(3*s); if(r<1)r=1; if(r>30)r=30; float w[64],t=0; for(int i=-r;i<=r;i++) t+=w[i+r]=expf(-.5f*i*i/(s*s)); for(int i=0;i<=2*r;i++) w[i]/=t;
 long P=(long)nz*ny,N=P*nx; float*B=calloc(N,4);
 #pragma omp parallel for schedule(static)
 for(int i=0;i<nx;i++) for(int q=-r;q<=r;q++){ int a=i+q; if(a<0||a>=nx) continue; float c=w[q+r]; const float*p=V+a*P; float*o=B+i*P; for(long n=0;n<P;n++) o[n]+=c*p[n]; }
 memset(V,0,N*4);
 #pragma omp parallel for schedule(static)
 for(int i=0;i<nx;i++) for(int k=0;k<nz;k++) for(int q=-r;q<=r;q++){ int a=k+q; if(a<0||a>=nz) continue; float c=w[q+r]; const float*p=B+i*P+(long)a*ny; float*o=V+i*P+(long)k*ny; for(int j=0;j<ny;j++) o[j]+=c*p[j]; }
 #pragma omp parallel for schedule(static)
 for(long n=0;n<(long)nx*nz;n++){ const float*p=V+n*ny; float*o=B+n*ny; for(int j=0;j<ny;j++){ float q=0; int a=j-r<0?0:j-r,b=j+r>=ny?ny-1:j+r; for(int m=a;m<=b;m++) q+=w[m-j+r]*p[m]; o[j]=q; } }
 memcpy(V,B,N*4); free(B); }
void sharpen(float*V,const float*H,long N,float g){
 #pragma omp parallel for
 for(long n=0;n<N;n++){ float v=(V[n]-.5f)*g+.5f; v=v<0?0:v>1?1:v; V[n]=v<H[n]?v:H[n]; } }
/* every painted picture point must stay covered: scale each view ray up until it reaches the mask again. ax: 1 front/back, 0 side, 2 top */
void cover(float*V,const float*H,int nx,int nz,int ny,const float*M,int ax){
 long P=(long)nz*ny;
 if(ax==1){
 #pragma omp parallel for
  for(long n=0;n<(long)nx*nz;n++){ float m=M[n],b=0; if(m<=.02f) continue; float*v=V+n*ny; const float*h=H+n*ny; for(int j=0;j<ny;j++) if(v[j]>b) b=v[j]; if(b>=m) continue; if(b>.03f){ for(int j=0;j<ny;j++){ float q=v[j]/b; q=m*q*q*q; if(q<v[j]) q=v[j]; v[j]=q<h[j]?q:h[j]; } } else for(int j=0;j<ny;j++) v[j]=h[j]; } }
 else if(ax==0){ float*b=calloc(P,4); for(int i=0;i<nx;i++){ const float*v=V+i*P; for(long n=0;n<P;n++) if(v[n]>b[n]) b[n]=v[n]; }
 #pragma omp parallel for
  for(int i=0;i<nx;i++){ float*v=V+i*P; const float*h=H+i*P; for(long n=0;n<P;n++){ if(M[n]<=.02f||b[n]>=M[n]) continue; if(b[n]>.03f){ float q=v[n]/b[n]; q=M[n]*q*q*q; if(q<v[n]) q=v[n]; v[n]=q<h[n]?q:h[n]; } else v[n]=h[n]; } } free(b); }
 else {
 #pragma omp parallel for
  for(int i=0;i<nx;i++){ float*b=calloc(ny,4); float*v=V+i*P; const float*h=H+i*P,*m=M+(long)i*ny; for(int k=0;k<nz;k++) for(int j=0;j<ny;j++) if(v[k*ny+j]>b[j]) b[j]=v[k*ny+j]; for(int k=0;k<nz;k++) for(int j=0;j<ny;j++){ long n=k*ny+j; if(m[j]<=.02f||b[j]>=m[j]) continue; if(b[j]>.03f){ float q=v[n]/b[j]; q=m[j]*q*q*q; if(q<v[n]) q=v[n]; v[n]=q<h[n]?q:h[n]; } else v[n]=h[n]; } free(b); } } }
static inline void bil(const uint8_t*I,int w,int h,float x,float y,float*o){ if(x<0)x=0; if(y<0)y=0; if(x>w-1.001f)x=w-1.001f; if(y>h-1.001f)y=h-1.001f; int i=(int)x,j=(int)y; float a=x-i,b=y-j; const uint8_t*p=I+3*((long)j*w+i),*q=p+3*w; for(int c=0;c<3;c++) o[c]=(p[c]*(1-a)+p[c+3]*a)*(1-b)+(q[c]*(1-a)+q[c+3]*a)*b; }
/* at: x y z | nv weights | fill b g r. Every view is a picture plus a 2x4 matrix (object position -> picture pixel) */
void bake(int n,const int*F,const float*uv,const float*at,int nv,const uint8_t**I,const int*WH,const float*M,int T,uint8_t*tex,uint8_t*cov){
 int na=6+nv;
 #pragma omp parallel for schedule(dynamic,2000)
 for(int t=0;t<n;t++){ const float*u=uv+6L*t; const float*A[3]={at+(long)na*F[3*t],at+(long)na*F[3*t+1],at+(long)na*F[3*t+2]};
  float x0=fminf(u[0],fminf(u[2],u[4])),x1=fmaxf(u[0],fmaxf(u[2],u[4])),y0=fminf(u[1],fminf(u[3],u[5])),y1=fmaxf(u[1],fmaxf(u[3],u[5]));
  float den=(u[3]-u[5])*(u[0]-u[4])+(u[4]-u[2])*(u[1]-u[5]); if(fabsf(den)<1e-9f) continue;
  int a0=(int)floorf(x0),a1=(int)ceilf(x1),b0=(int)floorf(y0),b1=(int)ceilf(y1); if(a0<0)a0=0; if(b0<0)b0=0; if(a1>=T)a1=T-1; if(b1>=T)b1=T-1;
  for(int y=b0;y<=b1;y++) for(int x=a0;x<=a1;x++){ float px=x+.5f,py=y+.5f,l0=((u[3]-u[5])*(px-u[4])+(u[4]-u[2])*(py-u[5]))/den,l1=((u[5]-u[1])*(px-u[4])+(u[0]-u[4])*(py-u[5]))/den,l2=1-l0-l1;
   if(l0<-1e-4f||l1<-1e-4f||l2<-1e-4f) continue; long k=(long)y*T+x; float v[32]; for(int c=0;c<na;c++) v[c]=l0*A[0][c]+l1*A[1][c]+l2*A[2][c];
   float s=0,q=0,o[3]={0,0,0}; for(int i=0;i<nv;i++){ float w=v[3+i]; if(w<.004f) continue; s+=w; w*=w; q+=w; const float*m=M+8*i; float c3[3]; bil(I[i],WH[2*i],WH[2*i+1],m[0]*v[0]+m[1]*v[1]+m[2]*v[2]+m[3],m[4]*v[0]+m[5]*v[1]+m[6]*v[2]+m[7],c3); for(int c=0;c<3;c++) o[c]+=w*c3[c]; }
   float m=s/.05f; m=m<.3f?0:m>1?1:(m-.3f)/.7f; for(int c=0;c<3;c++){ float r=q>1e-9f?o[c]/q:0; r=r*m+v[3+nv+c]*(1-m); tex[3*k+c]=(uint8_t)(r<0?0:r>255?255:r+.5f); } cov[k]=1; } } }
