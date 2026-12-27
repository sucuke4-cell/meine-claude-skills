"""small camera path, fast: python mvcam.py KIND out.npy [step]  -> [frame, 6] yaw,pitch,dist,dy (offsets to fit/insetcam.npy), cost, cost with the old constant camera. Coarse yaw scan + Nelder-Mead on a two-sided colour chamfer distance."""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; A=sys.argv; sys.argv=["x"]
from solver import *; from mvclean import CAMV,FT,TL; from mvfull import toworld; from scipy.optimize import minimize; import multiprocessing as mp
X0=np.load('fit/insetcam.npy'); IBX=(868,18,404,228); REST={'R6':3.,'R15':2.9}; CL=(1,2,3,4,5,6)
def loadz(k,f=None):
    """the solver works in the coordinates of the first build; the real floor lies fit/fy0_KIND higher there"""
    z=np.load(f or (f'fit/Zsolve_{k}.npz' if os.path.exists(f'fit/Zsolve_{k}.npz') else f'mv/full_{k}.npz')); z={n:z[n] for n in z.files}; z['Gw']=toworld(z['G'],z['psi'],z['pos']); return z
def frm(z,i): j=int(i-z['fr'][0]); return j,R.from_euler('y',z['psi'][j]).as_matrix(),np.array([z['pos'][j][0],0,z['pos'][j][1]])
def mainv(z,i): j,M,p=frm(z,i); x0,z0,y0=z['ref']; return View(CAMV.R@M.T,M@np.array([-x0,-y0,-z0])+p,CAMV.f,CAMV.cx+.4,CAMV.cy,None)
SWC={}   # small camera calibrated on the floor of the world (smallworld.py): yaw,pitch,x,y over the floor,z,f in the HRP frame
def worldcam(k,f0=.11): u=np.load(f'fit/smallw_{k}.npy'); SWC[k]=(u,f0)
import smallpar
def smallw(z,k,i,du):
    if k not in smallpar.SFIX: return smallw0(z,k,i,du)
    u,f0=SWC[k]; j,M,p=frm(z,i); Rw,C,fo=smallpar.small(k,np.degrees(u[0])+du[0]); return View(np.diag([1,-1,-1])@Rw.T@M.T,M@(C+[0,f0,0])+p,fo,1070.4,131.75,None)
def smallw0(z,k,i,du):
    """du: yaw (degrees) about the figure"""
    u,f0=SWC[k]; j,M,p=frm(z,i); a=np.radians(du[0]); Ry=R.from_euler('y',a); Rw=(Ry*R.from_euler('y',u[0])*R.from_euler('x',-u[1])).as_matrix(); C=Ry.apply([u[2],u[3]+f0,u[4]]); return View(np.diag([1,-1,-1])@Rw.T@M.T,M@C+p,u[5],1070.,132.,None)
def smallv(z,k,i,u,X=X0):
    """view in full frame pixels (1280x720 half); u = yaw,pitch,dist,dy offsets"""
    if k in SWC: return smallw(z,k,i,[u[0]+2.2])
    j,M,p=frm(z,i); yaw=np.radians(X[0]+u[0]); pit=np.radians(X[1]+u[1]); dist=X[2]+u[2]; Rw=(R.from_euler('y',yaw)*R.from_euler('x',-pit)).as_matrix(); fw=R.from_euler('y',yaw).apply([0,0,-1]); C=np.array([0,REST[k]+X[3]+u[3],0.])-fw*dist
    v=View(np.diag([1,-1,-1])@Rw.T@M.T,M@C+p,X[4],868+X[5],18+X[6],None); return v
def sunlit(g_,c):
    """small view: faces in full sun are pale (salmon instead of red, pale green), undersides are neutral grey: without them a raised arm or a bent leg is invisible to the fit"""
    a=g_.astype(np.int16); b,g,r=a[...,0],a[...,1],a[...,2]; c=c.copy(); c[c>5]=0; mx=a.max(-1); mn=a.min(-1); near=cv2.dilate(np.isin(c,(1,2,3,4,5)).astype(np.uint8),np.ones((41,41),np.uint8))>0
    c[(c==0)&near&(r>222)&(g>84)&(g<150)&(b>=g-13)&(r-g>95)]=1; c[(c==0)&near&(g>165)&(g-r>55)&(g-b>55)]=2; c[(c==0)&near&(mn>132)&(mx-mn<22)&(b-r<14)&(r-b<17)]=6; return c
