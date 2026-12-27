"""put newly solved limbs (local joint turns) of a few frames into the finished take, softly at both ends; body, travel and the other limbs stay. python splicelegs.py KIND take.npz solve.npz out.npz lo hi 'LeftUpperLeg,LeftLowerLeg,...' [sigma]"""
import sys; SL=sys.argv[:]; sys.argv=['x']; from penet import *; import numpy as np; from scipy.spatial.transform import Rotation as R
k,take,sol,out,lo,hi,parts=SL[1:8]; lo,hi=int(lo),int(hi); sg=float(SL[8]) if len(SL)>8 else .6; z={n:v for n,v in np.load(take).items()}; s=np.load(sol); f=z['fr'].astype(int); g=s['fr'].astype(int); G=z['G'].copy(); r=FT[k].rig
i=np.arange(lo,hi+1)-f[0]; h=np.arange(lo,hi+1)-g[0]; w=np.clip(np.minimum(np.arange(len(i)),np.arange(len(i))[::-1])/1.,0,1); w[[0,-1]]=0
for p in parts.split(','):
    c=slice(3+3*r.idx[p],6+3*r.idx[p]); A=R.from_rotvec(G[i][:,c]); B=R.from_rotvec(s['Q'][h][:,c]); M=A*R.from_rotvec((A.inv()*B).as_rotvec()*w[:,None]); q=M.as_quat()
    for n in range(1,len(q)):
        if (q[n]*q[n-1]).sum()<0: q[n]*=-1
    ker=np.exp(-.5*(np.arange(-2,3)/max(sg,1e-3))**2); S=q.copy()
    for n in range(len(q)): u=np.clip(np.arange(n-2,n+3),0,len(q)-1); x=(q[u]*ker[:,None]).sum(0); S[n]=x/np.linalg.norm(x)
    S[[0,-1]]=q[[0,-1]]; G[i[0]:i[-1]+1,c]=R.from_quat(S).as_rotvec()
def step(X):
    W,T=world(k,X[i[0]-3:i[-1]+4]); W=np.array(W); D=np.einsum('fnij,fnik->fnjk',W[:-1],W[1:]); a=np.degrees(np.arccos(np.clip((np.trace(D,axis1=2,axis2=3)-1)/2,-1,1))); T=np.array(T); from mvclean import low; L=low(k,W,T)[...,1].min(-1); return {p:a[:,r.idx[p]].round().astype(int).tolist() for p in parts.split(',')},{p:L[:,r.idx[p]].round(2).tolist() for p in parts.split(',')}
for n,X in(('before',z['G']),('after',G)):
    a,l=step(X); print(n); [print('  turn/frame',p,v) for p,v in a.items()]; [print('  lowest',p,v) for p,v in l.items()]
z['G']=G; np.savez(out,**z)
