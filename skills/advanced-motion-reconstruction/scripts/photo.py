"""exact place of the HRP by comparing both original pictures with the rendered empty place (needs world3d). params: turn, x, z, height, turn of the small camera.
python photo.py KIND a b out.npy [back] ; runs from a to b (or back from b to a), every frame starts from its neighbour"""
import sys,os; B_=sys.argv[:]; os.environ['FULL']='mv/pre_%s.npz'; sys.argv=['x']; import fullvid as FV; from fullvid import *; from mvcam import frames; from scipy.optimize import minimize
K=B_[1]; MW,MH=320,180; IW,IH=202,114
def hp(I,s): return I-cv2.GaussianBlur(I,(0,0),s)
def ncc(a,b,m):
    s=0
    for c in range(3): x,y=a[...,c][m],b[...,c][m]; x=x-x.mean(); y=y-y.mean(); s+=float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum()+1e-9))/3
    return s
MM=np.ones((MH,MW),bool); MM[int(565/4):,:int(415/4)]=False; MM[:int(260/4),int(855/4):]=False; MM[:22,:40]=False
class Pic:
    def __init__(s,Z,i,im):
        s.i=i; s.Z=Z; j=int(i-Z['fr'][0]); s.j=j; s.g=cv2.resize(im,(MW,MH),interpolation=cv2.INTER_AREA).astype(np.float32)/255; s.gi=cv2.resize(im[18:246,868:1272],(IW,IH),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        F=FT[K]; W,T=F.fk(Z['G'][j]); h=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); s.P=(np.einsum('kij,kpj->kpi',np.array(W),h[None]*F.rig.size[:,None])+np.array(T)[:,None])
        x0,z0,y0=Z['ref']; s.vm=type(CAMV)(CAMV.R,np.array([-x0,-y0,-z0]),CAMV.f,CAMV.cx,CAMV.cy,None); s.mm=MM&s.hull(s.vm,(MW,MH),.25)
        if not hasattr(Pic,'S'): Pic.S=dress(Scene([(F,None)])); Pic.S.size=Pic.S.size*0+.001
    def hull(s,v,wh,k,ox=0,oy=0):
        m=np.ones((wh[1],wh[0]),np.uint8)
        for P in s.P: q=(P-v.C)@v.R.T; u=np.stack([(v.f*q[:,0]/q[:,2]+v.cx-ox)*k,(v.f*q[:,1]/q[:,2]+v.cy-oy)*k],1); cv2.fillConvexPoly(m,cv2.convexHull(u.astype(np.float32)).astype(np.int32),0)
        return cv2.erode(m,np.ones((9,9),np.uint8),borderValue=1).astype(bool)
    def ren(s,v,wh,psi,x,z,h,small):
        M=R.from_euler('y',psi).as_matrix(); p=np.array([x,0,z]); w=type(v)(v.R@M.T,M@v.C+p,v.f,v.cx,v.cy,None); S=Pic.S; S.fl,S.bg,S.fgr=(FL2,BG2,FG2) if small else (FL,BG,FG1); q=s.Z['Gw'][s.j].copy(); q[:3]=w.C-(w.R.T@np.array([0,0,1.]))*30; s.Z['fy'][s.j]=-h
        a=S.frame([q],w,wh,1,-h,4.,(0,0),True,boxes(s.Z,s.j,w,wh,KS[K]),KS[K]); return a,S.z<1e8
    def score(s,u,part=False):
        """u: psi, x, z, h, small yaw in degrees"""
        a,m=s.ren(s.vm,(MW,MH),*u[:4],False); m=m&s.mm; c1=ncc(hp(s.g,6),hp(cv2.GaussianBlur(a,(0,0),.5),6),m)+.7*ncc(s.g,a,m)
        iv=smallcam(K,s.i,u[4]-CPATH[0 if K=='R6' else 1][int(s.i)]); g=720/228; v=type(iv)(iv.R,iv.C,iv.f*g,640+(iv.cx-868-202)*g,(iv.cy-18)*g,None); ok=s.hull(iv,(IW,IH),.5,868,18); b,n=s.ren(v,(IW,IH),*u[:4],True); n=n&ok; c2=ncc(hp(s.gi,6),hp(cv2.GaussianBlur(b,(0,0),.5),6),n)+.7*ncc(s.gi,b,n); return (c1,c2) if part else c1+c2
    def fit(s,u0,st=(.02,.4,.4,.12,1.2),n=140):
        S_=np.array(st); u0=np.array(u0,float); o=minimize(lambda x:-s.score(u0+x*S_),np.zeros(5),method='Nelder-Mead',options=dict(maxfev=n,xatol=.01,fatol=2e-4,initial_simplex=np.vstack([np.zeros(5),np.eye(5)]))); return u0+o.x*S_,-o.fun
def start(Z,i): j=int(i-Z['fr'][0]); return np.array([Z['psi'][j],*Z['pos'][j],-Z['fy'][j],CPATH[0 if K=='R6' else 1][int(i)]])
if __name__=='__main__':
    Z=FV.loadz(K); 
    if B_[2]=='test':
        for i,im in frames(K,eval(B_[3])):
            P=Pic(Z,i,im); u=start(Z,i); d=np.random.default_rng(i).normal(0,1,5)*np.array([.02,.4,.4,.1,1.]); v,c=P.fit(u+d); print(i,'path',(u*[57.3,1,1,1,1]).round(2),'score',np.round(P.score(u,True),3),'| from a disturbed start back to: difference',((v-u)*[57.3,1,1,1,1]).round(2),'score',np.round(P.score(v,True),3),flush=True)
        sys.exit()
    a,b,out=int(B_[2]),int(B_[3]),B_[4]; bk=len(B_)>5; L=list(frames(K,range(a,b+1))); L=L[::-1] if bk else L; O=[]; u=None
    for n,(i,im) in enumerate(L):
        im=im; P=Pic(Z,i,im); 
        if u is None: g=start(Z,i)
        else:
            g=u if len(O)<2 else u+.8*(np.array(O[-1][1:6])-np.array(O[-2][1:6])); g=max([g,u,start(Z,i)],key=P.score)
        u,c=P.fit(g,n=170 if n else 260); O.append([i,*u,*P.score(u,True)])
        if n%20==0: np.save(out,np.array(O)); print(K,i,(u*[57.3,1,1,1,1]).round(2),np.round(O[-1][6:],3),flush=True)
    np.save(out,np.array(sorted(O)))
