"""a hidden forearm that sits in the body: the elbow may only bend like a hinge (small side turn as in the rest of the film). For every frame the bend is chosen by picture cost + depth in the body, then the path is made smooth (dynamic programming).
python hingeout.py KIND in.npz out.npz Left lo hi [weight of the body] """
import sys; HA=sys.argv[:]; sys.argv=['x']; import refit; from refit import *; import refitall as RA; from mvfull import toworld; import mvcam; import penet as PN; import numpy as np
from scipy.ndimage import gaussian_filter1d
k,src,dst,side,lo,hi=HA[1:5]+[int(x) for x in HA[5:7]]; wb=float(HA[7]) if len(HA)>7 else 12.
zz={n:v for n,v in np.load(src).items()}; Z=loadz(k); mvcam.worldcam(k,float(np.load(f'fit/fy0_{k}.npy'))); fr=zz['fr'].astype(int); f0=float(zz.get('f0',0)); G=zz['G'].copy(); r=PN.FT[k].rig; j=r.idx[side+'LowerArm']; s=slice(3+3*j,6+3*j); S=MV(k,Z)
xs=np.arange(-5,121,5); ims=dict(frames(k,range(lo,hi+1))); E=np.zeros((hi-lo+1,len(xs))); Pn=E.copy(); B=[]
for q in range(lo,hi+1):
    i=q-fr[0]; w=min(1,(q-lo)/5,(hi-q)/5); old=np.degrees(G[i,s]); c=np.repeat(G[i][None],len(xs),0); side_=old[1:]*(1-w)+np.clip(old[1:],-6,6)*w; B.append((old,w))
    c[:,s]=np.radians(np.c_[xs,np.repeat(side_[None],len(xs),0)]); W,T=PN.world(k,c); o=PN.penet(k,np.array(W),np.array(T)); Pn[q-lo]=np.max([o[n] for n in(side+'LowerArm',side+'Hand') if n in o],0)
    Q=c.copy(); Q[:,1]+=f0; Q=toworld(Q,np.repeat(Z['psi'][i],len(xs)),np.repeat(Z['pos'][i][None],len(xs),0)); S.at(ims[q],q,RA.u_(k,q)); E[q-lo]=[sum(S.ch(x)) for x in Q]
C=E-E.min(1)[:,None]+wb*np.maximum(0,Pn-.05)**1; N=len(C); 
for e in(0,N-1): C[e]+=np.abs(xs-B[e][0][0])*.5
D=np.abs(xs[:,None]-xs[None])*1.; T_=.004*D+.03*np.maximum(0,D-10); V=C[0].copy(); bk=[]
for i in range(1,N): M=V[:,None]+T_; bk.append(M.argmin(0)); V=M.min(0)+C[i]
p=[int(V.argmin())]
for b in bk[::-1]: p.append(int(b[p[-1]]))
x=gaussian_filter1d(xs[p[::-1]].astype(float),2.5,mode='nearest')
for q in range(lo,hi+1):
    old,w=B[q-lo]; i=q-fr[0]; G[i,s]=np.radians([old[0]*(1-w)+x[q-lo]*w,*(old[1:]*(1-w)+np.clip(old[1:],-6,6)*w)])
a,b=lo-fr[0],hi-fr[0]+1; W,T=PN.world(k,G[a:b]); o=PN.penet(k,np.array(W),np.array(T)); v=np.max([o[n] for n in(side+'LowerArm',side+'Hand') if n in o],0); print('bend',[(q,round(float(np.degrees(G[q-fr[0],s][0])))) for q in range(lo,hi+1,4)]); print('in body max %.2f at %d'%(v.max(),lo+v.argmax()),'picture cost best/taken',E.min(1).mean().round(3),np.mean([np.interp(x[n],xs,E[n]) for n in range(N)]).round(3)); zz['G']=G; np.savez(dst,**zz)
