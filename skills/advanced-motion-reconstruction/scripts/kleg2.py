"""the same leg as ONE movement: knots on whole frames, both views together, sole on the floor, smooth. python kleg2.py Right a b out.npy [slide weight]"""
import sys; K2=sys.argv[:]; sys.argv=['x']
from kleg import *; import kleg
s,a,b=K2[1],int(K2[2]),int(K2[3]); ix=ids(s); WS=float(K2[5]) if len(K2)>5 else 0.; FT=F.rig.idx[s+'Foot']; TR=np.load('fit/Ktravel.npy'); SR=[]
def films():
    o=[]
    for i in range(max(0,a-3),min(244,b+4)):
        for j in(0,1):
            t=max(0.,i+KT[i,j])
            if a-1<t<b+1: o.append((i,j,t))
    return o
_O={}
def ob(i,j,t,g):
    k=(i,j,g)
    if k not in _O:
        q=at(QQ,t)[0]; im=cv2.imread(f'frames/k/{i+244*j:04d}.png'); v=VW(i,j); bx=ubox(q,v,im,60); ig=ignore(q,v,bx,im)
        for h in(1.2,.6): _O[(i,j,h)]=(v,bx,F.obs(im,v,bx,.5,h,ig))
    return _O[k]
C8=np.unique(rd.C.reshape(-1,3),axis=0)
def geo(q):
    W,T=F.fk(q); c=(C8*F.rig.size[FT])@W[FT].T+T[FT]; low=c[:,1].min(); p=T[FT]; return low,1-W[FT][1,1],p
def filmcost(X,i,j,t,g):
    n=min(int(t),len(QQ)-2); f=t-n; q0,q1=QQ[n].copy(),QQ[n+1].copy()
    if n in X: q0[ix]=X[n]
    if n+1 in X: q1[ix]=X[n+1]
    q=F.retract(q0,F.diff(q1,q0)*f); v,bx,O=ob(i,j,t,g); return F.cost(q,[(v,bx)],[O],.5,g,(),CH)
def rv(x): return np.r_[x]
def full(m,X): q=QQ[m].copy(); q[ix]=X.get(m,QQ[m][ix]) if isinstance(X,dict) else X; return q
def pen(m,x,X):
    q=full(m,x); low,til,p=geo(q); c=500*low**2+60*max(0,til-.03)
    for d in(-1,0,1):
        g=lambda k:x if k==m else X.get(k,QQ[k][ix]); e=g(m+d-1)-2*g(m+d)+g(m+d+1); c+=WSM*(e**2/(1+(e/.5)**2)).sum()
    if WS:
        w=lambda k,y:geo(full(k,y))[2]+[0,0,TR[k]]; P=w(m,x)
        for k in(m-1,m+1): d_=(P-w(k,X.get(k,QQ[k][ix])))[[0,2]]; c+=WS*(d_**2).sum()
    c+=200*max(0,x[3])**2; return c
WSM=6.
def one(args):
    m,X,g,sg,seed=args; Fm=[f for f in films() if m-1<f[2]<m+1]; rng=np.random.default_rng(seed); s_=np.array([.25,.3,.25,.25,.2,.3,.2])*sg
    def f(x): Y=dict(X); Y[m]=x; return sum(filmcost(Y,*q,g) for q in Fm)+pen(m,x,X)
    x0=X[m]; best=(f(x0),x0); mu=x0.copy(); C_=np.eye(7); st=1.
    for k in(m-1,m+1):
        for y in(.5*(X.get(k,QQ[k][ix])+x0),X.get(k,QQ[k][ix])):
            e=f(y)
            if e<best[0]: best=(e,y); mu=y.copy()
    for it in range(16):
        L=np.linalg.cholesky(C_+1e-5*np.eye(7)); Z=mu+(rng.normal(size=(12,7))@L.T)*s_*st; e=np.array([f(x) for x in Z]); o=np.argsort(e)[:4]
        if e[o[0]]<best[0]: best=(e[o[0]],Z[o[0]]); st*=1.05
        else: st*=.8
        w=np.array([.45,.27,.17,.11]); Y=(Z[o]-mu)/(s_*st); mu=.6*(w@Z[o])+.4*best[1]; C_=.75*C_+.25*(Y.T*w)@Y; C_*=7/np.trace(C_)
    return m,best[1]
def total(X,g=.6): return {(i,j):filmcost(X,i,j,t,g) for i,j,t in films()}
if __name__=='__main__':
    X={m:QQ[m][ix].copy() for m in range(a,b+1)}; T0=total(X)
    pr=np.load(f'fit/kleg_{s}_27.npy') if False else None
    for sw in range(10):
        g=1.2 if sw<3 else .6; sg=(1.,1.,.8,.8,.6,.5,.4,.3,.25,.2)[sw]
        for par in(0,1):
            with mp.get_context('fork').Pool(3) as p:
                for m,x in p.imap_unordered(one,[(m,X,g,sg,sw*100+m) for m in range(a,b+1) if m%2==par],chunksize=1): X[m]=x
        print(sw,'sum',round(sum(total(X).values()),1),'before',round(sum(T0.values()),1),flush=True)
    T1=total(X)
    for m in range(a-1,b+2):
        q=full(m,X); l,t,p=geo(q); l0,t0_,p0=geo(QQ[m]); print(m,'yaw film',show(s,q)[0],'ours',show(s,QQ[m])[0],'foot world',np.round(p+[0,0,TR[m]],2),'ours',np.round(p0+[0,0,TR[m]],2),'low',round(l,2),'tilt',round(np.degrees(np.arccos(1-t)),0),'knee',round(np.degrees(q[ix[3]])),round(np.degrees(QQ[m][ix[3]])))
    print(' '.join(f'{i}{"sf"[j]}:{T0[i,j]:.0f}>{T1[i,j]:.0f}' for i,j in T0)); O=QQ.copy()
    for m in X: O[m][ix]=X[m]
    np.save(K2[4],O)
