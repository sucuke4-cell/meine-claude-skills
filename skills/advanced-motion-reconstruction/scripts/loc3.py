"""camera path on the map (10-stud joints, rings 10/20/30/40, spokes, boards). python loc3.py KIND a b out.npy start(h,psi_deg,x,z)|auto:file.npy [-1 = backwards]
rows: frame, h, psi, camx, camz, error px, share of joints found, n points"""
import sys; FF=sys.argv[:]; from loctrack import *; from tiles import thin
from mosaic import dark
EW=.7; H0=7.15; PT,FC=P0,F0_; GG=[10.,[1,2,3,4],0.,.22,4.48]
MASK=np.ones((720,1280),np.uint8); MASK[:200]=0; MASK[555:,:430]=0; MASK[325:725,465:765]=0; MASK[15:252,860:1280]=0
def dist(P):
    g=np.minimum(np.abs(P[:,0]-10*np.round(P[:,0]/10)),np.abs(P[:,1]-10*np.round(P[:,1]/10))); return np.minimum(g,curve(P,GG))
SQ=149.   # the floor is a square of about +-149 studs (measured: 148-150)
def edge(im):
    """first floor pixel under the green field per column (far edge of the floor)"""
    b,g,r=[im[...,j].astype(int) for j in range(3)]; fl=(r>165)&(g>160)&(b>145)&(r-b<45)&(abs(r-g)<16); o=[]
    for x in range(14,1266,8):
        if 858<x<1282: lo=258
        ys=np.nonzero(fl[256:480,x])[0]
        if len(ys):
            y=ys[0]+256
            if fl[y:y+6,x].all() and (g[y-8:y-4,x]>r[y-8:y-4,x]+20).all() and (g[y-8:y-4,x]>b[y-8:y-4,x]+5).all(): o.append((x+.5,y-2.88))
    return np.array(o).reshape(-1,2)
def edist(P): a=np.abs(P); q=a-SQ; return np.where((q<0).all(1),np.minimum(-q[:,0],-q[:,1]),np.hypot(np.maximum(q[:,0],0),np.maximum(q[:,1],0)))   # distance to the border
RP=np.concatenate([np.stack([10*r_*np.cos(t),10*r_*np.sin(t)],1) for r_ in GG[1] for t in [np.arange(0,2*np.pi,.6/(10*r_))]]+[np.stack([t*np.cos(j*np.pi/4),t*np.sin(j*np.pi/4)],1) for j in range(8) for t in [np.arange(2.9,42,.6)]])
class Obs:
    def __init__(s,im,n=1400,seed=0,far=6.):
        t=thin(im); m=((t>8)&(MASK>0)).astype(np.uint8); nb,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); keep=np.zeros(nb,np.uint8); keep[1:]=(np.maximum(st[1:,2],st[1:,3])>14); m=keep[l]; s.m=m; y,x=np.nonzero(m); s.k=len(x)
        L,ok,_=local(x+.5,y+.5,PT,FC,640.,360.); ok&=np.hypot(*L.T)<far; L=L[ok]; v=t[y[ok],x[ok]]
        if len(L)>n: j=np.random.default_rng(seed).choice(len(L),n,replace=False); L=L[j]; v=v[j]
        s.L=L; s.ok=len(L)>80; s.D=cv2.distanceTransform(1-m,cv2.DIST_L2,3); s.far=far; e=edge(im); s.E=np.zeros((0,2))
        if len(e)>12: E_,ok,_=local(e[:,0],e[:,1],PT,FC,640.,360.); s.E=E_[ok]
    def grid(s,u,R_=None):
        """points on the joints around the camera"""
        R_=min(38.,s.far*u[0]); t=np.arange(-R_,R_+.1,.6); a=[]
        for c in(0,1):
            q=np.arange(np.ceil((u[2+c]-R_)/10),np.floor((u[2+c]+R_)/10)+1)*10; A,B=np.meshgrid(q,np.round(u[3-c]/.6)*.6+t); a.append(np.stack([A.ravel(),B.ravel()] if c==0 else [B.ravel(),A.ravel()],1))
        P=np.concatenate(a); Q_=RP[np.hypot(RP[:,0]-u[2],RP[:,1]-u[3])<max(R_,60.)]; return np.concatenate([P[(np.abs(P)<SQ).all(1)],Q_])
    def pix(s,u,P): c,q=np.cos(u[1]),np.sin(u[1]); d=P-[u[2],u[3]]; X=c*d[:,0]-q*d[:,1]; Z=q*d[:,0]+c*d[:,1]; ca,sa=np.cos(PT),np.sin(PT); dep=-Z*ca+u[0]*sa; up=-u[0]*ca-Z*sa; ok=(dep>1.5)&(np.hypot(X,Z)<s.far*u[0]); dd=np.where(ok,dep,1.); return 640+FC*X/dd,360-FC*up/dd,ok
    def rev(s,u,P):
        x,y,ok=s.pix(u,P); ok=ok&(x>1)&(x<1278)&(y>1)&(y<718); xi=np.clip(x,0,1278); yi=np.clip(y,0,718); ix,iy=xi.astype(int),yi.astype(int); vis=ok&(MASK[iy,ix]>0); fx,fy=xi-ix,yi-iy; D=s.D; v=(D[iy,ix]*(1-fx)+D[iy,ix+1]*fx)*(1-fy)+(D[iy+1,ix]*(1-fx)+D[iy+1,ix+1]*fx)*fy; return v,vis
    def res(s,u,P,sc=2.,pr=None,sg=None):
        r=[]; w=weight(s.L,max(u[0],3.),FC); d=dist(world(s.L,*u))*w; r.append(np.sqrt(1-np.exp(-.5*(d/sc)**2))/np.sqrt(len(d))); v,vis=s.rev(u,P); r.append(np.where(vis,np.sqrt(1-np.exp(-.5*(v/sc)**2)),0)/np.sqrt(max(vis.sum(),60)))
        if len(s.E): q=weight(s.E,max(u[0],3.),FC)*edist(world(s.E,*u)); r.append(EW*np.sqrt(1-np.exp(-.5*(q/(1.5*sc))**2))/np.sqrt(max(len(q),60)))
        if pr is not None: r.append((u-pr)/sg*.04)
        return np.concatenate(r)
    def cost(s,u): r=s.res(u,s.grid(u)); return float((r**2).sum())   # 0 perfect .. 2 nothing fits
    def refine(s,u0,sg=None,scs=(5.,2.),lo=6.9):
        u=np.array(u0,float)
        for sc in scs: P=s.grid(u); u=least_squares(lambda x:s.res(x,P,sc,None if sg is None else u0,sg),u,x_scale=[.3,.02,.5,.5],diff_step=1e-4,max_nfev=25,bounds=([lo,-99,-200,-200],[60,99,200,200])).x
        v,vis=s.rev(u,s.grid(u)); return u,s.cost(u),float((v[vis]<2.5).mean()) if vis.sum()>30 else 0.
