"""R15: move a foot by a small offset and change the leg as little as possible. The measured twist of the thigh and the small sideways turn of the knee stay (the old way rebuilt the leg as a pure hinge and turned the whole leg by up to 28 degrees although the foot moved only .02 studs)."""
import numpy as np, footlock as fl; from scipy.spatial.transform import Rotation as R
r=fl.r
def mr(a,b):
    """smallest rotation that turns direction a into direction b"""
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); s=np.linalg.norm(v); t=np.arctan2(s,a@b); return np.eye(3) if s<1e-12 else R.from_rotvec(v/s*t).as_matrix()
def keepleg(q,s,off,lo=.05):
    """q world pose (48 numbers), off: movement of the ankle in the world, foot keeps its direction"""
    u,l,f=[r.idx[s+x] for x in('UpperLeg','LowerLeg','Foot')]; W,T=fl.fk(q); P=r.par[u]; hip=T[P]+W[P]@r.c0[u]; kn=T[u]+W[u]@r.c0[l]; an=T[l]+W[l]@r.c0[f]; ta=an+off
    a,b=np.linalg.norm(kn-hip),np.linalg.norm(an-kn); d0=an-hip; e0=d0/np.linalg.norm(d0); d=ta-hip; D=np.clip(np.linalg.norm(d),.35,a+b-.003); e=d/np.linalg.norm(d); M=mr(e0,e)
    p=M@((kn-hip)-e0*((kn-hip)@e0)); n=np.linalg.norm(p); fw=-(M@W[u])[:,2]; fw=fw-e*(fw@e); fw/=np.linalg.norm(fw)+1e-9
    if n<lo: p=p+fw*(lo-n)*.5   # nearly straight: the knee goes forwards
    p=p-e*(p@e); p/=np.linalg.norm(p)+1e-9; x=(a*a-b*b+D*D)/(2*D); h=np.sqrt(max(a*a-x*x,0)); k2=hip+e*x+p*h; a2=hip+e*D
    Wu=mr(M@(kn-hip),k2-hip)@M@W[u]; Wl=mr(M@(an-kn),a2-k2)@M@W[l]; o=q.copy(); o[3+3*u:6+3*u]=R.from_matrix(W[P].T@Wu).as_rotvec(); o[3+3*l:6+3*l]=R.from_matrix(Wu.T@Wl).as_rotvec(); o[3+3*f:6+3*f]=R.from_matrix(Wl.T@W[f]).as_rotvec(); return o
if __name__=='__main__':
    from penet import world; m=np.load('fit/snG_R15.npz'); rg=np.random.default_rng(1); G=m['G']; er=[];tu=[];t0=[]
    for i in rg.choice(len(G),400,False):
        q=G[i,:48].copy()
        for s in('Left','Right'):
            off=rg.normal(0,.05,3); W,T=fl.fk(q); o=keepleg(q,s,off); w,t=fl.fk(o); k=r.idx[s+'Foot']; u=r.idx[s+'UpperLeg']; er.append(np.linalg.norm(t[k]-T[k]-off)); tu.append(np.degrees(R.from_matrix(w[u]@W[u].T).magnitude())); o0=keepleg(q,s,np.zeros(3)); w,t=fl.fk(o0); t0.append(np.degrees(R.from_matrix(w[u]@W[u].T).magnitude()))
    print('foot misses its place: median %.4f max %.4f studs | thigh turned: median %.1f p99 %.1f max %.1f deg | without offset max %.4f deg'%(np.median(er),max(er),np.median(tu),np.percentile(tu,99),max(tu),max(t0)))
