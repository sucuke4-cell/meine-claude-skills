"""raw moveset track -> clean motion. Space: HumanoidRootPart frame of the game camera (camera follows the character, so the camera frame = character frame up to a constant), x right, y up (0 = floor), z back.
smooth_track: robust local regression over time; loop: the same regression over the PHASE of a cycle (all visible cycles are averaged, the seam closes by construction)."""
import json,sys; from fitT import *; from mvplot import load
from scipy.spatial.transform import Rotation as R
TL=json.load(open('timeline_moveset.json')); FT={k:Fitter(k) for k in('R6','R15')}
KEY={'W':(0,-1),'S':(0,1),'A':(-1,0),'D':(1,0)}
def keydir(k): v=np.sum([KEY[c] for c in k.replace('Sh','').replace('Ct','').replace('Sp','').split('+') if c in KEY] or [(0,0)],0).astype(float); n=np.linalg.norm(v); return v/n if n else v
from inset import mainview
HOR=253.6   # horizon from the floor flow (calflow.py); the solver ran with 279 -> turn the whole world by 2.7 degrees, the picture stays the same
RC=mainview(hor=HOR).R.T@mainview().R; CAMV=mainview(hor=HOR)
def tilt(Q): Q=Q.copy(); Q[:,:3]=Q[:,:3]@RC.T; Q[:,3:6]=(R.from_matrix(RC)*R.from_rotvec(Q[:,3:6])).as_rotvec(); return Q
_H={}
MVSRC=__import__('os').environ.get('MVSRC')   # e.g. fit/sm_%s.npz: poses of the second solve (root frame, true distances) instead of the first track
_SRC={}
def src(kind):
    if kind not in _SRC: z=np.load(MVSRC%kind); _SRC[kind]=(z['fr'].astype(int),z['G'],(z['c'] if z['c'].ndim==1 else z['c'].sum(1))*10)
    return _SRC[kind]
def hload(kind):
    if MVSRC: f,G,c=src(kind); return {int(i):None for i in f}
    if kind not in _H: import mvhead; _H[kind]=mvhead.apply(kind,load(kind))[0]
    return _H[kind]
def track(kind,a,b,D=None):
    if MVSRC: f,G,c=src(kind); m=(f>=a)&(f<=b); Q=G[m].copy(); x0,z0,y0=np.load(f'mv/ref_{kind}.npy') if __import__('os').path.exists(f'mv/ref_{kind}.npy') else np.load(f'mv/full_{kind}.npz')['ref']; Q[:,0]+=x0; Q[:,1]+=y0; Q[:,2]+=z0; return f[m],Q,c[m]
    D=hload(kind) if D is None else D; n=FT[kind].rig.n; fr=[i for i in range(a,b+1) if i in D]; X=np.array([D[i] for i in fr]); Q=X[:,1:-4].copy(); c=X[:,-1]
    if kind=='R15': Q[:,3+3*n:]=0
    Q=tilt(Q)
    return np.array(fr),Q,c
def conf(c): med=np.array([np.median(c[max(0,i-20):i+21]) for i in range(len(c))]); return np.clip(1.15*med/np.maximum(c,1),.03,1.)**3
def reg(y,w,t,rob,deg=2):
    A=np.stack([t**k for k in range(deg+1)],1); w=w.copy(); w0=w.copy(); L=np.diag([1e-9,1e-6,3e-3][:deg+1])
    for _ in range(7): b=np.linalg.solve((A*w[:,None]).T@A+L,(A*w[:,None]).T@y); e=np.linalg.norm(y-A@b,axis=1); w=w0/(1+(e/rob)**2)
    return b[0]
def kern(Q,W,t,n,rot0=None,rob=.12,sz=None):
    """regression at t=0. W weights, sz = separate weights for the depth coordinate (weakly observed)"""
    o=np.empty(Q.shape[1]); o[:3]=reg(Q[:,:3],W,t,.12); 
    if sz is not None: o[2]=reg(Q[:,2:3],sz,t,.25,1)[0]
    ref=int(np.argmax(W)); 
    for j in range(n):
        R_=R.from_rotvec(Q[:,3+3*j:6+3*j]); c=R_[ref]
        # start from the weighted medoid so that a single bad frame is no reference
        rel=(c.inv()*R_).magnitude(); k=np.argsort(-W)[:7]; M=np.array([sum(W[b]*min((R_[a].inv()*R_[b]).magnitude(),.8) for b in k) for a in k]); c=R_[k[M.argmin()]]
        for _ in range(3): c=c*R.from_rotvec(reg((c.inv()*R_).as_rotvec(),W,t,rob))
        o[3+3*j:6+3*j]=c.as_rotvec()
    m=3+3*n
    for j in range(m,Q.shape[1],3): o[j:j+3]=reg(Q[:,j:j+3],W,t,.12)
    return o
def smooth_track(fr,Q,c,n,sig=1.5,sz=4.,half=9):
    w=conf(c); O=np.empty_like(Q)
    for i,f in enumerate(fr):
        a,b=max(0,i-half),min(len(fr),i+half+1); t=(fr[a:b]-f).astype(float); O[i]=kern(Q[a:b],w[a:b]*np.exp(-.5*(t/sig)**2)+1e-9,t,n,sz=w[a:b]*np.exp(-.5*(t/sz)**2)+1e-9)
    return O
