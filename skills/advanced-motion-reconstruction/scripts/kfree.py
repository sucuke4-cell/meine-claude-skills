"""Kick Kick Slam, last polish: knees and elbows may twist and tilt a little (the film shows it in both views in fast moments), every limb free, whole film together, smooth in time, planted feet stay.
python kfree.py in.npy out.npy legs|arms [sweeps] [start size]"""
import sys; KF=sys.argv[:]; sys.argv=['x',KF[1],'x','0','215','0']
from kpelvis import *; import rig; rig.over(rg)
BL=KF[3]; NS=int(KF[4]); SG0=float(KF[5]) if len(KF)>5 else .5; WO=400.
LIM=[(rg.idx[s+'Upper'+l],rg.idx[s+'Lower'+l],rg.idx[s+e]) for s in('Right','Left') for l,e in((('Leg','Foot'),) if BL=='legs' else (('Arm','Hand'),))]; ND=(3 if BL=='legs' else 0)+18; O0=3 if BL=='legs' else 0
def rv(q,k): return R.from_rotvec(q[3+3*k:6+3*k])
def app(m,x):
    q=QQ[m].copy(); W,T=F.fk(q); d=x[O0:].reshape(2,3,3)
    if BL=='legs':
        W0=R.from_rotvec(x[:3]).as_matrix()@W[LT]; q[3+3*LT:6+3*LT]=R.from_matrix(W0).as_rotvec(); q[3+3*UT:6+3*UT]=R.from_matrix(W0.T@W[UT]).as_rotvec()
        for (h,_,_),e in zip(LIM,d): q[3+3*h:6+3*h]=(R.from_matrix(W0.T@W[h])*R.from_rotvec(e[0])).as_rotvec()
    else:
        for (h,_,_),e in zip(LIM,d): q[3+3*h:6+3*h]=(rv(q,h)*R.from_rotvec(e[0])).as_rotvec()
    for (_,l,f),e in zip(LIM,d): q[3+3*l:6+3*l]=(rv(q,l)*R.from_rotvec(e[1])).as_rotvec(); q[3+3*f:6+3*f]=(rv(q,f)*R.from_rotvec(e[2])).as_rotvec()
    if BL=='legs': W2,T2=F.fk(q); q[:3]+=T[UT]-T2[UT]
    return q
WV=np.r_[np.full(O0,5.),np.tile([1.5]*3+[1.5]*3+[1.]*3,2)]; WA=np.r_[np.full(O0,40.),np.tile([25.]*3+[25.,35.,35.]+[12.]*3,2)]; SG=np.r_[np.array([.12,.2,.12])[:O0],np.tile([.2,.2,.2,.2,.12,.12,.15,.2,.15],2)]
def pen(m,x,X,q):
    c=(WV*x**2).sum(); z=np.zeros(ND)
    if BL=='legs':
        if m not in G0: G0[m]=geo2(QQ[m])
        for (low,up,p),(l0,u0,p0),k in zip(geo2(q),G0[m],(FR_,FL_)):
            if m in PL[k]: c+=500*(low-l0)**2+3000*((p-p0)[[0,2]]**2).sum()+60*max(0,u0-up-.02)
            else: c+=500*min(0,low-min(0,l0))**2
    for _,l,_ in LIM: v=q[3+3*l:6+3*l]; c+=WO*(v[1]**2+v[2]**2)+(200*max(0,v[0]-.03)**2 if BL=='legs' else 200*min(0,v[0]+.05)**2)
    for d in(-1,0,1):
        g=lambda k:x if k==m else X.get(k,z); e=g(m+d-1)-2*g(m+d)+g(m+d+1); c+=(WA*e**2/(1+(e/.6)**2)).sum()
    return c
def one(a_):
    m,X,g,sg,seed=a_; Fm=[f for f in films() if m-1<f[2]<m+1]; rng=np.random.default_rng(seed); s_=SG*sg; P={k:app(k,X[k]) for k in(m-1,m+1) if k in X}
    def f(x): q=app(m,x); P[m]=q; return sum(fc(P,*u,g) for u in Fm)+pen(m,x,X,q)
    x0=X[m]; best=(f(x0),x0); mu=x0.copy(); C_=np.eye(ND); st=1.; nb=[X[k] for k in(m-1,m+1) if k in X]
    for y in nb+([.5*(nb[0]+nb[1])] if len(nb)==2 else []):
        e=f(y)
        if e<best[0]: best=(e,y); mu=y.copy()
    for it in range(15):
        L=np.linalg.cholesky(C_+1e-5*np.eye(ND)); Z=mu+(rng.normal(size=(17,ND))@L.T)*s_*st; e=np.array([f(x) for x in Z]); o=np.argsort(e)[:5]
        if e[o[0]]<best[0]: best=(e[o[0]],Z[o[0]]); st*=1.05
        else: st*=.8
        w=np.array([.4,.25,.17,.11,.07]); Y=(Z[o]-mu)/(s_*st); mu=.6*(w@Z[o])+.4*best[1]; C_=.8*C_+.2*(Y.T*w)@Y; C_*=ND/np.trace(C_)
    return m,best[1]
if __name__=='__main__':
    import time; t0=time.time(); X={m:np.zeros(ND) for m in range(216)}; TT=lambda X:(lambda P:{(i,j):fc(P,i,j,t,.6) for i,j,t in films()})({k:app(k,X[k]) for k in X}); T0=TT(X); print('start',round(sum(T0.values()),1),flush=True)
    for sw in range(NS):
        sg=SG0*.8**sw
        for par in(0,1):
            with mp.get_context('fork').Pool(4) as p:
                for m,x in p.imap_unordered(one,[(m,X,.6,sg,sw*1000+m) for m in range(216) if m%2==par],chunksize=2): X[m]=x
        O=QQ.copy()
        for m in X: O[m]=app(m,X[m])
        np.save(KF[2],O); T1=TT(X); v=np.array([[np.degrees(np.hypot(*O[m][4+3*l:6+3*l])) for _,l,_ in LIM] for m in range(216)]); print(sw,'sum',round(sum(T1.values()),1),'before',round(sum(T0.values()),1),'twist deg median/max',np.median(v,0).round(1),v.max(0).round(1),round((time.time()-t0)/60,1),'min',flush=True)
    for k in sorted(T0,key=lambda k:T1[k]-T0[k])[:14]: print(k,round(T0[k]),'->',round(T1[k]))
    print('done')
