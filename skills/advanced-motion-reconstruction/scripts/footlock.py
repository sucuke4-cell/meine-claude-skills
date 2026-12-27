"""foot contacts: during a stance the sole is pinned (position + slow heading), hip-knee-ankle solved by two-bone IK with the measured knee side; outside it only floor penetration is removed"""
import numpy as np, sys
from rig import Rig; from scipy.spatial.transform import Rotation as R, Slerp
from scipy.ndimage import gaussian_filter1d
import render as rd
r=Rig('R15'); A_=.822; B_=.926; UPF=.252
def fk(q): return r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix())
def corners(W,T,k): return (rd.C.reshape(-1,3)*r.size[k])@W[k].T+T[k]
def solve_leg(q,s,sole,Rf,pv=None):
    u,l,f=[r.idx[s+x] for x in('UpperLeg','LowerLeg','Foot')]; W,T=fk(q); P=r.par[u]; hip=T[P]+W[P]@r.c0[u]; ank=sole+Rf@np.array([0,UPF,0]); kn0=T[u]+W[u]@r.c0[l]
    d=ank-hip; D=np.linalg.norm(d); e=d/D; D=np.clip(D,.35,A_+B_-.012); x=(A_*A_-B_*B_+D*D)/(2*D); h=np.sqrt(max(A_*A_-x*x,0)); pole=(kn0-hip) if pv is None else pv.copy(); pole=pole-e*(pole@e)
    fw=-W[u][:,2]; fw=fw-e*(fw@e); n=np.linalg.norm(pole); pole=(pole*min(1,n/.15)+fw*max(0,.15-n)); pole/=np.linalg.norm(pole)+1e-9
    kn=hip+e*x+pole*h; an=hip+e*D
    ax=np.cross(e,pole); ax=ax if ax@W[u][:,0]>0 else -ax   # hinge axis
    def B(a,b): y=(a-b)/np.linalg.norm(a-b); X=ax-y*(ax@y); X/=np.linalg.norm(X); return np.stack([X,y,np.cross(X,y)],1)
    Wu,Wl=B(hip,kn),B(kn,an); o=q.copy(); o[3+3*u:6+3*u]=R.from_matrix(W[P].T@Wu).as_rotvec(); o[3+3*l:6+3*l]=R.from_matrix(Wu.T@Wl).as_rotvec(); o[3+3*f:6+3*f]=R.from_matrix(Wl.T@Rf).as_rotvec(); return o
def poles(Q,s,sg=2.):
    """knee direction per frame, averaged over neighbours (weight = how bent the knee is) so that it cannot flip when the leg is nearly straight"""
    u,l=r.idx[s+'UpperLeg'],r.idx[s+'LowerLeg']; V=[]
    for q in Q:
        W,T=fk(q); hip=T[r.par[u]]+W[r.par[u]]@r.c0[u]; kn=T[u]+W[u]@r.c0[l]; an=T[l]+W[l]@r.c0[r.idx[s+'Foot']]; e=an-hip; e/=np.linalg.norm(e); p=kn-hip; p-=e*(p@e); fw=-W[u][:,2]; fw=fw-e*(fw@e)
        if p@fw<0: p=p-2*fw*(p@fw)/(fw@fw)
        V.append(p+.04*fw)
    return gaussian_filter1d(np.array(V),sg,axis=0,mode='nearest')
def flatten(Rf,keep):
    """remove tilt of the sole; keep = part of the tilt that stays (heel raise)"""
    up=Rf[:,1]; a=np.arccos(np.clip(up[1],-1,1)); ax=np.cross(up,[0,1,0]); n=np.linalg.norm(ax)
    return Rf if n<1e-6 else R.from_rotvec(ax/n*a*(1-keep)).as_matrix()@Rf
def raise_dir(p,h,cams):
    """move a point up by h so that it moves as little as possible in the camera images"""
    M=np.eye(3)*.04
    for C in cams: e=p-C; n=np.linalg.norm(e); e/=n; M+=(np.eye(3)-np.outer(e,e))/n**2*100
    i=[0,2]; d=-np.linalg.solve(M[np.ix_(i,i)],M[i,1]*h); return np.array([d[0],h,d[1]])
