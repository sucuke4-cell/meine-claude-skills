"""limbs nobody can see end up inside the body. Such runs are replaced: rotation (and joint slide of R6) between the last and the next clean frame, then the limb is turned out of the body if it still cuts it."""
from penet import *; from scipy.spatial.transform import Slerp
CH={'R6':{n:[n] for n in('Left Leg','Right Leg','Left Arm','Right Arm')},'R15':{s+l:[s+'Upper'+l,s+'Lower'+l,s+e] for s in('Left','Right') for l,e in(('Leg','Foot'),('Arm','Hand'))}}
def fold(kind,W,n):
    r=FT[kind].rig; k=r.idx[n]; p=r.par[k]; return np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f',np.array(W)[:,p,:,1],np.array(W)[:,k,:,1]),-1,1)))
def repair(kind,Q,lim=.38,pad=2,it=3,verbose=True):
    Q=Q.copy(); r=FT[kind].rig; n0=3+3*r.n; tot={}
    for _ in range(it):
        W,T=world(kind,Q); o=penet(kind,W,T); any_=False
        for nm,ch in CH[kind].items():
            b=np.max([o[c] for c in ch if c in o],0)>lim
            if kind=='R6' and 'Leg' in nm: b|=fold(kind,W,nm)>135
            if not b.any(): continue
            any_=True; tot[nm]=tot.get(nm,0)+int(b.sum()) if _==0 else tot.get(nm,0)
            for a,e in runs(b,8):
                a0=max(0,a-pad); e0=min(len(Q)-1,e+pad)
                for c in ch:
                    j=r.idx[c]; s=slice(3+3*j,6+3*j); t=np.arange(a0+1,e0); u=(t-a0)/(e0-a0); u=u*u*(3-2*u); Q[t,s]=Slerp([0,1],R.from_rotvec(Q[[a0,e0],s]))(u).as_rotvec()
                    if Q.shape[1]>n0 and j: s2=slice(n0+3*(j-1),n0+3*j); Q[t,s2]=Q[a0,s2]*(1-u[:,None])+Q[e0,s2]*u[:,None]
        pad+=3
        if not any_: break
    # what still cuts: swing the whole limb away from the body in small steps (forward for legs/arms in front, else sideways)
    W,T=world(kind,Q); o=penet(kind,W,T); left=0
    for nm,ch in CH[kind].items():
        v=np.max([o[c] for c in ch if c in o],0); A=np.zeros((len(Q),3)); j=r.idx[ch[0]]; s=slice(3+3*j,6+3*j); sd=-1 if 'Left' in nm else 1
        for i in np.nonzero(v>lim)[0]:
            best=None
            for g in range(6,61,6):
                for d in([-1,0,0],[1,0,0],[0,0,sd],[.7,0,.7*sd],[-.7,0,.7*sd]):
                    q=Q[i].copy(); dv=np.radians(g)*np.array(d,float); q[s]=(R.from_rotvec(dv)*R.from_rotvec(q[s])).as_rotvec(); w,t=world(kind,q[None]); m=max(float(x[0]) for n,x in penet(kind,w,t).items() if n in ch)
                    if m<=lim*.8: best=dv; break
                if best is not None: break
            if best is None: left+=1
            else: A[i]=best
        if A.any(): A=gaussian_filter1d(np.maximum.reduce([np.roll(A,k,0) for k in(-1,0,1)])*0+A,2.5,axis=0)*1.25; Q[:,s]=(R.from_rotvec(A)*R.from_rotvec(Q[:,s])).as_rotvec()
    W,T=world(kind,Q); m=np.max(list(penet(kind,W,T).values()),0)
    if verbose: print(kind,'hidden limbs repaired',tot,'unsolved',left,'| now >15%:',int((m>.15).sum()),'>35%:',int((m>.35).sum()))
    return Q
from scipy.ndimage import gaussian_filter1d
if __name__=='__main__':
    for k in('R6','R15'): z=np.load(f'mv/full_{k}.npz'); repair(k,z['G'])
