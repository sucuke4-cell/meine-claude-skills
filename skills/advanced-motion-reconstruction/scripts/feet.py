import sys,numpy as np; from rig import Rig; from scipy.spatial.transform import Rotation as R
import render as rd
r=Rig('R15')
def foot(Q):
    o={}
    for s in('Left','Right'):
        k=r.idx[s+'Foot']; P=[]
        for q in Q: W,T=r.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()); P.append((rd.C.reshape(-1,3)*r.size[k])@W[k].T+T[k])
        o[s]=np.array(P)
    return o
if __name__=='__main__':
    Q=np.load(sys.argv[1]); f=foot(Q)
    for s in f: low=f[s][...,1].min(1); print(s,(low*100).round().astype(int).tolist())
    for s in f: c=f[s].mean(1); print(s,'xz speed*100',(np.linalg.norm(np.diff(c[:,[0,2]],axis=0),axis=1)*100).round().astype(int).tolist())
