"""Kick Kick Slam: pelvis and both legs of the WHOLE film measured again. Upper body stays, planted feet stay on their spot, the change is smooth in time. python kpelvis.py in.npy out.npy a b [sweeps]"""
import sys; KP=sys.argv[:]; sys.argv=['x','Right','27','44','x','3000']
from kleg3 import *
import kleg3,kleg2,kleg,jointtime4
QQ=np.load(KP[1]); 
for m_ in(kleg3,kleg2,kleg,jointtime4): m_.QQ=QQ
a,b=int(KP[3]),int(KP[4]); kleg2.a,kleg2.b=a,b; NS=int(KP[5]) if len(KP)>5 else 12
IR,IL=ids('Right'),ids('Left'); FR_,FL_=rg.idx['RightFoot'],rg.idx['LeftFoot']; TH=[rg.idx[x+'UpperLeg'] for x in('Right','Left')]; N17=17
PL={k:set() for k in(FR_,FL_)}
for s_,u,w,_ in CT: PL[rg.idx[s_+'Foot']]|=set(range(u,w+1))
def app(m,x):
    q=QQ[m].copy(); W,T=F.fk(q); W0=R.from_rotvec(x[:3]).as_matrix()@W[LT]; q[3+3*LT:6+3*LT]=R.from_matrix(W0).as_rotvec(); q[3+3*UT:6+3*UT]=R.from_matrix(W0.T@W[UT]).as_rotvec()
    for h,I,d in zip(TH,(IR,IL),(x[3:10],x[10:17])):
        q[3+3*h:6+3*h]=(R.from_matrix(W0.T@W[h])*R.from_rotvec(d[:3])).as_rotvec(); q[I[3]]=min(.03,q[I[3]]+d[3]); q[I[4:]]=(R.from_rotvec(q[I[4:]])*R.from_rotvec(d[4:])).as_rotvec()
    W2,T2=F.fk(q); q[:3]+=T[UT]-T2[UT]; return q
def geo2(q):
    W,T=F.fk(q); o=[]
    for k in(FR_,FL_): c=(C8*rg.size[k])@W[k].T+T[k]; o.append((c[:,1].min(),W[k][1,1],T[k]))
    return o
G0={}
WV=np.r_[np.full(3,5.),np.tile([1.5,1.5,1.5,1.5,1.,1.,1.],2)]; WA=np.r_[np.full(3,40.),np.tile([25.,25.,25.,25.,12.,12.,12.],2)]*float(__import__('os').environ.get('WAX','1'))
def pen(m,x,X,q):
    if m not in G0: G0[m]=geo2(QQ[m])
    c=(WV*x**2).sum(); z=np.zeros(17)
    for (low,up,p),(l0,u0,p0),k in zip(geo2(q),G0[m],(FR_,FL_)):
        if m in PL[k]: c+=500*(low-l0)**2+3000*((p-p0)[[0,2]]**2).sum()+60*max(0,u0-up-.02)
        else: c+=500*min(0,low-min(0,l0))**2
    for d in(-1,0,1):
        g=lambda k:x if k==m else X.get(k,z); e=g(m+d-1)-2*g(m+d)+g(m+d+1); c+=(WA*e**2/(1+(e/.6)**2)).sum()
    return c
SG17=np.r_[.12,.2,.12,np.tile([.2,.2,.2,.2,.15,.2,.15],2)]
def one(a_):
    m,X,g,sg,seed=a_; Fm=[f for f in films() if m-1<f[2]<m+1]; rng=np.random.default_rng(seed); s_=SG17*sg; P={k:app(k,X[k]) for k in(m-1,m+1) if k in X}
    def f(x): q=app(m,x); P[m]=q; return sum(fc(P,*u,g) for u in Fm)+pen(m,x,X,q)
    x0=X[m]; best=(f(x0),x0); mu=x0.copy(); C_=np.eye(N17); st=1.
    nb=[X[k] for k in(m-1,m+1) if k in X]
    for y in nb+([.5*(nb[0]+nb[1])] if len(nb)==2 else []):
        e=f(y)
        if e<best[0]: best=(e,y); mu=y.copy()
    for it in range(16):
        L=np.linalg.cholesky(C_+1e-5*np.eye(N17)); Z=mu+(rng.normal(size=(16,N17))@L.T)*s_*st; e=np.array([f(x) for x in Z]); o=np.argsort(e)[:5]
        if e[o[0]]<best[0]: best=(e[o[0]],Z[o[0]]); st*=1.05
        else: st*=.8
        w=np.array([.4,.25,.17,.11,.07]); Y=(Z[o]-mu)/(s_*st); mu=.6*(w@Z[o])+.4*best[1]; C_=.8*C_+.2*(Y.T*w)@Y; C_*=N17/np.trace(C_)
    return m,best[1]
if __name__=='__main__':
    import time,os; from scipy.ndimage import gaussian_filter1d as gf; t0=time.time(); X0=gf(np.load(os.environ['START']),float(os.environ.get('SM','1')),axis=0) if 'START' in os.environ else np.zeros((b-a+1,17)); X={m:X0[m-a].copy() for m in range(a,b+1)}; TT=lambda X:(lambda P:{(i,j):fc(P,i,j,t,.6) for i,j,t in films()})({k:app(k,X[k]) for k in X}); T0=TT({m:np.zeros(17) for m in X}); print('start',round(sum(TT(X).values()),1))
    for sw in range(NS):
        g=1.2 if sw<2 else .6; sg=(1.,1.,.9,.8,.7,.6,.5,.4,.3,.25,.2,.15)[min(11,sw+12-NS)]
        for par in(0,1):
            with mp.get_context('fork').Pool(4) as p:
                for m,x in p.imap_unordered(one,[(m,X,g,sg,sw*1000+m) for m in range(a,b+1) if m%2==par],chunksize=2): X[m]=x
        O=QQ.copy()
        for m in X: O[m]=app(m,X[m])
        np.save(KP[2],O); np.save(KP[2].replace('.npy','_x.npy'),np.array([X[m] for m in range(a,b+1)])); T1=TT(X); print(sw,'sum',round(sum(T1.values()),1),'before',round(sum(T0.values()),1),round((time.time()-t0)/60,1),'min',flush=True)
    for m in range(a,b+1):
        g=[(i,j) for i,j,t in films() if m-.5<=t<m+.5]; e0,e1=sum(T0[k] for k in g),sum(T1[k] for k in g); x=np.degrees(X[m]); print(m,f'cost {e0:.0f}>{e1:.0f}','pelvis',round(np.linalg.norm(x[:3])),'thighs',round(np.linalg.norm(x[3:6])),round(np.linalg.norm(x[10:13])),'knees',round(x[6]),round(x[13]),'feet',round(np.linalg.norm(x[7:10])),round(np.linalg.norm(x[14:17])))
