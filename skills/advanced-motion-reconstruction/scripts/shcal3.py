from shcal2 import *; import shcal2 as S2, shadow as SH
def one(u,i,o,w):
    fy,sx,sz,dl,sh,er=u; v=mainv(Z,i); q=D[i].copy(); j,M,p=frm(Z,i); piv=p+np.array([0,REST[K],0]); right=v.R.T@np.array([1.,0,0]); O=R.from_rotvec(np.radians(dl)*right); C=piv+O.apply(v.C-piv); v2=View(v.R@O.as_matrix().T,C,v.f,v.cx,v.cy,None); q[:3]=piv+O.apply(q[:3]-piv); q[3:6]=(O*R.from_rotvec(q[3:6])).as_rotvec()
    ray=q[:3]-C; ray/=np.linalg.norm(ray); v2.C=C-ray*sh; s0=F.rig.size; s1=np.maximum(s0-2*er,.05); W,T=F.fk(q); m=model(np.array(W),np.array(T),s1,F.isHead,v2,fy,np.array([sx,.857,sz])).astype(np.float32); L=lab(F,q,v2,SB,SK,False)[0]; b=cv2.dilate((L>0).astype(np.uint8),np.ones((7,7),np.uint8))>0; w_=w*(~b)*floorok(v2,fy); m0=cv2.dilate(m,np.ones((25,25),np.uint8)); e=(cv2.GaussianBlur(m,(0,0),1.6)-o)*w_*m0; return float((e**2).sum()/max(60.,(np.minimum(o,1)*w_*m0).sum()))
N=('fy','sx','sz','dl','sh','er'); f=lambda u:np.mean([min(one(u,*x),.6) for x in IM])
def go(free,s=(.05,.38,.27,0.,0.,0.),stp=(.08,.05,.05,1.5,.3,.05)):
    s=np.array(s,float); ix=[N.index(n) for n in free]
    def g(x): u=s.copy(); u[ix]=x; return f(u)
    x0=s[ix]; o=minimize(g,x0,method='Nelder-Mead',options=dict(maxfev=40*len(ix),initial_simplex=x0+np.vstack([np.zeros(len(ix)),np.diag(np.array(stp)[ix])]))); u=s.copy(); u[ix]=o.x; print(free,'floor %.3f sun %.3f %.3f tilt %.2f shift %.2f shrink %.3f'%tuple(u),'cost',round(o.fun,4),flush=True); return u
if __name__=='__main__':
    go(['fy','sx','sz']); go(['fy','sx','sz','er']); go(['fy','sx','sz','sh']); go(['fy','sx','sz','sh','er']); go(['fy','sx','sz','dl','er'])