def one(a): k,i,im,u0,sg=a; o=Obs(im); return (u0,2.,0.,0) if not o.ok else (*o.refine(u0,sg),len(o.L))
def path(k,Z,C0,a,b,u,step=1,verbose=True,save=None):
    f0=int(Z['fr'][0]); air,cl=Z['air'],Z['climb']; O=[]; pr=None; IMS=list(range(a,b+1)); buf={}
    def seq():
        if step>0: yield from frames(k,IMS)
        else:
            for e in range(b,a-1,-48): yield from reversed([(i,im.copy()) for i,im in frames(k,range(max(a,e-47),e+1))])
    for i,im in seq():
        j=i-f0; rr=rel(Z,C0,j); hh=-Z['fy'][j]
        if pr is not None: d=rr-pr; dp=u[1]-pr[0]; c,s=np.cos(dp),np.sin(dp); u=np.array([u[0]+(hh-hp)*(1.1 if air[j] else 1.),u[1]+d[0],u[2]+.99*(c*d[1]+s*d[2]),u[3]+.99*(-s*d[1]+c*d[2])])
        fl=not air[j] and not cl[j]
        if fl and abs(u[0]-H0)<1.2: u[0]=H0
        o=Obs(im); q=(u,2.,0.)
        if o.ok: q=o.refine(u,np.array([.02 if fl else .5,.02,.25,.25]),lo=min(6.9,u[0]-.1))
        if q[1]<1.5: u=q[0]
        O.append([i,*u,q[1],q[2],len(o.L)]); pr=rr; hp=hh
        if save and len(O)%50==0: np.save(save,np.array(sorted(O,key=lambda r:r[0])))
        if verbose and i%50==0: print(i,'h %.2f/%.2f psi %.2f/%.2f'%(u[0]-H0,hh,np.degrees(u[1]),np.degrees(rr[0])),'cam',u[2:].round(2),'cost %.2f found %.2f n %d'%(q[1],q[2],len(o.L)),flush=True)
    return np.array(sorted(O,key=lambda r:r[0]))
if __name__=='__main__':
    k,a,b,out,st=FF[1],int(FF[2]),int(FF[3]),FF[4],FF[5]; Z,C0=setup(k); v=[float(x) for x in st.split(',')]; v[1]=np.radians(v[1]); np.save(out,path(k,Z,C0,a,b,np.array(v),-1 if FF[6:]==['-1'] else 1,save=out)); print('done')
