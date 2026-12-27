"""R15 lying in the curve: body orientation carried over from the R6 track of the same moment (same input), limbs interpolated between safe frames, then refined on the picture with a prior. python bank.py a b"""
import sys; from solver import *; from mv_gap import mix; from mvplot import load
a,b=int(sys.argv[1]),int(sys.argv[2]); D=load('R15'); E=load('R6'); S=Solver('R15'); S.offp=np.array([.1,-.1,-1.4]); S.offw=8.; rot=lambda D_,i:R.from_rotvec(D_[i][4:7])
A,B=D[a][1:-4],D[b][1:-4]; dA=rot(E,a).inv()*rot(D,a); dB=rot(E,b).inv()*rot(D,b); cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a+1); res=[]; prev=None; print('rig offset deg',np.degrees(dA.magnitude()).round(1),np.degrees(dB.magnitude()).round(1),np.degrees((dA.inv()*dB).magnitude()).round(1))
def fitp(q,wt,wp,wr):
    P=np.r_[np.full(3,wp),np.full(3*S.n,wt),np.full(3*S.n-3,0.)]; P[3:6]=wr; pr=[(q.copy(),P),S.anat(q)]; n,c=S.gn(q,.25,2.2,7,pr); S.align(n); n,c=S.gn(n,.5,.9,6,pr); return n,c
for i in range(a+1,b):
    S.setframe(half(cap.read()[1],'R15')); u=(i-a)/(b-a); m=mix(S,A,B,u); rr=rot(E,i)*dA*R.from_rotvec((dA.inv()*dB).as_rotvec()*u); m[3:6]=rr.as_rotvec(); C=[(m,.8)]
    if prev is not None: p=prev.copy(); p[3:6]=(R.from_rotvec(prev[3:6])*(rot(E,i-1).inv()*rot(E,i))).as_rotvec(); C.append((p,1.2))
    best=None
    for q,w in C:
        S.off=S.offp.copy(); q=S.rescale(q); n,c=fitp(q,w,.5,1.5)
        if best is None or c<best[1]: best=(n,c,S.off.copy())
    n,c,o=best; prev=n; res.append(np.r_[i,n,o,c])
    if i%8==0: print(i,round(c),o.round(2),end=' | ',flush=True)
np.save(f'mv/t3.npy',np.array(res))
