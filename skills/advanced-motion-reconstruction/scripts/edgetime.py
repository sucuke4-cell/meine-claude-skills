"""second refinement: every view may lie a fraction of a frame before / after the common clock (the two views were recorded separately).
unknowns per frame: pose at the common clock, time shift of each view, small camera correction"""
from edgeall import *; from timescan import at; from edgesmooth import smooth
def rel(X,i,d):
    """motion from frame i to i+d as tangent vector on the pose of frame i"""
    a,b=at(X,i),at(X,i+d); return F.diff(b,a)
def solveT(i,X,q,imgs,cam,dl,free,it=((12,4),(8,5),(5,6)),wd=20.,ws=60.,pw=pw):
    q0=X[i].copy(); q=q.copy(); cam=cam.copy(); c0=cam.copy(); dl=np.array(dl,float); cw=2000. if free else 1e7
    for R_,n in it:
        for k in range(n):
            N=54; B=np.zeros((N,N)); h=np.zeros(N); B[:48,:48]=np.diag(pw); h[:48]=pw*F.diff(q,q0)
            for j in(0,1):
                o=rel(X,i,dl[j]); e,s=residuals(F.retract(q,o),imgs,cam,R_,(j,))[0]; ok=~np.isnan(s); J,Jc=jac(e); J=J[ok]/2;Jc=Jc[ok]/2; y=s[ok]/2; c=max(1.,2.2*np.median(np.abs(y-np.median(y)))) if R_>6 else 1.2; wt=1/(1+(y/c)**2)**2*.12
                dv=(rel(X,i,dl[j]+.25)-rel(X,i,dl[j]-.25))/.5; M=np.zeros((len(J),N)); M[:,:48]=J; M[:,48+2*j:50+2*j]=Jc; M[:,52+j]=J@dv; B+=M.T@(M*wt[:,None]); h+=M.T@(wt*-y)
            B[48:52,48:52]+=np.eye(4)*cw; h[48:52]+=(cam-c0)[:,:2].ravel()*cw
            B[52:,52:]+=np.eye(2)*wd+ws; h[52:]+=wd*dl+ws*dl.sum()
            d=-np.linalg.solve(B+np.eye(N)*1e-3,h); d[:48]=np.clip(d[:48],-.12,.12); q=F.retract(q,d[:48]); cam[:,:2]+=np.clip(d[48:52].reshape(2,2),-.05,.05); dl=np.clip(dl+np.clip(d[52:],-.3,.3),-1.4,1.4)
            if np.abs(d[:48]).max()<.002 and np.abs(d[52:]).max()<.03: break
    return q,cam,dl
def scoreT(i,X,q,imgs,cam,dl): return [x for j in(0,1) for x in score(F.retract(q,rel(X,i,dl[j])),imgs,cam,8,(j,))]
def one(a):
    i,X,q,cam,free,dl,it=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; best=None
    for st in({tuple(dl),(0.,0.),(.6,-.6),(-.6,.6)} if it is None else {tuple(dl)}):
        q1,c1,d1=solveT(i,X,q,imgs,cam,st,free,**({} if it is None else dict(it=it))); s=scoreT(i,X,q1,imgs,c1,d1); f=s[0]+s[3]+.25*(s[1]+s[4])-1.5*(s[2]+s[5])+.15*np.abs(d1).sum()
        if best is None or f<best[0]: best=(f,q1,c1,d1,s)
    _,q1,c1,d1,s=best; A=np.zeros((48,48))
    for j in(0,1): A+=info(F.retract(q1,rel(X,i,d1[j])),imgs,c1,(j,))[0]
    return i,q1,c1,d1,A,s
def runT(X,Q,C,free,D,it=None,fr=range(244),n=4):
    Q=Q.copy();C=C.copy();D=D.copy();A=np.zeros((244,48,48));B=np.zeros((244,6))
    with mp.Pool(n) as p:
        for k,(i,q,c,d,a,s) in enumerate(p.imap_unordered(one,[(i,X,Q[i],C[i],free[i].any(),D[i],it) for i in fr],1)): Q[i]=q;C[i]=c;D[i]=d;A[i]=a;B[i]=s; k%40==0 and print(k,i,s,d.round(2),flush=True)
    return Q,C,D,A,B
def rep(t,B,D): print(t,'px median',np.median(B[:,[0,3]]).round(2),'p90',np.median(B[:,[1,4]]).round(2),'found',B[:,[2,5]].mean().round(3),'shift v0-v1 median',np.median(D[:216,0]-D[:216,1]).round(2),'|shift|>.4:',[(int(i),D[i].round(2).tolist()) for i in np.nonzero(np.abs(D).max(1)>.4)[0]],flush=True)
if __name__=='__main__':
    C0,fr=cams(); z=np.load('fit/E1.npz'); X=smooth(z['Q'],z['A'],scale=.12); D=np.zeros((244,2)); Q,C=z['Q'],z['C']
    for n in(2,3):
        Q,C,D,A,B=runT(X,X,C0,fr,D,None if n==2 else ((8,5),(5,6))); rep(f'E{n}',B,D); X=smooth(Q,A,scale=.12); np.savez(f'fit/E{n}.npz',Q=Q,C=C,D=D,A=A,B=B,X=X)