def feats(kind,Q):
    """part directions, used to measure how similar two poses are"""
    F=FT[kind]; f=[]
    for q in Q: W,T=F.fk(q); f.append(np.r_[(W[:,:,1]).ravel(),W[0].ravel()*.7,((T-T[0])*.5).ravel()])
    return np.array(f)
def period(kind,Q,lo,hi,fr=None):
    f=feats(kind,Q); N=len(f); best=[]
    for T in range(lo,min(hi,N-6)+1): d=np.linalg.norm(f[T:]-f[:-T],axis=1); best.append((np.median(np.minimum(d,4)),T))
    e=np.array([b[0] for b in best]); T=np.array([b[1] for b in best]); i=int(e.argmin()); 
    if 0<i<len(e)-1: d=(e[i-1]-e[i+1])/(2*(e[i-1]-2*e[i]+e[i+1])+1e-9); return T[i]+float(np.clip(d,-.5,.5)),e[i],np.median(e)
    return float(T[i]),e[i],np.median(e)
def loop(kind,fr,Q,c,T,skip=0,N=None,sig=1.4,extra=None,hold=9):
    """seamless cycle of N frames; phase 0 = first used frame. End frames of the segment get less weight, so the seam is a cross-fade when only one cycle is visible.
    extra = (phase in frames, poses, weights): more samples of the same cycle, e.g. the mirrored opposite direction"""
    n=FT[kind].rig.n; N=N or int(round(T)); w=conf(c); s0=fr[0]+skip; e=np.minimum(fr-fr[0]-skip+3,fr[-1]-fr+3)/6.; w=w*np.clip(e,.02,1)*(fr>=s0-2); out=[]; ph=(fr-s0).astype(float)
    if extra is not None: ph=np.r_[ph,extra[0]]; Q=np.vstack([Q,extra[1]]); w=np.r_[w,extra[2]]
    for k in range(N):
        t=(ph-k*T/N+T/2)%T-T/2; m=abs(t)<hold; ww=w[m]*np.exp(-.5*(t[m]/sig)**2)+1e-9; out.append(kern(Q[m],ww,t[m],n,sz=w[m]*np.exp(-.5*(t[m]/3.)**2)+1e-9,rob=.18))
    return despike(np.array(out),n)
def unblend(fr,Q,c,T,n,skip=4,span=24,sig=1.4):
    """the first frames of a segment still contain the previous direction. One cycle later the same phase is shown clean: take the difference there and fade it out over `span` frames"""
    s=fr[0]+skip; ks=[]; D=[]
    for f in np.arange(s,fr[-1]-T+1.01):
        def at(x): t=fr-x; m=abs(t)<8; w=conf(c)[m]; return kern(Q[m],w*np.exp(-.5*(t[m]/sig)**2)+1e-9,t[m],n,sz=w*np.exp(-.5*(t[m]/3.)**2)+1e-9)
        ks.append(f); D.append((at(f),at(f+T)))
    if not D: return Q
    f0=np.mean(ks); m=3+3*n; O=Q.copy(); g=np.clip(1-(fr-f0)/span,0,1.6)**1.5*(fr<f0+span)
    e=np.mean([np.r_[b[:3]-a[:3],b[m:]-a[m:]] for a,b in D],0); O[:,:3]+=g[:,None]*e[:3]; O[:,m:]+=g[:,None]*e[3:]
    for j in range(n):
        d=np.mean([(R.from_rotvec(a[3+3*j:6+3*j]).inv()*R.from_rotvec(b[3+3*j:6+3*j])).as_rotvec() for a,b in D],0); O[:,3+3*j:6+3*j]=(R.from_rotvec(Q[:,3+3*j:6+3*j])*R.from_rotvec(g[:,None]*d)).as_rotvec()
    return O
def despike(L,n,it=2):
    """cyclic clean-up: parts that jump away and back get no weight, then a light smoothing over the closed loop"""
    N=len(L)
    for r_ in range(it):
        t=np.arange(-7,8); O=np.empty_like(L)
        for k in range(N): O[k]=kern(L[(k+t)%N],np.exp(-.5*(t/(2.2 if r_==0 else 1.3))**2)+1e-9,t.astype(float),n,sz=np.exp(-.5*(t/4.)**2),rob=.09)
        L=O
    return L
def world(kind,Q):
    F=FT[kind]; WT=[F.fk(q) for q in Q]; return np.array([a for a,b in WT]),np.array([b for a,b in WT])
def low(kind,W,T):
    r=FT[kind].rig; C=rd.C.reshape(-1,3); return (np.einsum('fnij,ncj->fnci',W,C[None]*r.size[:,None])+T[:,:,None])   # corners of all boxes
if __name__=='__main__':
    kind=sys.argv[1]; D=load(kind)
    for a,b,nm,k in TL[kind]:
        if a in D and nm in('Walk','Run','Sprint','Crouch','Climb','Idle','Fly') and b-a>25:
            fr,Q,c=track(kind,a,b,D)
            if len(fr)<b-a: continue
            lo,hi=(12,60) if nm!='Idle' else (30,80); T,e,m=period(kind,Q,lo,hi); W,X=world(kind,Q); y=low(kind,W,X)[...,1].min((1,2)); print(nm,k,a,b,'period',round(T,1),'err',round(e,2),'typical',round(m,2),'floor y',np.percentile(y,[5,50,95]).round(2),'root',np.median(Q[:,:3],0).round(2))
