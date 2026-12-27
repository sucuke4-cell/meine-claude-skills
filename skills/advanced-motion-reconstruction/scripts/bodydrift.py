"""the standing foot wanders .1-.2 studs in the raw solve: that is measuring error of the BODY place (mostly in depth, which the cameras hardly see), not of the leg.
So the whole body takes it: smooth shift b(t) that keeps the standing soles still, cheap along the view of the main camera, dearer across it. The leg lock afterwards has almost nothing left to do.
shift(kind,Q world,ground mask,view direction (N,2)) -> b (N,2)"""
import numpy as np, scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from contactfix import corners,carry; from mvloops import spans,FEET
def contacts(k,Q,gr,h=.09,vmax=.055,minlen=3):
    o=[]
    for nm in FEET[k]:
        C=corners(k,Q,nm); on=(C[:,:,1].min(1)<h)&gr; d=carry(C); v=np.linalg.norm(d,axis=1); still=on&(np.minimum(v,np.r_[v[:1],v[:-1]])<vmax)
        for a,b in spans(still,minlen,1): o.append((a,b,np.vstack([[0,0],np.cumsum(d[a:b],0)])))
    return o
def shift(k,Q,gr,view,sc=.012,sa=.12,sp_=.05,sm=.006,cap=.35):
    """sc: how still a sole has to be, sa / sp_: allowed shift along / across the view, sm: allowed change of speed per frame (studs)"""
    N=len(Q); C=[c for c in contacts(k,Q,gr) if len(c[2])>2]; M=len(C); rows=[];cols=[];vals=[];rhs=[]; n=0
    def add(cs,vs,r):
        nonlocal n
        for c,v in zip(cs,vs): rows.append(n); cols.append(c); vals.append(v)
        rhs.append(r); n+=1
    for m,(a,b,s) in enumerate(C):
        w=1/sc/np.sqrt(max(1,(b-a)/12))
        for j in range(b-a+1):
            for x in(0,1): add((2*(a+j)+x,2*(N+m)+x),(w,-w),-w*s[j,x])
    for i in range(N):
        v=view[i]/np.linalg.norm(view[i]); add((2*i,2*i+1),(v[0]/sa,v[1]/sa),0); add((2*i,2*i+1),(-v[1]/sp_,v[0]/sp_),0)
        if 0<i<N-1:
            for x in(0,1): add((2*i-2+x,2*i+x,2*i+2+x),(1/sm,-2/sm,1/sm),0)
    A=sp.csr_matrix((vals,(rows,cols)),shape=(n,2*(N+M))); b=spsolve((A.T@A+1e-9*sp.eye(2*(N+M))).tocsc(),A.T@np.array(rhs))[:2*N].reshape(N,2); return b*np.minimum(1,cap/np.maximum(np.linalg.norm(b,axis=1),1e-9))[:,None]
def report(k,Q,gr,txt):
    v=np.array([np.linalg.norm(s-s[0],axis=1).max() for a,b,s in contacts(k,Q,gr)]); print(k,txt,'contacts',len(v),'raw wander median %.3f p90 %.3f max %.3f studs'%(np.median(v),np.percentile(v,90),v.max()),flush=True)
