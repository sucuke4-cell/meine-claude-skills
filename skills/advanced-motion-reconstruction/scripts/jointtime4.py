"""two recordings of the same animation, each with its own stutter and phase: estimate for every film frame of every view the REAL time it shows, and ONE sharp track that explains both.
Gauss-Newton over the whole track (block tridiagonal), smoothness only where the movement is smooth (hard stops stay hard). python jointtime.py in.npy out.npy hi [wa] [c_deg] [wp]"""
import sys; JT=sys.argv[:]; sys.argv=['x']; from track import *; import multiprocessing as mp, scipy.sparse as sp, time; from scipy.sparse.linalg import spsolve
from kworld import SHK; import copy as _cp
def VW(i,j): v=_cp.copy(V[j]); v.C=v.C+v.R.T@SHK[i,j]; return v      # camera of this film frame with its measured shake
from physmooth import rules,point,pivot; CT=[('Left',8,24,'C'),('Left',48,53,'T'),('Left',96,104,'C'),('Right',0,4,'C'),('Right',26,50,'C'),('Right',73,93,'C'),('Right',96,99,'T'),('Left',159,180,'T'),('Left',193,215,'C'),('Right',159,174,'T'),('Right',178,182,'C'),('Right',188,215,'C')]; TRV=np.load('fit/Ktravel.npy'); WC=float(__import__('os').environ.get('WC','6000'))
NP=F.np; NJ=F.n; SG=np.arange(-1.25,1.26,.125)
def at(Q,t):
    t=float(np.clip(t,0,len(Q)-1)); n=min(int(t),len(Q)-2); f=t-n; return F.retract(Q[n],F.diff(Q[n+1],Q[n])*f),n,f
_C={}
def obs(i,j,q,k,sig):
    a=(i,j,k,sig)
    if a not in _C:
        im=cv2.imread(f'frames/k/{i+244*j:04d}.png'); v=VW(i,j); b=ubox(q,v,im,45); _C[a]=(b,F.obs(im,v,b,k,sig,ignore(q,v,b,im)))
    return _C[a]
def grad(a):
    i,j,t,k,sig=a; q,n,f=at(QQ,t); b,O=obs(i,j,q,k,sig); A,g,c=F.step(q,[(VW(i,j),b)],[O],k,sig,(),0.,CH)
    th=F.diff(QQ[n+1],QQ[n])[3:].reshape(-1,3); E0=R.from_rotvec(-f*th).as_matrix(); E1=R.from_rotvec((1-f)*th).as_matrix(); J0=np.zeros((NP,NP)); J1=np.zeros((NP,NP)); J0[:3,:3]=np.eye(3)*(1-f); J1[:3,:3]=np.eye(3)*f
    for x in range(NJ): s=slice(3+3*x,6+3*x); J0[s,s]=(1-f)*E0[x]; J1[s,s]=f*E1[x]
    return n,J0.T@A@J0,J0.T@A@J1,J1.T@A@J1,J0.T@g,J1.T@g,c
def shift(a):
    i,j,k,sig=a; q=at(QQ,i)[0]; b,O=obs(i,j,q,k,sig); return i,j,[F.cost(at(QQ,i+s)[0],[(VW(i,j),b)],[O],k,sig,(),CH) for s in SG]
def acc(Q):   # change of the step from frame to frame, per joint (vector), in the frame of the middle pose
    N=len(Q); D=np.array([F.diff(Q[i+1],Q[i]) for i in range(N-1)]); return D[1:]-D[:-1],D
def viterbi(C,m,lam):   # one real time per film frame, never backwards
    N,K=C.shape; E=C+lam*(SG-m)**2; P=[E[0]]; B=[]
    M=np.where((SG[None,:]+1.0001)>=SG[:,None],0,1e9)   # from row to column: i+s <= i+1+s'
    for i in range(1,N): X=P[-1][:,None]+M; B.append(X.argmin(0)); P.append(X.min(0)+E[i])
    p=[int(P[-1].argmin())]
    for b in B[::-1]: p.append(int(b[p[-1]]))
    return SG[p[::-1]]
