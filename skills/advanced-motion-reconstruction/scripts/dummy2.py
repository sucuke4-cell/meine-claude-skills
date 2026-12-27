"""training dummy, every film frame and every view on its own: tilt (deg) and world z, from its whole silhouette (figure, green effects and white glow are left out). -> fit/dummy2.npy (244,2,[pitch,z,cost,visible])"""
import sys; D2=sys.argv[:]; sys.argv=['x']; import os; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
from fit import *; from dummytrack_fn import dq; from kworld import *; import multiprocessing as mp; from jointtime import at
G=Fitter('R6'); F=Fitter('R15'); V=kick_views(); TK=np.load('out/Kj3a.npy'); TS=np.load('out/Kj3a_time.npy'); K_=.5; BX=[(560,60,600,620),(380,60,560,620)]
D0=np.load('fit/Dworld.npy')
def obs(i,j):
    x0,y0,w,h=BX[j]; f=cv2.imread(f'frames/k/{i+244*j:04d}.png'); a=cv2.resize(f[y0:y0+h,x0:x0+w],None,fx=K_,fy=K_,interpolation=cv2.INTER_AREA).astype(int); B,G_,R_=a[...,0],a[...,1],a[...,2]; mx=a.max(-1)
    fg=((R_-B>4)&(mx>62))|((mx>92)&(abs(G_-R_)<34)&(B-R_<34)); gr=(G_>R_+26)&(G_>B+8); wt=np.ones(fg.shape,np.float32); wt[cv2.dilate(gr.astype(np.uint8),np.ones((3,3),np.uint8))>0]=.0; wt[cv2.dilate((a.min(-1)>240).astype(np.uint8),np.ones((9,9),np.uint8))>0]=0
    wv_=wv(V[j],i,SHK[i,j]); q=wq(at(TK,i+TS[i,j])[0],i); lb=F.labels(q,wv_,BX[j],K_)[0]; m=cv2.dilate((lb[:fg.shape[0],:fg.shape[1]]>0).astype(np.uint8),np.ones((9,9),np.uint8)); wt[m>0]=0
    return cv2.GaussianBlur(fg.astype(np.float32),(0,0),.8),wt,wv_
def sil(p,v,b):
    q=dq((np.radians(p[0]),0.,p[1])); W,T=G.fk(q); lb=rd.raster(W,T,G.rig.size,G.tex*0,G.isHead,np.zeros(3),.01,*scaled(v,b,K_),rd.C,rd.FCOL)[0]; return cv2.GaussianBlur((lb>0).astype(np.float32),(0,0),.8)
def one(a):
    from scipy.optimize import minimize
    i,j=a; o,wt,v=obs(i,j); z0=D0[i,2]+TR[i]; c=lambda p:float((wt*abs(sil(p,v,BX[j])[:o.shape[0],:o.shape[1]]-o)).sum())
    g=[(c((th,z)),th,z) for th in (0,4,8,12) for z in z0+np.arange(-.45,.46,.15)]; g.sort(); best=None
    for _,th,z in g[:3]:
        r=minimize(c,(th,z),method='Nelder-Mead',options=dict(initial_simplex=[(th,z),(th+1.5,z),(th,z+.08)],xatol=.02,fatol=.05,maxiter=90)); best=r if best is None or r.fun<best.fun else best
    s=sil(best.x,v,BX[j]); return i,j,[best.x[0],best.x[1],best.fun,float((s*wt[:s.shape[0],:s.shape[1]]).sum()/s.sum())]
if __name__=='__main__':
    hi=int(D2[1]) if len(D2)>1 else 157; O=np.full((244,2,4),np.nan)
    with mp.Pool(4) as p:
        for i,j,r in p.imap_unordered(one,[(i,j) for i in range(hi) for j in(0,1)],4): O[i,j]=r
    np.save('fit/dummy2.npy',O);
    np.set_printoptions(precision=1,suppress=True,linewidth=200)
    for a,b in((0,34),(36,60),(60,84),(84,104),(104,157)): print(a); print('side pitch',O[a:b,0,0]); print('back pitch',O[a:b,1,0]); print('side z*10',10*O[a:b,0,1]); print('back z*10',10*O[a:b,1,1]); print('vis',10*O[a:b,0,3],10*O[a:b,1,3])
