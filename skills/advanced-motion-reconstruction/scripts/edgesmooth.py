"""time smoothing that respects what was seen: minimise  sum (x-q)' A (x-q) + lambda * sum rho(second difference); A = information of the edges in that frame.
Well seen parts keep their measured motion (snaps included), hidden parts are bridged smoothly."""
import numpy as np, sys; from scipy.spatial.transform import Rotation as R; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
def lg(a,b): return (R.from_rotvec(a.reshape(-1,3)).inv()*R.from_rotvec(b.reshape(-1,3))).as_rotvec()
def smooth(Q,A,lam_r=60.,lam_p=400.,cr=np.radians(4.),cp=.05,scale=.5,it=6,P0=None,wp=1.):
    """scale: how far the edge information is trusted (edge points along one line are not independent)"""
    T,N=Q.shape; X=Q.copy(); lam=np.r_[np.full(3,lam_p),np.full(N-3,lam_r)]
    I0,J0=np.meshgrid(np.arange(N),np.arange(N),indexing='ij')
    for _ in range(it):
        rows=[];cols=[];vals=[]; g=np.zeros(T*N)
        for t in range(T):   # data
            e=np.r_[X[t,:3]-Q[t,:3],lg(Q[t,3:],X[t,3:]).ravel()]; H=A[t]*scale+np.eye(N)*wp; rows.append((t*N+I0).ravel());cols.append((t*N+J0).ravel());vals.append(H.ravel()); g[t*N:(t+1)*N]+=H@e
        for t in range(1,T-1):
            a=X[t-1,:3]-X[t,:3]; b=X[t+1,:3]-X[t,:3]; ra=lg(X[t,3:],X[t-1,3:]); rb=lg(X[t,3:],X[t+1,3:]); s=np.r_[a+b,(ra+rb).ravel()]; m=np.r_[np.linalg.norm(s[:3])/cp,np.linalg.norm(s[3:].reshape(-1,3),axis=1)/cr]; w=np.repeat(1/(1+m**2),3)*lam
            k=np.arange(N)
            for d1,c1 in((-1,1.),(0,-2.),(1,1.)):
                g[(t+d1)*N:(t+d1+1)*N]+=c1*w*s
                for d2,c2 in((-1,1.),(0,-2.),(1,1.)): rows.append((t+d1)*N+k);cols.append((t+d2)*N+k);vals.append(c1*c2*w)
        M=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(T*N,T*N)).tocsc(); d=-spsolve(M,g).reshape(T,N); d=np.clip(d,-.3,.3)
        X[:,:3]+=d[:,:3]; X[:,3:]=(R.from_rotvec(X[:,3:].reshape(-1,3))*R.from_rotvec(d[:,3:].reshape(-1,3))).as_rotvec().reshape(T,-1)
    return X
def jitter(Q):
    a=np.array([lg(Q[t],Q[t-1])+lg(Q[t],Q[t+1]) for t in range(1,len(Q)-1)]) if Q.shape[1]==45 else jitter(Q[:,3:]); return a if Q.shape[1]==45 else a
if __name__=='__main__':
    from edgeall import r
    z=np.load(sys.argv[1]); Q0=np.load('fit/Khead.npy'); X=smooth(z['Q'],z['A']); np.save(sys.argv[2],X)
    f=lambda Q:np.degrees(np.median(np.linalg.norm(jitter(Q[:,3:]),axis=2),0)).round(2)
    print(r.names); print('median 2nd diff deg  old',f(Q0).tolist()); print('raw',f(z['Q']).tolist()); print('smooth',f(X).tolist())
    d=np.degrees(np.linalg.norm(np.array([lg(a[3:],b[3:]) for a,b in zip(Q0,X)]),axis=2)); print('median change to Khead deg',np.median(d,0).round(1).tolist()); print('p95',np.percentile(d,95,axis=0).round(1).tolist())