def reach(q,s,p,Rf,mx=A_+B_-.02):
    """pull a sole target horizontally to the reachable range"""
    u=r.idx[s+'UpperLeg']; W,T=fk(q); P=r.par[u]; hip=T[P]+W[P]@r.c0[u]; a=p+Rf@np.array([0,UPF,0]); d=a-hip; h=np.hypot(d[0],d[2]); m=np.sqrt(max(mx*mx-d[1]**2,.01))
    if h>m: k=m/h; p=p+np.array([d[0]*(k-1),0,d[2]*(k-1)])
    return p
def lock(Q,ST,ease=3,cams=()):
    """ST: list of (side,start,end,keep_tilt)"""
    Q=Q.copy(); T_=len(Q); rep=[]
    for s in('Left','Right'):
        k=r.idx[s+'Foot']; S=np.zeros((T_,3)); F=[]; 
        for i in range(T_): W,T=fk(Q[i]); F.append(W[k]); S[i]=T[k]-W[k]@[0,.15,0]; lw=corners(W,T,k)[:,1].min(); S[i]=S[i] if lw>=0 or not cams else reach(Q[i],s,S[i]+raise_dir(S[i],-lw,cams),W[k])
        PV=poles(Q,s); w=np.zeros(T_); tgS=S.copy(); tgR=[f.copy() for f in F]
        for sd,a,b,keep in ST:
            if sd!=s: continue
            m=range(a,b+1); c=np.median(S[a:b+1],0); G=R.from_matrix(np.array([flatten(F[i],keep) for i in m])); 
            rv=gaussian_filter1d(np.array([(G[0].inv()*g).as_rotvec() for g in G]),2.5,axis=0,mode='nearest'); 
            for _ in range(4):
                for j,i in enumerate(m):
                    g=(G[0]*R.from_rotvec(rv[j])).as_matrix(); p=np.array([c[0],0,c[2]])+g@np.array([0,-.15,0]); p[1]-=((rd.C.reshape(-1,3)*r.size[k])@g.T)[:,1].min(); p2=reach(Q[i],s,p-g@np.array([0,-.15,0])*0-g@np.array([0,.15,0])*0,g,A_+B_-.014); c=c+(p2-p)
            for j,i in enumerate(m):
                tgR[i]=(G[0]*R.from_rotvec(rv[j])).as_matrix(); C=(rd.C.reshape(-1,3)*r.size[k])@tgR[i].T; low=C[:,1].min(); tgS[i]=np.array([c[0],-low,c[2]])+tgR[i]@[0,-.15,0]*0
                tgS[i]=np.array([c[0],0,c[2]])+tgR[i]@np.array([0,-.15,0]); tgS[i,1]-=low; w[i]=1
            for j in range(1,ease+1):
                e=(1-j/(ease+1)); e=e*e*(3-2*e)
                for i,e0 in((a-j,a),(b+j,b)):
                    if 0<=i<T_ and w[i]<1 and w[i]<e:
                        w[i]=e; tgS[i]=S[i]+(tgS[e0]-S[e0]); tgR[i]=R.from_matrix(F[i]).as_matrix() @ (F[e0].T@tgR[e0])
        for i in range(T_):
            if w[i]>0:
                so=S[i]*(1-w[i])+tgS[i]*w[i]; Rf=Slerp([0,1],R.from_matrix([F[i],tgR[i]]))(w[i]).as_matrix()
            else: so,Rf=S[i].copy(),F[i]
            C=(rd.C.reshape(-1,3)*r.size[k])@Rf.T+so+Rf@[0,.15,0]; low=C[:,1].min()
            if w[i]>0 or low<0:
                if low<0: so[1]-=low
                Q[i]=solve_leg(Q[i],s,so,Rf,PV[i])
    return Q
