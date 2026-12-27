"""temporal check: largest frame-to-frame rotation step and largest change of step (jerkiness) per part, world space"""
import sys,numpy as np; from rig import Rig; from scipy.spatial.transform import Rotation as R
r=Rig('R15'); Q=np.load(sys.argv[1]); W=[];T=[]
for q in Q: w,t=r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()); W.append(w); T.append(t)
W=np.array(W);T=np.array(T); n=len(Q)
v=np.array([[R.from_matrix(W[i+1,k]@W[i,k].T).as_rotvec() for k in range(W.shape[1])] for i in range(n-1)])*57.3
a=np.linalg.norm(np.diff(v,axis=0),axis=2); pa=np.linalg.norm(np.diff(T,2,axis=0),axis=2)
L=[k for k in r.idx]; o=sorted([(a[i,k],i+1,k) for i in range(n-2) for k in range(a.shape[1])],reverse=True)[:22]
nm={v:k for k,v in r.idx.items()}
print('spin change',[(i,nm[k],round(x)) for x,i,k in o]); o=sorted([(pa[i,k],i+1,k) for i in range(n-2) for k in range(a.shape[1])],reverse=True)[:22]; print('pos accel',[(i,nm[k],round(x,2)) for x,i,k in o])
