import sys,numpy as np; from rig import Rig; from scipy.spatial.transform import Rotation as R
r=Rig('R15'); Q=np.load(sys.argv[1]); k=r.idx['Head']; h=3+3*k; y=[];l=[]
for i,q in enumerate(Q):
    W,T=r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()); f=-W[k][:,2]; t=-W[r.par[k]][:,2]; y.append(round(np.degrees(np.arctan2(f[0],f[2])))); l.append((i,y[-1],round(np.degrees(np.arctan2(t[0],t[2]))),round(np.degrees(np.linalg.norm(q[h:h+3])))))
print('frame,headyaw,chestyaw,neckangle'); print(l)
