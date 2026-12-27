"""raw per-frame poses -> smooth curves: outlier-robust local quadratic regression in joint space (keeps fast snaps), hinge projection, foot locks"""
import numpy as np
from scipy.spatial.transform import Rotation as R
def smooth(Q,cost,n,sig=1.15,half=4,rob=.12):
    """Q (T,3+3n) consecutive frames"""
    T=len(Q); med=np.array([np.median(cost[max(0,i-8):i+9]) for i in range(T)]); conf=np.clip(med/np.maximum(cost,1),.05,1.2)**2; O=Q.copy(); rj=R.from_rotvec(Q[:,3:3+3*n].reshape(-1,3)).as_quat().reshape(T,n,4)
    def reg(y,w,t):
        A=np.stack([np.ones_like(t),t,t*t],1); 
        for _ in range(6):
            G=(A*w[:,None]).T@A+np.diag([1e-9,1e-6,2e-3]); b=np.linalg.solve(G,(A*w[:,None]).T@y); e=np.linalg.norm(y-A@b,axis=1); w2=w/(1+(e/rob)**2); w=.5*w+.5*w2
        return b[0]
    for i in range(T):
        k=np.arange(max(0,i-half),min(T,i+half+1)); t=(k-i).astype(float); w=np.exp(-.5*(t/sig)**2)*conf[k]
        O[i,:3]=reg(Q[k,:3],w.copy(),t)
        for j in range(n):
            c=R.from_quat(rj[i,j]); 
            for _ in range(2): rel=(c.inv()*R.from_quat(rj[k,j])).as_rotvec(); c=c*R.from_rotvec(reg(rel,w.copy(),t))
            O[i,3+3*j:6+3*j]=c.as_rotvec()
    return O
def outliers(Q,cost,n,thr=.45):
    """frames whose joints jump away and back"""
    T=len(Q); bad=np.zeros((T,n)); r=lambda i,j:R.from_rotvec(Q[i,3+3*j:6+3*j])
    for i in range(1,T-1):
        for j in range(n):
            a=(r(i-1,j).inv()*r(i,j)).magnitude(); b=(r(i,j).inv()*r(i+1,j)).magnitude(); c=(r(i-1,j).inv()*r(i+1,j)).magnitude(); bad[i,j]=min(a,b)-c*.5
    return bad
