"""edge refinement with body rules measured from the original itself: knees and elbows are pure hinges, knees bend back, elbows bend forward, no foot below the floor.
Runs through the clip forwards and backwards (each frame starts from the smooth motion and from its neighbour), so a limb caught in a wrong minimum is pulled out."""
from edgetime2 import *
HG=[(r.idx[n],s) for n,s in(('LeftLowerLeg',-1),('RightLowerLeg',-1),('LeftLowerArm',1),('RightLowerArm',1))]
FL=[r.idx[n] for n in('LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg','LeftHand','RightHand')]; CR=rd.C.reshape(-1,3); CR=np.unique(CR.round(4),axis=0)
def rules(q,wh=2500.,wl=1500.,wf=2500.):
    """rows (J,y,w): J d + y -> 0"""
    J=[];y=[];w=[]; W,T=F.fk(q)
    for k,s in HG:
        M=R.from_rotvec(q[3+3*k:6+3*k]).as_matrix(); a=M.T@[1.,0,0]; o=3+3*k
        for c in(1,2):
            g=np.zeros(48)
            for m in range(3): e=np.zeros(3); e[m]=1; g[o+m]=-np.cross(e,a)[c]
            J.append(g);y.append(a[c]);w.append(wh)
        th=np.arctan2(M[2,1],M[1,1])
        if th*s<0: g=np.zeros(48);g[o]=1; J.append(g);y.append(th);w.append(wl)
    for k in FL:
        P=(CR*r.size[k])@W[k].T+T[k]
        tol=.15 if 'LowerLeg' in r.names[k] else 0.   # the original itself dips the shin corner ~.14 into the floor in the calm end pose
        for p in P[P[:,1]<-tol]:
            g=np.zeros(48);g[1]=1
            for j in range(F.n):
                if D_[j][k]:
                    d=p-(T[j]+W[j]@r.c1[j])
                    for a in range(3): g[3+3*j+a]=np.cross(W[j][:,a],d)[1]
            J.append(g);y.append(p[1]+tol);w.append(wf)
    return np.array(J),np.array(y),np.array(w)
D_=F._desc()
def pen(q): J,y,w=rules(q); return float((w*y*y).sum())
def solveP(i,X,q,imgs,cam,dl,free,it=((12,4),(8,5),(5,6)),pw=pw,wd=60.):
    q0=X[i].copy(); q=q.copy(); cam=cam.copy(); c0=cam.copy(); dl=np.array(dl,float); d0=dl.copy(); cw=2000. if free else 1e7
    for R_,n in it:
        for k in range(n):
            N=54; B=np.zeros((N,N)); h=np.zeros(N); B[:48,:48]=np.diag(pw); h[:48]=pw*F.diff(q,q0)
            for j in(0,1):
                o=rel(X,i,dl[j]); e,s=residuals(F.retract(q,o),imgs,cam,R_,(j,))[0]; ok=~np.isnan(s); J,Jc=jac(e); J=J[ok]/2;Jc=Jc[ok]/2; y=s[ok]/2; c=max(1.,2.2*np.median(np.abs(y-np.median(y)))) if R_>6 else 1.2; wt=1/(1+(y/c)**2)**2*.12
                dv=(rel(X,i,dl[j]+.25)-rel(X,i,dl[j]-.25))/.5; M=np.zeros((len(J),N)); M[:,:48]=J; M[:,48+2*j:50+2*j]=Jc; M[:,52+j]=J@dv; B+=M.T@(M*wt[:,None]); h+=M.T@(wt*-y)
            J,y,w=rules(q); B[:48,:48]+=J.T@(J*w[:,None]); h[:48]+=J.T@(w*y)
            B[48:52,48:52]+=np.eye(4)*cw; h[48:52]+=(cam-c0)[:,:2].ravel()*cw; B[52:,52:]+=np.eye(2)*wd; h[52:]+=wd*(dl-d0)
            d=-np.linalg.solve(B+np.eye(N)*1e-3,h); d[:48]=np.clip(d[:48],-.15,.15); q=F.retract(q,d[:48]); cam[:,:2]+=np.clip(d[48:52].reshape(2,2),-.05,.05); dl=np.clip(dl+np.clip(d[52:],-.3,.3),-1.6,1.6)
            if np.abs(d[:48]).max()<.002 and np.abs(d[52:]).max()<.03: break
    return q,cam,dl