if __name__=='__main__':
    src,dst,hi=JT[1],JT[2],int(JT[3]); wa=float(JT[4]) if len(JT)>4 else 150.; cd=np.radians(float(JT[5]) if len(JT)>5 else 8.); wp=float(JT[6]) if len(JT)>6 else 6.
    Q0=np.load(src); Q0=Q0[:,1:-1] if Q0.shape[1]==50 else Q0; QQ=np.load(JT[7]).copy() if len(JT)>7 else Q0.copy(); N=len(QQ); S=np.zeros((N,2)); t0=time.time(); hist=[]
    for it,(k,sig,upd) in enumerate([(.5,.8,1),(.5,.8,1),(.5,.6,1),(.5,.6,1)] if len(JT)>7 else [(.5,1.2,1),(.5,1.2,1),(.5,.8,1),(.5,.8,1),(.5,.6,1),(.5,.6,1),(.5,.6,0),(.5,.6,0)]):
        with mp.get_context('fork').Pool(4) as p:
            if upd:
                R_=p.map(shift,[(i,j,k,sig) for i in range(hi+1) for j in(0,1)],chunksize=4); C=np.zeros((hi+1,2,len(SG)))
                for i,j,c in R_: C[i,j]=c
                for j,m in((0,.2),(1,-.2)): S[:hi+1,j]=viterbi(C[:,j]-C[:,j].min(1)[:,None],m,6.)
                S[:hi+1]-=S[:hi+1].mean()*1.
            G=p.map(grad,[(i,j,i+S[i,j],k,sig) for i in range(hi+1) for j in(0,1)],chunksize=4)
        n=hi+3; H=np.zeros((n,NP,NP)); U=np.zeros((n-1,NP,NP)); g=np.zeros((n,NP)); c=0
        for m,A00,A01,A11,g0,g1,cc in G: H[m]+=A00; H[m+1]+=A11; U[m]+=A01; g[m]+=g0; g[m+1]+=g1; c+=cc
        rows=[];cols=[];val=[]
        def add(r0,c0,M): a_,b_=np.nonzero(M); rows.extend(r0*NP+a_); cols.extend(c0*NP+b_); val.extend(M[a_,b_])
        A2,D=acc(QQ[:n+1])
        for m in range(1,n-1):   # smoothness, robust per joint
            e=A2[m-1]; w=np.zeros(NP); w[:3]=wa*3/(1+(np.linalg.norm(e[:3])/.12)**2)**2
            for x in range(NJ): s=slice(3+3*x,6+3*x); w[s]=wa/(1+(np.linalg.norm(e[s])/cd)**2)**2
            for (x,cx) in((-1,1.),(0,-2.),(1,1.)):
                g[m+x]+=cx*w*e
                for (y,cy) in((-1,1.),(0,-2.),(1,1.)): add(m+x,m+y,np.diag(cx*cy*w))
        for sd,a,b,pv in CT:      # planted feet: the pivot point stays on one spot of the world
            kf=F.rig.idx[sd+'Foot']; l=pivot(kf,pv); P=[point(QQ[m],kf,l) for m in range(a,b+1)]; w=np.array([p+[0,0,TRV[m]] for (p,_),m in zip(P,range(a,b+1))]); cen=np.median(w,0); cen[1]=0
            for (p,Jc),m,w_ in zip(P,range(a,b+1),w): e=w_-cen; H[m]+=WC*Jc.T@Jc; g[m]+=WC*Jc.T@e
        for m in range(n):      # hinges, bending direction, floor
            Jr,yr,wr=rules(QQ[m]); H[m]+=Jr.T@(Jr*wr[:,None]); g[m]+=Jr.T@(wr*yr)
        for m in range(n):
            pr=np.full(NP,wp*(1 if m<hi-4 else 40)); H[m]+=np.diag(pr); g[m]+=pr*F.diff(QQ[m],Q0[m]); z,w=anat(QQ[m]); H[m]+=np.diag(w); g[m]+=w*F.diff(QQ[m],z)
            add(m,m,H[m]+np.diag(.05*np.diag(H[m])+2)); 
            if m<n-1: add(m,m+1,U[m]); add(m+1,m,U[m].T)
        d=-spsolve(sp.csc_matrix((val,(rows,cols)),shape=(n*NP,n*NP)),g.ravel()).reshape(n,NP); d=np.clip(d,-.25,.25); d[hi+1:]=0
        for m in range(hi+1): QQ[m]=F.retract(QQ[m],d[m])
        A2,_=acc(QQ[:hi]); an=np.degrees(np.linalg.norm(A2[:,3:].reshape(len(A2),-1,3),axis=2)); print(it,k,sig,'data cost %.1f'%(c/(2*(hi+1))),'step rms deg %.2f'%np.degrees(np.sqrt((d[:,3:]**2).mean())),'change of speed median/p95/max deg',np.percentile(an,[50,95,100]).round(1),'time side/behind mean',S[:hi+1].mean(0).round(2),round((time.time()-t0)/60,1),'min',flush=True)
        np.save(dst,QQ); np.save(dst.replace('.npy','_time.npy'),S)
