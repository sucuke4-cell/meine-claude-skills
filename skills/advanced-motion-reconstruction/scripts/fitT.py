"""Analysis-by-synthesis: fit a textured block rig to coloured frames in several calibrated views."""
import numpy as np, cv2, json; cv2.setNumThreads(1)
from scipy.spatial.transform import Rotation as R
from rig import Rig
import render as rd
I3=np.eye(3)
class View:
    def __init__(s,Rc,C,f,cx,cy,box): s.R=np.array(Rc,float);s.C=np.array(C,float);s.f=f;s.cx=cx;s.cy=cy;s.cls=None;s.tex=None;s.box=box  # box x0,y0,w,h
def scaled(v,box,k):
    x0,y0,w,h=box; return (v.R,v.C,v.f*k,v.cx*k,v.cy*k,int(x0*k),int(y0*k),int(h*k),int(w*k))
class Fitter:
    def __init__(s,kind='R15',nose=.2):
        s.rig=Rig(kind); s.tex=rd.textures(s.rig); s.isHead=np.array([n=='Head' for n in s.rig.names]); s.noseC=np.array([0,-.02,-.66]); s.noseS=nose; s.n=s.rig.n
        s.np=3+3*s.n+3*(s.n-1); s.nr=3+3*s.n
    def rot(s,q): return R.from_rotvec(q[3:3+3*s.n].reshape(-1,3)).as_matrix()
    def c0(s,q): c=s.rig.c0.copy(); c[1:]+=q[s.nr:].reshape(-1,3); return c
    def fk(s,q): from rig import _fk; return _fk(q[:3].copy(),s.rot(q),s.rig.par,s.c0(q),s.rig.c1)
    def labels(s,q,v,box,k=1.):
        W,T=s.fk(q); a=scaled(v,box,k)
        return rd.raster(W,T,s.rig.size,s.tex if v.tex is None else v.tex,s.isHead,s.noseC,s.noseS,a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8],rd.C,rd.FCOL)
    def feat(s,q,v,box,k,sig):
        lb,_,_=s.labels(q,v,box,k); return s.blur(rd.pool(lb,2),sig)
    @staticmethod
    def blur(a,sig):
        return cv2.GaussianBlur(a[...,1:],(0,0),sig) if sig>0 else a[...,1:]
    cls=staticmethod(rd.classify)
    def obs(s,bgr,v,box,k,sig,ignore=None):
        x0,y0,w,h=box; c=(v.cls or s.cls)(bgr[y0:y0+h,x0:x0+w]); W=int(w*k)//2;H=int(h*k)//2
        o=np.stack([cv2.resize((c==i).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA) for i in range(8)],-1)
        wt=np.ones((H,W),np.float32)
        if ignore is not None:
            g=cv2.resize(ignore[y0:y0+h,x0:x0+w].astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); wt*=1-g
        return cv2.GaussianBlur(np.ascontiguousarray(o[...,1:]),(0,0),sig,borderType=cv2.BORDER_CONSTANT).astype(np.float32),wt
    def retract(s,q,d):
        o=q.copy(); o[:3]+=d[:3]
        n=s.nr; o[3:n]=(R.from_rotvec(q[3:n].reshape(-1,3))*R.from_rotvec(d[3:n].reshape(-1,3))).as_rotvec().ravel(); o[n:]+=d[n:]; return o
    @staticmethod
    def ker(sig):
        r=max(1,int(np.ceil(2.5*sig))); k=np.exp(-.5*(np.arange(-r,r+1)/sig)**2); return (k/k.sum()).astype(np.float32)
    def _desc(s):
        D=np.zeros((s.n,s.n),bool)
        for i in range(s.n):
            j=i
            while j>=0: D[j,i]=True; j=s.rig.par[j]
        return D
    def step(s,q,views,O,k,sig,prior,lam,chw):
        eps=np.full(s.np,.04); Rj=s.rot(q); W,T=s.fk(q); NP=s.nr if s.rig.n==15 else s.np; Wp=np.empty((NP,s.n,3,3));Tp=np.empty((NP,s.n,3)); joint=np.r_[0,0,0,np.repeat(np.arange(s.n),3),np.repeat(np.arange(1,s.n),3)]
        if not hasattr(s,'D'): s.D=s._desc()
        for p in range(NP):
            if p<3: t=q[:3].copy(); t[p]+=eps[p]; Wp[p]=W; Tp[p]=T+(t-q[:3]); continue
            if p>=s.nr:
                j=joint[p]; e=W[s.rig.par[j]][:,(p-s.nr)%3]*eps[p]; Wp[p]=W; Tp[p]=T+np.where(s.D[j][:,None],e,0); continue
            j=joint[p]; v=np.zeros(3); v[(p-3)%3]=eps[p]; dR=R.from_rotvec(v).as_matrix(); A=W[j]@dR@W[j].T   # world rotation about the joint point
            piv=T[j]+W[j]@s.rig.c1[j]; Wp[p]=np.where(s.D[j][:,None,None],A@W,W); Tp[p]=np.where(s.D[j][:,None],piv+(T-piv)@A.T,T)
        A_=np.zeros((s.np,s.np)); g=np.zeros(s.np); c=0; kr=s.ker(sig)
        for (v,box),(o,wt) in zip(views,O):
            a=scaled(v,box,k); sw=(np.sqrt(wt)[...,None]*(chw if getattr(v,'chw',None) is None else v.chw)).astype(np.float32)
            J,gg,cc=rd.normal_eq(W,T,Wp,Tp,joint[:NP],eps[:NP],s.D,s.rig.size,s.tex if v.tex is None else v.tex,s.isHead,s.noseC,s.noseS,*a,rd.C,rd.FCOL,kr,o,sw,.35); A_[:NP,:NP]+=J@J.T; g[:NP]+=gg; c+=cc
        for q0,w in prior: e=s.diff(q,q0); A_+=np.diag(w); g+=w*e
        return A_,g,c
    def diff(s,q,q0):
        n=s.nr; return np.r_[q[:3]-q0[:3],(R.from_rotvec(q0[3:n].reshape(-1,3)).inv()*R.from_rotvec(q[3:n].reshape(-1,3))).as_rotvec().ravel(),q[n:]-q0[n:]]
    def cost(s,q,views,O,k,sig,prior,chw):
        c=0; W,T=s.fk(q); kr=s.ker(sig)
        for (v,box),(o,wt) in zip(views,O):
            c+=rd.cost_only(W,T,s.rig.size,s.tex if v.tex is None else v.tex,s.isHead,s.noseC,s.noseS,*scaled(v,box,k),rd.C,rd.FCOL,kr,o,(np.sqrt(wt)[...,None]*(chw if getattr(v,'chw',None) is None else v.chw)).astype(np.float32),.35)
        for q0,w in prior: e=s.diff(q,q0); c+=.5*float((w*e*e).sum())
        return c
    def solve(s,q,views,frames,levels=((.25,1.5,6),(.5,1.2,6),(.5,.6,5)),prior=(),ign=None,chw=None,mu0=1.,verbose=False):
        chw=np.array([1,1,1,1,1,.35,.6],np.float32) if chw is None else chw
        for k,sig,it in levels:
            O=[s.obs(f,v,b,k,sig,None if ign is None else ign[i]) for i,((v,b),f) in enumerate(zip(views,frames))]
            mu=mu0; c0=s.cost(q,views,O,k,sig,prior,chw)
            for _ in range(it):
                A,g,_c=s.step(q,views,O,k,sig,prior,mu,chw); ok=False
                for _t in range(5):
                    d=-np.linalg.solve(A+np.diag(mu*np.diag(A)*.1+mu*.05),g); d=np.clip(d,-.35,.35); q1=s.retract(q,d); c1=s.cost(q1,views,O,k,sig,prior,chw)
                    if c1<c0: ok=True; break
                    mu*=4
                if not ok: break
                gain=(c0-c1)/c0; q,c0=q1,c1; mu=max(mu*.4,.01)
                if gain<.002: break
            if verbose: print(k,sig,round(c0,2),flush=True)
        return q,c0
PAL=np.array([[60,50,45],[0,0,220],[0,180,20],[0,220,255],[190,20,90],[255,140,10],[255,255,255],[190,210,225],[20,20,20]],np.uint8)
def overlay(f,q,v,box,img):
    x0,y0,w,h=box; lb,ib,zb=f.labels(q,v,box,1.); a=img[y0:y0+h,x0:x0+w]; b=PAL[lb]; m=lb>0; mix=a.copy(); mix[m]=(a[m]*.4+b[m]*.6).astype(np.uint8)
    e=np.zeros_like(ib,bool); e[:,1:]|=ib[:,1:]!=ib[:,:-1]; e[1:]|=ib[1:]!=ib[:-1]; mix[e]=(255,0,255); bb=np.where(m[...,None],b,a); return np.hstack([a,bb,mix])
def kick_views():
    c=json.load(open('cams2.json')); return [View(c[k]['R'],c[k]['C'],c[k]['f'],640,360,None) for k in('v1','v2')]
def eul(*a): return R.from_euler('YXZ',a,degrees=True).as_rotvec()