def obsl(img,box,ins,k=1.):
    x0,y0,w,h=box; g_=cv2.GaussianBlur(img[y0:y0+h,x0:x0+w],(3,3),0); c=classify2(g_,ins); c=sunlit(g_,c) if ins else np.where(c>5,0,c).astype(c.dtype)
    if k!=1.: c=c[::int(1/k),::int(1/k)]
    return c
def clean(c,ins):
    """drop orange/navy props: thin long bars, far blobs"""
    m=(c>0).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); c=c*m; return c
def dts(L): return np.stack([np.minimum(cv2.distanceTransform((L!=c).astype(np.uint8),cv2.DIST_L2,3),14.) for c in CL])
def lab(F,q,v,box,k,blank):
    W,T=F.fk(q); L=rd.raster(W,T,F.rig.size,F.blank if blank else F.tex,F.isHead,F.noseC,F.noseS,*scaled(v,box,k),rd.C,rd.FCOL); return L[0],L[1]
def chamfer(L,Lo,Do,pad=31):
    near=cv2.dilate((L>0).astype(np.uint8),np.ones((pad,pad),np.uint8))>0; Dl=dts(L); a=0.;n=1.
    for j,c in enumerate(CL):
        w=.7 if c==6 else 1.; m=L==c; a+=w*Do[j][m].sum(); n+=w*m.sum(); m=(Lo==c)&near; a+=w*Dl[j][m].sum(); n+=w*m.sum()
    return a/n
class Fit(Fitter):
    def __init__(s,k): super().__init__(k); s.blank=np.zeros_like(s.tex)
def job(a):
    i,img=a; Lo=clean(obsl(img,IBX,True),True); Do=dts(Lo); q=Z['Gw'][int(i-Z['fr'][0])]
    f=lambda u:chamfer(lab(F,q,smallv(Z,K,i,u),IBX,1.,True)[0],Lo,Do)+.002*(u[1]**2+(u[2]*2)**2+(u[3]*4)**2)
    ys=np.arange(-100,101,12.) if 3480<i<4530 else np.arange(-36,49,12.); c=[f((y,0,0,0)) for y in ys]; t=np.argsort(c)[:2]; best=None
    for j in t:
        s=np.array([ys[j],0,0,0]); o=minimize(f,s,method='Nelder-Mead',options=dict(maxfev=90,xatol=.05,fatol=.004,initial_simplex=s+np.vstack([np.zeros(4),np.diag([7.,2.,.7,.3])])))
        if best is None or o.fun<best.fun: best=o
    return i,np.r_[best.x,best.fun,f(np.zeros(4))]
def frames(K,fr):
    cap=cv2.VideoCapture('ref/moveset.mp4'); want=set(fr); 
    for i in range(max(fr)+1):
        if i<min(fr): cap.grab(); continue
        cap.grab()
        if i in want: f=cap.retrieve()[1]; yield i,(f[:720] if K=='R6' else f[720:]).copy()
if __name__=='__main__':
    K=A[1]; Z=loadz(K,A[4] if len(A)>4 else None); F=Fit(K); st=int(A[3]) if len(A)>3 else 2; fr=[int(x) for x in Z['fr'] if x%st==0]; O=np.full((5687,6),np.nan)
    with mp.get_context('fork').Pool(4) as p:
        for i,u in p.imap(job,frames(K,fr),4): O[i]=u
    np.save(A[2],O); m=np.isfinite(O[:,0]); print(K,'cost old camera %.2f -> own camera path %.2f (median)'%tuple(np.nanmedian(O[:,[5,4]],0)),'p90 %.2f -> %.2f'%tuple(np.nanpercentile(O[:,[5,4]],90,axis=0)))
