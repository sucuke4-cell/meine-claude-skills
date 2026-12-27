"""camera shake of the kick video: camera pose per frame from floor grid lines + horizon against the calm frame 5 (6 DoF, robust)"""
import sys,cv2,numpy as np,multiprocessing as mp; from fit import kick_views; from scipy.spatial.transform import Rotation as R; from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
cv2.setNumThreads(1); V=kick_views(); REF=5
def gray(i,j): return cv2.cvtColor(cv2.imread(f'frames/k/{i+244*j:04d}.png'),cv2.COLOR_BGR2GRAY).astype(np.float32)
def hp(g,s): return cv2.GaussianBlur(g,(0,0),s)-cv2.GaussianBlur(g,(0,0),12)
def points(j):
    g=hp(gray(REF,j),1.); v=V[j]; gx=cv2.Sobel(g,3,1,0)
    gy=cv2.Sobel(g,3,0,1); m=np.hypot(gx,gy); ys,xs=np.where(m>18); k=(abs(xs-(560 if j==0 else 560))>200)&(ys>8)&(ys<712)&(xs>8)&(xs<1272); ys,xs=ys[k],xs[k]
    rng=np.random.default_rng(0); p=rng.permutation(len(xs))[:9000]; ys,xs=ys[p],xs[p]
    d=np.stack([(xs-v.cx)/v.f,(ys-v.cy)/v.f,np.ones(len(xs))],1)@v.R; t=-v.C[1]/np.where(d[:,1]<-1e-3,d[:,1],-1e-3); t=np.where(d[:,1]<-.012,t,400.); t=np.minimum(t,400.)
    return v.C+d*t[:,None],xs,ys
def cam(v,x): return R.from_rotvec(x[:3]).as_matrix()@v.R,v.C+x[3:6]
def pr(v,x,P): Rc,C=cam(v,x); c=(P-C)@Rc.T; return v.f*c[:,0]/c[:,2]+v.cx,v.f*c[:,1]/c[:,2]+v.cy
def job(a):
    i,j=a; v=V[j]; P,xs,ys=points(j); A0,B0=gray(REF,j),gray(i,j); best=None
    # coarse: pure rotation search on blurred images
    for s,tr in((4.,14.),(2.,12.),(1.,10.)):
        A=hp(A0,s); B=hp(B0,s); a=A[ys,xs]
        def res(x): u,w=pr(v,x,P); return map_coordinates(B,[w,u],order=1,mode='nearest')-a
        cost=lambda x:np.minimum(res(x)**2,tr**2).mean()
        if best is None:
            c=[(cost(np.r_[p/v.f,y/v.f,0,0,0,0]),p,y) for p in range(-24,25,3) for y in range(-24,25,3)]; c.sort(); best=np.r_[c[0][1]/v.f,c[0][2]/v.f,0,0,0,0]
        S=np.r_[1,1,1,20,20,20]/v.f*1.
        f=lambda z:np.r_[np.sqrt(np.minimum(res(z*S)**2,tr**2)+1e-6)*.1, .15*z[3:],.02*z[:3]]
        o=least_squares(f,best/S,diff_step=.02,x_scale=1.,max_nfev=25); z=o.x*S
        rng=np.random.default_rng(i)
        c0=cost(z)
        for q in range(160): 
            y=z+rng.normal(0,1,6)*S*(1.2 if s>2 else .5)*(.97**q); c1=cost(y)+1e-4*0
            if c1<c0: z,c0=y,c1
        best=z
    inl=np.mean(np.abs(res(best))<6)
    return i,j,best,c0,inl
if __name__=='__main__':
    with mp.Pool(4) as p: o=p.map(job,[(i,j) for i in range(244) for j in(0,1)],4)
    S=np.zeros((244,2,8))
    for i,j,x,c,n in o: S[i,j]=np.r_[x,c,n]
    np.save('fit/shake.npy',S)
    for i in list(range(8,46,4))+list(range(36,46))+list(range(62,74,2))+list(range(100,124,2))+list(range(150,186)):
        print(i,*[f'v{j} px '+str((S[i,j,:3]*989).round(1).tolist())+' m '+str(S[i,j,3:6].round(3).tolist())+f' in {S[i,j,7]:.2f}' for j in(0,1)])
