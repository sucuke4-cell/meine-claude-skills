"""seed pose for climbing: start from an authored climbing pose and search both views with the known small camera (yaw 76)"""
import sys; from climbcam import *
HANG=len(sys.argv)>3
OFF=np.array([.7,.45,.1])
def job(a):
    kind,i=a; CLIMB[0]=True; IYAW[0]=np.radians(76); S=Solver(kind); S.setframe(half(cv2.imread(f'out/mm{i}.png'),kind)); nm=S.rig.idx; v=S.main; bx=S.bx; best=None
    for tr in range(4):
        rng=np.random.default_rng(tr); q=np.zeros(S.np); ray=v.R.T@np.array([(bx[0]+bx[2]/2-v.cx)/v.f,(bx[1]+bx[3]*.38-v.cy)/v.f,1]); q[:3]=ray*9.9; q[3:6]=eul((0 if HANG else (-15,0,15,0)[tr]),0,0); S.off=OFF.copy(); S.offp=OFF.copy(); S.offw=6.
        for u,e,h,leg,sd in S.L:
            up=((.15 if leg else 2.55) if HANG else (.9 if leg else 1.7))+rng.normal(0,.15 if HANG else .35); q[3+3*u:6+3*u]=R.from_euler('XZ',[up,sd*.25]).as_rotvec()
            if e is not None: q[3+3*e]=(-.35 if leg else .3) if HANG else (-1.1 if leg else .7)
        q=S.rescale(q)
        for r_ in range(3): z=S.limbs(q,110,tr*10+r_) if r_ or not HANG else q; z,c=S.fit([z]); q=z
        if best is None or c<best[1]: best=(q,c,S.off.copy())
    q,c,o=best; print(kind,i,round(c),o.round(2),flush=True); np.save(f'mv/seed_{kind}_{i}.npy',np.r_[i,q,o,c,IYAW[0]]); S.off=o; return overlayI(S,q)
if __name__=='__main__':
    kind=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(',')]; cap=cv2.VideoCapture('ref/moveset.mp4')
    for i in fr: cap.set(1,i); cv2.imwrite(f'out/mm{i}.png',cap.read()[1])
    with mp.get_context('fork').Pool(4) as p: cv2.imwrite(f'out/cs_{kind}.png',np.vstack(p.map(job,[(kind,i) for i in fr],1)))
