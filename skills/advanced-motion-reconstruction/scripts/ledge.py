"""the two-hand hang at the edge (20 frames): the red edge board hides the outline, so the place of the body comes from the frames before/after and only the pose is fitted"""
import sys; from climbseed import *; from mv_gap import mix; from mvplot import load
kind,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); D=load(kind); CLIMB[0]=True; IYAW[0]=np.radians(76); S=Solver(kind); S.offp=OFF.copy() if kind=='R6' else np.array([1.,1.05,.05]); S.offw=20.; A,B=D[a][1:-4],D[b][1:-4]; cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a+1); res=[]; prev=None; ims=[]
def hang(q0,arm,leg,sp):
    q=q0.copy(); q[3:]=0
    for u,e,h,l,sd in S.L:
        q[3+3*u:6+3*u]=R.from_euler('XZ',[leg if l else arm,sd*(0 if l else sp)]).as_rotvec()
        if e is not None: q[3+3*e]=-.35 if l else .3
    return q
def fitp(q,wt,wp):
    pr=[(q.copy(),np.r_[np.full(3,wp),np.full(3*S.n,wt),np.full(3*S.n-3,0.)]),S.anat(q)]; n,c=S.gn(q,.25,2.2,6,pr); S.align(n); n,c=S.gn(n,.5,.9,6,pr); return n,c
for i in range(a+1,b):
    S.setframe(half(cap.read()[1],kind)); u=(i-a)/(b-a); m=mix(S,A,B,u); best=None; C=[(m,.5)]+([(prev,.6)] if prev is not None else [])+[(hang(m,x,y,z),.8) for x in(2.3,2.7) for y in(-.15,.2) for z in(-.1,.15)]
    for q,w in C:
        S.off=S.offp.copy(); n,c=fitp(q,w,12.); o=S.off.copy()
        if best is None or c<best[1]: best=(n,c,o)
    n,c,o=best; S.off=o; q2=S.limbs(n,50,i); n2,c2=fitp(q2,.5,12.); 
    if c2<c: n,c,o=n2,c2,S.off.copy()
    prev=n; res.append(np.r_[i,n,o,c]); S.off=o
    if (i-a)%5==0: ims.append(overlayI(S,n))
    print(kind,i,round(c),flush=True)
np.save(f'mv/{kind}_c_{a+1}_{b-1}.npy',np.array(res)); cv2.imwrite(f'out/ledge_{kind}.png',np.vstack(ims))
