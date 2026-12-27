"""joint smoothing of the whole clip: image information + time smoothness + hinges + floor + planted feet fixed in the WORLD (camera frame + travel).
contact = (side, first, last, pivot) ; pivot: T toe edge, H heel edge, C sole centre"""
from edgephys import *
from edgesmooth import lg
UP=.15
def pivot(k,pv): s=r.size[k]; return np.array([0,-s[1]/2,{'T':-s[2]/2,'H':s[2]/2,'C':0.}[pv]])
def point(q,k,l,W=None,T=None):
    if W is None: W,T=F.fk(q)
    p=W[k]@l+T[k]; J=np.zeros((3,48)); J[:,:3]=np.eye(3)
    for j in range(F.n):
        if D_[j][k]:
            d=p-(T[j]+W[j]@r.c1[j])
            for a in range(3): J[:,3+3*j+a]=np.cross(W[j][:,a],d)
    return p,J
def upr(q,k):
    W,T=F.fk(q); u=W[k][:,1]; J=np.zeros((2,48))
    for j in range(F.n):
        if D_[j][k]:
            for m in range(3): c=np.cross(W[j][:,m],u); J[0,3+3*j+m]=c[0]; J[1,3+3*j+m]=c[2]
    return J,u[[0,2]]
def psmooth(Q,A,t,CT=(),scale=.03,lam_r=300.,lam_p=2000.,cr=np.radians(6.),cp=.08,it=8,wp=1.,wc=8000.,X0=None,snaps=(),verbose=False,wt=2500.,lt=4e5,wr=1.,lf=None,crf=None,flat=()):
    """snaps: frames f where a cut in the motion between f-1 and f is real -> no smoothing across"""
    T_,N=Q.shape; X=(Q if X0 is None else X0).copy(); lam=np.r_[np.full(3,lam_p),np.full(N-3,lam_r)]; I0,J0=np.meshgrid(np.arange(N),np.arange(N),indexing='ij'); k=np.arange(N); cen={}; t0=np.array(t,float); t=t0.copy()
    from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
    for _ in range(it):
        rows=[];cols=[];vals=[]; g=np.zeros(T_*N); con=[[] for _ in range(T_)]
        for n,(s,a,b,pv) in enumerate(CT):
            kf=r.idx[s+'Foot']; l=pivot(kf,pv); P=[point(X[i],kf,l) for i in range(a,b+1)]; w=np.array([p+[0,0,t[i]] for (p,_),i in zip(P,range(a,b+1))]); c=np.median(w,0); c[1]=0; cen[n]=c
            for (p,J),i in zip(P,range(a,b+1)): con[i].append((J,p+[0,0,t[i]]-c))
        # travel = camera path, corrected a little so that the planted feet stand still
        a_=np.zeros(T_);b_=np.zeros(T_)
        for i in range(T_):
            for J,y in con[i]: a_[i]+=6000; b_[i]-=6000*y[2]
        D2=np.diff(np.eye(T_),2,axis=0); t=t+np.linalg.solve(np.diag(a_+wt)+lt*D2.T@D2,b_+wt*(t0-t)-lt*D2.T@(D2@(t-t0)))
        for i in range(T_):
            e=np.r_[X[i,:3]-Q[i,:3],lg(Q[i,3:],X[i,3:]).ravel()]; H=A[i]*scale+np.eye(N)*wp; h=H@e
            J,y,w=rules(X[i]); w=w*2*wr; H=H+J.T@(J*w[:,None]); h=h+J.T@(w*y)
            for sd,a,b,wf_ in flat:   # sole horizontal
                if a<=i<=b: J,y=upr(X[i],r.idx[sd+'Foot']); H=H+J.T@J*wf_; h=h+J.T@y*wf_
            for J,y in con[i]: H=H+J.T@J*wc; h=h+J.T@y*wc
            rows.append((i*N+I0).ravel());cols.append((i*N+J0).ravel());vals.append(H.ravel()); g[i*N:(i+1)*N]+=h
        for i in range(1,T_-1):
            if i in snaps or i+1 in snaps: continue
            a=X[i-1,:3]-X[i,:3]; b=X[i+1,:3]-X[i,:3]; ra=lg(X[i,3:],X[i-1,3:]); rb=lg(X[i,3:],X[i+1,3:]); s=np.r_[a+b,(ra+rb).ravel()]; m=np.r_[np.linalg.norm(s[:3])/cp,np.linalg.norm(s[3:].reshape(-1,3),axis=1)/cr]; m=m if crf is None else m/crf[i]; w=np.repeat(1/(1+m**2),3)*lam*(1 if lf is None else lf[i])
            for d1,c1 in((-1,1.),(0,-2.),(1,1.)):
                g[(i+d1)*N:(i+d1+1)*N]+=c1*w*s
                for d2,c2 in((-1,1.),(0,-2.),(1,1.)): rows.append((i+d1)*N+k);cols.append((i+d2)*N+k);vals.append(c1*c2*w)
        M=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(T_*N,T_*N)).tocsc(); d=-spsolve(M,g).reshape(T_,N); d=np.clip(d,-.3,.3)
        X[:,:3]+=d[:,:3]; X[:,3:]=(R.from_rotvec(X[:,3:].reshape(-1,3))*R.from_rotvec(d[:,3:].reshape(-1,3))).as_rotvec().reshape(T_,-1)
        if verbose: print('step',np.abs(d).max().round(3),flush=True)
    return X,cen,t
def feetinfo(X,t):
    o={}
    for s in('Left','Right'):
        k=r.idx[s+'Foot']; a=np.zeros((len(X),12))
        for i,q in enumerate(X):
            W,T=F.fk(q); C=CR*r.size[k]@W[k].T+T[k]; a[i]=np.r_[W[k]@pivot(k,'T')+T[k]+[0,0,t[i]],W[k]@pivot(k,'H')+T[k]+[0,0,t[i]],W[k]@pivot(k,'C')+T[k]+[0,0,t[i]],C[:,1].min(),W[k][1,1],np.degrees(np.arctan2(W[k][0,2],W[k][2,2]))]
        o[s]=a
    return o
def show(X,t,fr):
    f=feetinfo(X,t)
    for s in f:
        print(s)
        for i in fr: a=f[s][i]; print(i,'toe',a[:3].round(2).tolist(),'heel',a[3:6].round(2).tolist(),'low %.2f up %.2f yaw %.0f'%tuple(a[9:]))
if __name__=='__main__':
    t=travel(); t=t-t[0]; z=np.load(sys.argv[1]); show(z[sys.argv[2]],t,range(*eval(sys.argv[3])))
