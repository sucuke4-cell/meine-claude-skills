"""support leg + pelvis as ONE movement: foot stays on its spot, pelvis turns about the waist (everything above stays where it is), the other leg keeps its direction. python kleg3.py Right a b out.npy [slide weight]"""
import sys; K3=sys.argv[:]; sys.argv=['x',K3[1],K3[2],K3[3],'x']+K3[5:]
from kleg2 import *
import kleg2
rg=F.rig; LT=rg.idx['LowerTorso']; UT=rg.idx['UpperTorso']; OS='Left' if s=='Right' else 'Right'; OT=rg.idx[OS+'UpperLeg']; NQ=10; WP=8.
def app(m,x):
    """x: 3 pelvis turn (world), 7 leg values"""
    q=QQ[m].copy(); q[ix]=x[3:]
    if abs(x[:3]).max()<1e-9: return q
    W,T=F.fk(QQ[m]); D=R.from_rotvec(x[:3]).as_matrix(); W0=D@W[LT]; j=T[UT]+W[UT]@rg.c1[UT]; q[3+3*LT:6+3*LT]=R.from_matrix(W0).as_rotvec(); q[3+3*UT:6+3*UT]=R.from_matrix(W0.T@W[UT]).as_rotvec(); q[3+3*OT:6+3*OT]=R.from_matrix(W0.T@W[OT]).as_rotvec()
    W2,T2=F.fk(q); q[:3]+=T[UT]-T2[UT]; return q
def fc(P,i,j,t,g):
    n=min(int(t),len(QQ)-2); f=t-n; q0,q1=P.get(n,QQ[n]),P.get(n+1,QQ[n+1]); q=F.retract(q0,F.diff(q1,q0)*f); v,bx,O=ob(i,j,t,g); return F.cost(q,[(v,bx)],[O],.5,g,(),CH)
def pen3(m,x,X,q):
    low,til,p=geo(q); c=500*low**2+60*max(0,til-.03)+WP*(x[:3]**2).sum()+200*max(0,x[6])**2; Z0=np.r_[0,0,0]
    for d in(-1,0,1):
        g=lambda k:x if k==m else X.get(k,np.r_[Z0,QQ[k][ix]]); e=g(m+d-1)-2*g(m+d)+g(m+d+1); c+=WSM*(e**2/(1+(e/.5)**2)).sum()
    P0=geo(QQ[m])[2]; c+=WS*((p-P0)[[0,2]]**2).sum(); return c
def one3(a_):
    m,X,g,sg,seed=a_; Fm=[f for f in films() if m-1<f[2]<m+1]; rng=np.random.default_rng(seed); s_=np.array([.12,.2,.12,.25,.3,.25,.25,.2,.3,.2])*sg; P={k:app(k,X[k]) for k in(m-1,m+1) if k in X}
    def f(x): q=app(m,x); P[m]=q; return sum(fc(P,*u,g) for u in Fm)+pen3(m,x,X,q)
    x0=X[m]; best=(f(x0),x0); mu=x0.copy(); C_=np.eye(NQ); st=1.
    for it in range(18):
        L=np.linalg.cholesky(C_+1e-5*np.eye(NQ)); Z=mu+(rng.normal(size=(14,NQ))@L.T)*s_*st; e=np.array([f(x) for x in Z]); o=np.argsort(e)[:5]
        if e[o[0]]<best[0]: best=(e[o[0]],Z[o[0]]); st*=1.05
        else: st*=.8
        w=np.array([.4,.25,.17,.11,.07]); Y=(Z[o]-mu)/(s_*st); mu=.6*(w@Z[o])+.4*best[1]; C_=.75*C_+.25*(Y.T*w)@Y; C_*=NQ/np.trace(C_)
    return m,best[1]
if __name__=='__main__':
    X={m:np.r_[0,0,0,QQ[m][ix]] for m in range(a,b+1)}; TT=lambda X:(lambda P:{(i,j):fc(P,i,j,t,.6) for i,j,t in films()})({k:app(k,X[k]) for k in X}); T0=TT(X)
    for sw in range(12):
        g=1.2 if sw<3 else .6; sg=(1.,1.,1.,.8,.8,.6,.5,.4,.3,.25,.2,.15)[sw]
        for par in(0,1):
            with mp.get_context('fork').Pool(3) as p:
                for m,x in p.imap_unordered(one3,[(m,X,g,sg,sw*100+m) for m in range(a,b+1) if m%2==par],chunksize=1): X[m]=x
        if sw%3==2: print(sw,'sum',round(sum(TT(X).values()),1),'before',round(sum(T0.values()),1),flush=True)
    T1=TT(X); O=QQ.copy()
    for m in range(a,b+1):
        q=app(m,X[m]); O[m]=q; l,t,p=geo(q); p0=geo(QQ[m])[2]; print(m,'yaw film',show(s,q)[0],'ours',show(s,QQ[m])[0],'foot moved',np.round((p-p0)[[0,2]],2),'low',round(l,2),'tilt',round(np.degrees(np.arccos(1-t))),'pelvis turned',np.degrees(X[m][:3]).round())
    print(' '.join(f'{i}{"sf"[j]}:{T0[i,j]:.0f}>{T1[i,j]:.0f}' for i,j in T0)); np.save(K3[4],O)
