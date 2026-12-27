"""R6 frames that lost the pose: start from the R15 pose of the same moment (same input), refine on both pictures. python cross6.py a b"""
import sys; from solver import *; from mvplot import load
a,b=int(sys.argv[1]),int(sys.argv[2]); D=load('R6'); E=load('R15'); S=Solver('R6'); S5=Solver('R15'); r=S.rig.idx; r5=S5.rig.idx; cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a); res=[]; prev=None
def conv(i):
    q5=E[i][1:-4]; W,T=S5.fk(q5); q=np.zeros(S.nr+3*(S.rig.n-1)); q[:3]=T[r5['UpperTorso']]-W[r5['UpperTorso']][:,1]*.2; Wt=W[r5['UpperTorso']]; q[3:6]=R.from_matrix(Wt).as_rotvec()
    for l in('Left','Right'):
        for p,c in(('Arm',('UpperArm','LowerArm','Hand')),('Leg',('UpperLeg','LowerLeg','Foot'))):
            U=W[r5[l+c[0]]]; y=T[r5[l+c[0]]]+U[:,1]*S5.rig.size[r5[l+c[0]]][1]/2-(T[r5[l+c[2]]]); y/=np.linalg.norm(y); x=U[:,0]-y*(U[:,0]@y); x/=np.linalg.norm(x); M=np.stack([x,y,np.cross(x,y)],1); q[3+3*r[f'{l} {p}']:6+3*r[f'{l} {p}']]=R.from_matrix(Wt.T@M).as_rotvec()
    return q
for i in range(a,b+1):
    S.setframe(half(cap.read()[1],'R6')); C=[conv(i)]+([prev] if prev is not None else []); best=(1e9,None,None)
    for q in C:
        S.off=S.offp.copy(); n,c=S.fit([S.rescale(q)],levels=((.25,2.,6),(.5,.9,5)))
        z,c2=S.fit([S.limbs(n,40,i)],levels=((.25,1.2,4),(.5,.9,4))); 
        if c2<c: n,c=z,c2
        if c<best[0]: best=(c,n,S.off.copy())
    prev=best[1]; res.append(np.r_[i,best[1],best[2],best[0]]); print(i,round(best[0]),'was',round(D[i][-1]),end=' | ',flush=True)
np.save(f'mv/R6_c_{a}_{b}.npy',np.array([x if x[-1]<D[int(x[0])][-1] else D[int(x[0])] for x in res])); print()