def total(i,X,q,imgs,cam,dl): return sum(cost_(F.retract(q,rel(X,i,dl[j])),imgs,cam,j) for j in(0,1))+pen(q)/4000
def infoP(i,X,q,imgs,cam,dl):
    A=np.zeros((48,48))
    for j in(0,1): A+=info(F.retract(q,rel(X,i,dl[j])),imgs,cam,(j,))[0]
    J,y,w=rules(q); return A+J.T@(J*w[:,None])*5
def chain(a):
    fr,X,C,free,D,S=a; prev=None; out=[]
    for i in fr:
        imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; best=None
        for st in([X[i],S[i]] if S is not None else [X[i]])+([prev] if prev is not None else []):
            q,c,d=solveP(i,X,st,imgs,C[i],D[i],free[i].any()); f=total(i,X,q,imgs,c,d)
            if best is None or f<best[0]-.01: best=(f,q,c,d)
        prev=best[1]; out.append((i,*best))
    return out
def sweep(X,C,free,D,S=None,fr=(0,244),seg=16,n=4):
    b=list(range(fr[0],fr[1],seg)); J=[]
    for a in b:
        e=min(a+seg+4,fr[1]); s=max(a-4,fr[0]); J+=[(list(range(s,min(a+seg,fr[1]))),X,C,free,D,S),(list(range(e-1,a-1,-1)),X,C,free,D,S)]
    Q=X.copy();C1=C.copy();D1=D.copy();G=np.full(244,1e9)
    with mp.Pool(n) as p:
        for o in p.imap_unordered(chain,J,1):
            for i,f,q,c,d in o:
                if f<G[i]: G[i]=f;Q[i]=q;C1[i]=c;D1[i]=d
            print(o[0][0],o[-1][0],np.round([x[1] for x in o],2).tolist(),flush=True)
    return Q,C1,D1,G
def ijob(a):
    i,X,q,c,d=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; return i,infoP(i,X,q,imgs,c,d),scoreT(i,X,q,imgs,c,d),total(i,X,X[i],imgs,c,d)
def finish(X,Q,C,D,G,name,scale=.03):
    A=np.zeros((244,48,48));B=np.zeros((244,6));g=np.zeros(244)
    with mp.Pool(4) as p:
        for i,a,s,t in p.imap_unordered(ijob,[(i,X,Q[i],C[i],D[i]) for i in range(244)],2): A[i]=a;B[i]=s;g[i]=t
    Y=smooth(Q,A,scale=scale,lam_r=300,lam_p=2000,cr=np.radians(6),cp=.08); np.savez(f'fit/{name}.npz',Q=Q,C=C,D=D,A=A,B=B,X=Y,X0=X,G=G); print(name,'px median',np.median(B[:,[0,3]]).round(3),'p90',np.median(B[:,[1,4]]).round(2),'cost raw',np.median(G).round(3),'worst',[(int(i),round(G[i],1)) for i in np.argsort(-G)[:20]],flush=True); return Y
if __name__=='__main__':
    C0,fr=cams(); z=np.load('fit/E5.npz'); X=z['X']; S=z['Q'].copy(); P={int(x[0]):x[1:49] for x in np.load('fit/pts.npy')}
    for i in(181,182,183): S[i]=P[180]
    Q,C,D,G=sweep(X,C0,fr,z['D'],S); np.savez('fit/P1raw.npz',Q=Q,C=C,D=D,G=G); finish(X,Q,C,D,G,'P1')
