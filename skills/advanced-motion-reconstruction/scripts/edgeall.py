"""refine all 244 frames of Kick-Kick-Slam with edgefit, keep the information matrix of every frame for the time smoothing (edgesmooth.py)"""
import os; os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
from edgefit import *; import multiprocessing as mp
from scipy.spatial.transform import Rotation as R, Slerp
def start():
    Q=np.load('fit/Khead.npy').copy(); A={int(x[0]):x[1:49] for x in np.load('fit/arc.npy')}; P={int(x[0]):x[1:49] for x in np.load('fit/pts.npy')}
    for i in(154,155): Q[i]=A[i]
    for i in P: Q[i]=P[i]
    for i in range(156,181):
        if i not in P:
            a=max(k for k in P if k<i); b=min(k for k in P if k>i); t=(i-a)/(b-a); Q[i,:3]=P[a][:3]*(1-t)+P[b][:3]*t; da=(R.from_rotvec(P[a][3:].reshape(-1,3)).inv()*R.from_rotvec(P[b][3:].reshape(-1,3))).as_rotvec(); Q[i,3:]=(R.from_rotvec(P[a][3:].reshape(-1,3))*R.from_rotvec(da*t)).as_rotvec().ravel()
    return Q
def travel():
    """smooth forward path of the camera = path of the HumanoidRootPart (the game camera follows it); the rest is camera shake"""
    from scipy.ndimage import median_filter,gaussian_filter1d
    S=np.load('fit/camtrack.npy'); z=S[:,:,2]; w=S[:,:,3]; m=(z*w).sum(1)/w.sum(1); return gaussian_filter1d(median_filter(m,9,mode='nearest'),3.,mode='nearest')
def cams():
    S=np.load('fit/camtrack.npy'); t=travel(); C=np.zeros((244,2,3))
    for j in(0,1): o=S[:,j,:3].copy(); o[:,2]-=t; C[:,j]=o@V[j].R.T
    return C, np.linalg.norm(C,axis=2)>.02
pw=np.r_[np.full(3,60.),np.full(45,25.)]; pw[3+3*r.idx['Head']:6+3*r.idx['Head']]=250
def info(q,imgs,cam,views=(0,1)):
    A=np.zeros((48,48)); n=[]
    for j,(e,s) in zip(views,residuals(q,imgs,cam,5,views)):
        ok=~np.isnan(s); J,_=jac(e); J=J[ok]/2; y=s[ok]/2; w=1/(1+(y/1.2)**2)**2*.12; A+=J.T@(J*w[:,None]); n.append(ok.sum())
    return A,n
def one(a):
    i,q0,q,cam,free,pw_,it=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; b=score(q0,imgs,cam); q,c=solve(q,imgs,cam,2000. if free else None,q0,pw_,it); A,n=info(q,imgs,c); return i,q,c,A,b,score(q,imgs,c)
def run(Q0,Q,C,free,pw_,it,fr=range(244),n=4):
    Q=Q.copy(); C=C.copy(); A=np.zeros((244,48,48)); B=np.zeros((244,2,6))
    with mp.Pool(n) as p:
        for k,(i,q,c,a,b,s) in enumerate(p.imap_unordered(one,[(i,Q0[i],Q[i],C[i],free[i].any(),pw_,it) for i in fr],1)): Q[i]=q;C[i]=c;A[i]=a;B[i,0]=b;B[i,1]=s; k%40==0 and print(k,i,b,s,flush=True)
    return Q,C,A,B
if __name__=='__main__':
    Q0=start(); np.save('fit/E0.npy',Q0); C,fr=cams(); Q,C,A,B=run(Q0,Q0,C,fr,pw,((14,4),(8,4),(5,6))); np.savez('fit/E1.npz',Q=Q,C=C,A=A,B=B)
    print('px median before',np.median(B[:,0,[0,3]]).round(2),'after',np.median(B[:,1,[0,3]]).round(2),'p90 before',np.median(B[:,0,[1,4]]).round(2),'after',np.median(B[:,1,[1,4]]).round(2))
