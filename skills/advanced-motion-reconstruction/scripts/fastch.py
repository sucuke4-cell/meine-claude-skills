"""the same picture distance as refit.chamferm / mvcam.chamfer, several times faster (only the area around the figure, one pass)"""
import numpy as np,cv2; from numba import njit
import os
MU=float(os.environ.get('MU','2.5'))   # every pixel with the wrong colour costs MU on top of its distance: the pure distance grows with the square of a small shift and does not feel errors under ~4 pixels
@njit(cache=True,fastmath=True)
def acc(L,Lo,Do,Dl,near,idx,w,mu):
    a=0.;n=1.
    for y in range(L.shape[0]):
        for x in range(L.shape[1]):
            l=L[y,x]
            if l<len(idx) and idx[l]>=0: j=idx[l]; a+=w[j]*Do[j,y,x]+(w[j]*mu if Lo[y,x]!=l else 0.); n+=w[j]
            if near[y,x]:
                o=Lo[y,x]
                if o<len(idx) and idx[o]>=0: j=idx[o]; a+=w[j]*Dl[j,y,x]+(w[j]*mu if l!=o else 0.); n+=w[j]
    return a/n
def fast(L,Lo,Do,cls,pad,w6,nearmax,sc=1):   # sc=2: picture halved, distances stay in full pixels
    m=((L>0)&(L<nearmax)).astype(np.uint8); ys=np.nonzero(m.any(1))[0]
    if not len(ys): return 14.
    xs=np.nonzero(m.any(0))[0]; pad=pad//sc|1; r=pad//2+2; A=L>0; y0,y1,x0,x1=max(0,ys[0]-r),min(L.shape[0],ys[-1]+r+1),max(0,xs[0]-r),min(L.shape[1],xs[-1]+r+1)
    s=(slice(y0,y1),slice(x0,x1)); l=L[s]; near=cv2.dilate(m[s],np.ones((pad,pad),np.uint8)); Dl=np.full((len(cls),)+l.shape,14.,np.float32); idx=np.full(16,-1,np.int64); w=np.ones(len(cls))
    for j,c in enumerate(cls):
        idx[c]=j; w[j]=w6 if c==6 else 1.; b=(l!=c)
        if not b.all(): Dl[j]=np.minimum(cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,3)*sc,14.)
    return acc(l.astype(np.int64),Lo[s].astype(np.int64),Do[(slice(None),)+s].astype(np.float32),Dl,near,idx,w,MU)
def install():
    import refit,mvcam,sys
    f=lambda L,Lo,Do,pad=41,w6=.7,sc=1: fast(L,Lo,Do,refit.CLM,pad,w6,6,sc); g=lambda L,Lo,Do,pad=31,sc=1: fast(L,Lo,Do,mvcam.CL,pad,.7,99,sc)
    for m in list(sys.modules.values()):
        if getattr(m,'chamferm',None) is refit.chamferm and m is not refit: m.chamferm=f
        if getattr(m,'chamfer',None) is mvcam.chamfer and m is not mvcam: m.chamfer=g
    refit.chamferm=f; mvcam.chamfer=g; refit.chamfer=g
