"""where is the camera? The painted rings and spokes are a map. locate.py = functions; python locate.py cal KIND frames -> geometry
camera space: ray d; floor point = d*h/dy, then turned by the heading and moved by (x,z)"""
import sys; BB=sys.argv[:]; from mvcam import *; sys.argv=BB
from scipy.optimize import least_squares
from mosaic import dark
SQ=(425,560)
def points(im,v,n=2500,seed=0,horizon=None):
    m=dark(im); m[:150]=0; m[560:,:425]=0; m[330:720,470:760]=0; m[18:250,860:1280]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,1),np.uint8)); y,x=np.nonzero(m); 
    if len(x)>n: j=np.random.default_rng(seed).choice(len(x),n,replace=False); x,y=x[j],y[j]
    return x+.5,y+.5
def local(x,y,pitch,f,cx,cy):
    """floor points for camera height 1, camera looks along -z"""
    X,Y=(x-cx)/f,(y-cy)/f; c,s=np.cos(pitch),np.sin(pitch); dy=-Y*c-s; dz=-(c-Y*s)   # x right, y up, z back
    ok=dy<-.03; return np.stack([X/-dy,dz/-dy],1),ok,np.where(ok,1/np.maximum(-dy,1e-3),0)
def curve(P,G):
    """distance to the nearest painted line. G: spacing s, rings (in units of 10), spoke angle a0"""
    s,rings,a0,sq,sr=G; r=np.hypot(P[:,0],P[:,1]); d=np.abs(r[:,None]-np.array(rings)*s).min(1); a=np.arctan2(P[:,0],-P[:,1])-a0; k=np.round(a/(np.pi/4)); da=a-k*np.pi/4; ds=np.where((r>.28*s)&(r<4.2*s),np.abs(r*np.sin(da)),np.maximum(np.abs(r*np.sin(da)),np.abs(r-np.clip(r,.28*s,4.2*s)))); u=r*np.cos(da)-sr*s; w=r*np.sin(da); dq=np.hypot(np.maximum(np.abs(u)-sq*s,0),np.maximum(np.abs(w)-sq*s,0)); return np.minimum(np.minimum(d,ds),dq)
def world(L,h,psi,x,z): c,s=np.cos(psi),np.sin(psi); P=L*h; return np.stack([c*P[:,0]+s*P[:,1]+x,-s*P[:,0]+c*P[:,1]+z],1)
P0=np.radians(11.69194861401992); F0_=514.15
G0=[10.,[1,2,3,4],0.,.22,4.46]
def resid(u,L,wt,G,pr=None,sg=None):
    P=world(L,u[0],u[1],u[2],u[3]); d=curve(P,G)*wt; r=np.sqrt(1-np.exp(-.5*(d/2.)**2))*2.   # pixels, bounded
    return r if pr is None else np.r_[r,(u-pr)/sg*np.sqrt(len(r))*.02]
def weight(L,h,f=F0_): D=np.hypot(L[:,0],L[:,1])*h; return f*h/np.maximum(D*D+h*h,1.)   # pixels per stud (along the view, the worst direction)
def solve(im,v,u0,G=G0,pitch=P0,f=F0_,pr=None,sg=None,n=2500):
    x,y=points(im,v,n); L,ok,_=local(x,y,pitch,f,640.,360.); L=L[ok]; w=weight(L,u0[0]); o=least_squares(resid,u0,args=(L,w,G,pr,sg),x_scale=[.3,.02,.5,.5],max_nfev=60); return o.x,float(np.mean(resid(o.x,L,w,G)**2)),L,w
if __name__=='__main__' and BB[1:2]==['cal']:
    k=BB[2]; Z=loadz(k); FR=eval(BB[3]); f0=int(Z['fr'][0]); C0=mainv(Z,0).C-np.r_[Z['pos'][0][0],0,Z['pos'][0][1]]
    for i,im in frames(k,FR):
        j=i-f0; psi=Z['psi'][j]; M=R.from_euler('y',psi).as_matrix(); c=M@C0; u0=np.array([7.1-Z['fy'][j],psi,c[0]+Z['pos'][j][0],c[2]+Z['pos'][j][1]]); best=None
        for dx in(-1.5,0,1.5):
            for dz in(-1.5,0,1.5): q=solve(im,None,u0+[0,0,dx,dz]); best=q if best is None or q[1]<best[1] else best
        u,e,L,w=best; P=world(L,*u); r=np.hypot(P[:,0],P[:,1]); print(i,'h %.3f psi %.2f (%.2f) cam %.2f %.2f'%(u[0],np.degrees(u[1]),np.degrees(psi),u[2],u[3]),'HRP',(u[2:]-(R.from_euler('y',u[1]).as_matrix()@C0)[[0,2]]).round(2),'old',Z['pos'][j].round(2),'err px2 %.3f'%e,'n',len(r)); 
        if i==FR[0]: H_,ed=np.histogram(r,np.arange(0,70,.5)); print([(round(ed[t],1),int(H_[t])) for t in range(len(H_)) if H_[t]>25])
