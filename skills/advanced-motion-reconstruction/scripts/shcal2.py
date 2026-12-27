"""common calibration with the shadows: floor height, sun direction (world), tilt of the camera about the body, shift along the ray, focal length stays 70 degrees"""
from shadow import *; import sys
K=A[1]; r=np.load(A[2]); st=int(A[3]); Z=loadz(K); F=FT[K]; D=dict(zip(r['fr'].tolist(),r['Q'])); FR=[i for i in D if i%st==0]
IM=[(i,*observed(im)) for i,im in frames(K,FR)]
def one(u,i,o,w):
    fy,sx,sz,dl,sh=u; v=mainv(Z,i); q=D[i].copy(); j,M,p=frm(Z,i); piv=p+np.array([0,REST[K],0]); right=v.R.T@np.array([1.,0,0]); O=R.from_rotvec(np.radians(dl)*right); C=piv+O.apply(v.C-piv); v2=View(v.R@O.as_matrix().T,C,v.f,v.cx,v.cy,None); q[:3]=piv+O.apply(q[:3]-piv); q[3:6]=(O*R.from_rotvec(q[3:6])).as_rotvec()
    ray=q[:3]-C; ray/=np.linalg.norm(ray); v2.C=C-ray*sh; return score(F,q,v2,o,w,fy,np.array([sx,.857,sz]))[0]
f=lambda u:np.mean([min(one(u,*x),.6) for x in IM])
def go(free,s=(.05,.406,.29,0.,0.),stp=(.08,.05,.05,1.5,.3)):
    s=np.array(s,float); ix=[('fy','sx','sz','dl','sh').index(n) for n in free]
    def g(x): u=s.copy(); u[ix]=x; return f(u)
    x0=s[ix]; o=minimize(g,x0,method='Nelder-Mead',options=dict(maxfev=45*len(ix),initial_simplex=x0+np.vstack([np.zeros(len(ix)),np.diag(np.array(stp)[ix])]))); u=s.copy(); u[ix]=o.x; print(free,'floor %.3f sun %.3f %.3f tilt %.2f shift %.2f'%tuple(u),'cost',round(o.fun,4),flush=True); return u
if __name__=='__main__':
    go(['fy','sx','sz']); go(['fy','sx','sz','dl']); go(['fy','sx','sz','dl','sh'])
