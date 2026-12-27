"""head direction from the red nose in the small front camera. step 1: nose candidates per frame (mv/nosec_KIND.pkl). step 2 fix(): head yaw/pitch so that the projected nose hits the seen one"""
import sys,pickle; from solver import *; from scipy.ndimage import gaussian_filter1d,median_filter
cv2.setNumThreads(1)
def cands(img):
    x0,y0,w,h=IB; c=img[y0:y0+h,x0:x0+w]; b,g,r=[c[...,i].astype(int) for i in range(3)]
    skin=((r>110)&(r-b>14)&(r-b<95)&(r-g<55)&(r-g>2)&(g>90)).astype(np.uint8); red=((r>95)&(r>2.2*g)&(r>2.2*b)).astype(np.uint8); n,l,st,ce=cv2.connectedComponentsWithStats(red); o=[]
    for k in range(1,n):
        a=st[k,4]; X,Y,W_,H_=st[k,:4]
        if not(12<=a<=150) or W_>17 or H_>17: continue
        R0=skin[max(0,Y-6):Y+H_+3,max(0,X-6):X+W_+6]; q=R0.sum()/max(1,R0.size-a)
        if q>.45: o.append((x0+ce[k][0],y0+ce[k][1],q))
    return o
def scan(kind):
    cap=cv2.VideoCapture('ref/moveset.mp4'); o=[]
    while 1:
        ok,f=cap.read()
        if not ok: break
        o.append(cands(half(f,kind)))
    pickle.dump(o,open(f'mv/nosec_{kind}.pkl','wb')); print(kind,'frames with a nose',np.mean([len(x)>0 for x in o]).round(3))
def fix(kind,D):
    """D frame->row. returns {frame:(yaw,pitch,roll) world of the head}, measured frames only"""
    N=pickle.load(open(f'mv/nosec_{kind}.pkl','rb')); F=Fitter(kind); h=F.rig.idx['Head']; p=F.rig.par[h]; out={}; prev=None
    for i in sorted(D):
        if not N[i]: continue
        r=D[i]; W,T=F.fk(r[1:-4]); v=insetview(r[1:4],r[-4:-1]); to=R.from_matrix(W[p]).as_euler('YXZ'); neck=T[p]+W[p]@F.rig.c0[h]; best=None
        for x,y,q in N[i]:
            a=np.array([to[0]*.3,np.clip(to[1]*.5,-.5,.5)]) if prev is None or i-prev[0]>4 else prev[1].copy(); a0=a.copy()
            def pr(a): Rh=R.from_euler('YXZ',[a[0],a[1],.4*to[2]]).as_matrix(); P=neck-Rh@F.rig.c1[h]+Rh@F.noseC; c=v.R@(P-v.C); return np.array([v.f*c[0]/c[2]+v.cx-x,v.f*c[1]/c[2]+v.cy-y])
            for _ in range(8):
                e=pr(a); J=np.stack([(pr(a+d)-e)/.01 for d in np.eye(2)*.01],1); a=a-np.clip(np.linalg.solve(J.T@J+np.eye(2)*2,J.T@e+.6*(a-a0)),-.3,.3)
            e=np.linalg.norm(pr(a)); s=e+6*np.abs(a-a0).sum()
            if best is None or s<best[0]: best=(s,a,e)
        if best[2]<5 and abs(best[1][0])<1.6 and abs(best[1][1])<1.3: out[i]=np.r_[best[1],.4*to[2]]; prev=(i,best[1])
    return out
def apply(kind,D):
    """new rows with the measured head; between measured frames interpolated, then lightly smoothed"""
    from mvplot import climbing; m={i:v for i,v in fix(kind,D).items() if not climbing(kind,i)}; m.update({i:np.zeros(3) for i in D if climbing(kind,i) and i%4==0}); fr=np.array(sorted(D)); k=np.array(sorted(m)); A=np.array([m[i] for i in k]); 
    A=np.stack([np.where(abs(A[:,j]-median_filter(A[:,j],15))>.2,median_filter(A[:,j],15),A[:,j]) for j in range(3)],1); G=np.stack([gaussian_filter1d(np.interp(fr,k,A[:,j]),2.) for j in range(3)],1); F=Fitter(kind); h=F.rig.idx['Head']; p=F.rig.par[h]; O={}
    for f,a in zip(fr,G): r=D[f].copy(); q=r[1:-4]; W,T=F.fk(q); q[3+3*h:6+3*h]=R.from_matrix(W[p].T@R.from_euler('YXZ',a).as_matrix()).as_rotvec(); j=F.nr+3*(h-1); q[j:j+3]=0; O[f]=r
    return O,m,G
if __name__=='__main__':
    for k in('R6','R15'): scan(k)
