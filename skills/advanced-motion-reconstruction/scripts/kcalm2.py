"""new minus old joint turns are kept, but calmer where the body hardly moves. python kcalm2.py old.npy new.npy out.npy [calm sigma] [fast sigma]"""
import sys; KM=sys.argv[:]; sys.argv=['x',KM[1],'x','0','215','0']
from kpelvis import *; import rig; rig.over(rg); from edgesmooth import jitter; from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d
A,B=np.load(KM[1]),np.load(KM[2]); SA=float(KM[4]) if len(KM)>4 else 2.5; SB=float(KM[5]) if len(KM)>5 else .8; n=216; K=(A.shape[1]-3)//3
rvv=lambda Q,k:R.from_rotvec(Q[:n,3+3*k:6+3*k])
D=np.stack([(rvv(A,k).inv()*rvv(B,k)).as_rotvec() for k in range(K)],1)
stp=np.stack([np.r_[0,np.degrees(np.linalg.norm((rvv(A,k)[:-1].inv()*rvv(A,k)[1:]).as_rotvec(),axis=1))] for k in range(K)],1)   # own speed of the joint, deg per frame
def smooth(D,sa,sb):
    O=np.zeros_like(D)
    for k in range(K):
        e=gf(maximum_filter1d(stp[:,k],5),1.5); w=np.clip((7-e)/5,0,1)[:,None]; O[:,k]=w*gf(D[:,k],sa,axis=0)+(1-w)*gf(D[:,k],sb,axis=0)
    return O
def put(D):
    Q=A.copy(); f=np.minimum(1,(n-np.arange(n))/6.)[:,None]
    for k in range(K): Q[:n,3+3*k:6+3*k]=(rvv(A,k)*R.from_rotvec(D[:,k]*f)).as_rotvec()
    Q[:n,:3]=A[:n,:3]+f*(gf(B[:n,:3]-A[:n,:3],sa_,axis=0)); return Q
TT=lambda Q:sum(fc({k:Q[k] for k in range(n)},i,j,t,.6) for i,j,t in films())
J=lambda Q:np.degrees(np.linalg.norm(jitter(Q[:n,3:]),axis=2))
if __name__=='__main__':
    a0=TT(A); print('old',round(a0),'jitter med/p90 %.2f %.2f'%tuple(np.percentile(J(A),[50,90])),'| new',round(TT(B)),'%.2f %.2f'%tuple(np.percentile(J(B),[50,90])),flush=True)
    for sa,sb in((SA,SB),(1.6,.6),(3.5,1.2)) if len(KM)<7 else ((SA,SB),):
        sa_=sa; Q=put(smooth(D,sa,sb)); print('calm',sa,'fast',sb,'cost',round(TT(Q)),'jitter %.2f %.2f'%tuple(np.percentile(J(Q),[50,90])),flush=True)
        if (sa,sb)==(SA,SB): np.save(KM[3],Q)
