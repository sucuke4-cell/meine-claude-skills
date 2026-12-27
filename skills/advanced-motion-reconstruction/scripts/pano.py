"""background of the original place put together from the film: sky at infinity, hills on a cylinder around the place. python pano.py test | build"""
import sys; A_=sys.argv[:]; import os; sys.argv=['x']; import numpy as np,cv2; from scipy.spatial.transform import Rotation as R
from mvclean import CAMV
def cams(k):
    P=np.load(f'fit/path_{k}.npz'); z=np.load(f'fit/Zsolve_{k}.npz'); x0,z0,y0=z['ref']; f0=.11 if k=='R15' else .128; fr=z['fr'].astype(int); K=float(P['K']); o={}
    for j,i in enumerate(fr):
        M=R.from_euler('y',P['psi'][j]).as_matrix(); p=np.array([P['pos'][j][0],P['h'][j],P['pos'][j][1]]); C=M@np.array([-x0,-(y0+f0),-z0])+p; o[int(i)]=((CAMV.R@M.T).astype(np.float32),(C/K).astype(np.float32))   # world in studs, floor 0
    return o
U,V=np.meshgrid(np.arange(1280)+.5,np.arange(320)+.5); D0=np.stack([(U-CAMV.cx)/CAMV.f,(V-CAMV.cy)/CAMV.f,np.ones_like(U)],-1).astype(np.float32); OK=np.ones(U.shape,bool); OK[:100,:150]=0; OK[8:262,850:]=0
def frames(st,a=0,b=5686,off=0):
    c=cv2.VideoCapture('ref/moveset.mp4'); i=0; CA={k:cams(k) for k in('R6','R15')}
    while c.grab() and i<=b:
        if i>=a and (i-off)%st==0:
            f=c.retrieve()[1]
            for k,im in(('R6',f[:320]),('R15',f[720:1040])):
                if i in CA[k]: yield i,k,im,*CA[k][i]
        i+=1
W=4096
def sky(Rc): d=D0@Rc; n=np.linalg.norm(d,axis=-1); return np.arctan2(d[...,0],-d[...,2])/(2*np.pi)%1.,np.degrees(np.arcsin(d[...,1]/n)),d
def cyl(d,C,Rh):
    """where the ray meets the cylinder: azimuth (turns) and height in studs"""
    a=d[...,0]**2+d[...,2]**2; b=d[...,0]*C[0]+d[...,2]*C[2]; c=C[0]**2+C[2]**2-Rh*Rh; t=(-b+np.sqrt(b*b-a*c))/a; x=C[0]+d[...,0]*t; z=C[2]+d[...,2]*t; return np.arctan2(x,-z)/(2*np.pi)%1.,C[1]+d[...,1]*t
if __name__=='__main__' and A_[1]=='test':
    L=[(i,k,im.copy(),Rc,C) for i,k,im,Rc,C in frames(60)]; print(len(L),'pictures')
    for Rh in(200,240,280,320,380,450,600,1e5):
        S=np.zeros((160,W)); S2=S.copy(); N=S.copy()
        for i,k,im,Rc,C in L:
            _,el,d=sky(Rc); a,h=cyl(d,C,Rh); m=OK&(h>-2)&(h<.35*Rh) if Rh<1e4 else OK&(el>-1)&(el<12); y=((h/Rh if Rh<1e4 else np.tan(np.radians(el)))/.24*160).astype(int); m&=(y>=0)&(y<160); g=(im[...,0].astype(float)<im[...,1]*1.08+4)[m]*100.; ix=(y[m],(a[m]*W).astype(int)%W); np.add.at(S,ix,g); np.add.at(S2,ix,g*g); np.add.at(N,ix,1)
        ok=(N>6); q=S/np.maximum(N,1); ok&=(np.arange(160)[:,None]>8)&(np.arange(160)[:,None]<75); v=S2[ok]/N[ok]-(S[ok]/N[ok])**2; print(Rh,int(ok.sum()),'spread %.2f median %.2f'%(np.sqrt(v.mean()),np.median(np.sqrt(v))),flush=True)
RH=470.; HS,HH=300,150; EL0,DE=-2.,.09; HR0,DH=-.006,.0012   # sky rows: elevation; hill rows: height / radius
import world3d; SOL=world3d.solids(); E8=np.array([[x,y,q] for x in(-.5,.5) for y in(-.5,.5) for q in(-.5,.5)])
def hidden(Rc,C):
    """pixels covered by wall, blocks, tunnel, flags"""
    m=np.zeros((320,1280),np.uint8)
    for c,s_ in zip(SOL[0],SOL[1]):
        P=(c+E8*s_-C)@Rc.T; f=P[:,2]>.5
        if f.sum()<4: continue
        P=P[f]; u=np.stack([P[:,0]/P[:,2]*CAMV.f+CAMV.cx,P[:,1]/P[:,2]*CAMV.f+CAMV.cy],1).clip(-4000,4000)
        if u[:,1].min()<320 and u[:,0].max()>0 and u[:,0].min()<1280: cv2.fillConvexPoly(m,cv2.convexHull(u.astype(np.int32)),1)
    return cv2.dilate(m,np.ones((9,9),np.uint8))>0
class Bag:
    def __init__(s,h,n=28): s.a=np.zeros((h*W,n,3),np.uint8); s.c=np.zeros(h*W,np.int32); s.n=n; s.h=h
    def add(s,y,x,c):
        k=y*W+x; _,u=np.unique(k,return_index=True); k=k[u]; c=c[u]; m=s.c[k]<s.n; k=k[m]; s.a[k,s.c[k]]=c[m]; s.c[k]+=1
    def med(s):
        o=np.zeros((s.h*W,3),np.float32)
        for n in range(1,s.n+1): m=s.c==n; o[m]=np.median(s.a[m,:n],1) if m.any() else o[m]
        return o.reshape(s.h,W,3),s.c.reshape(s.h,W)
def hillmask(im): f=im.astype(np.float32); return ((f[...,0]<f[...,1]*1.04+3)&(f[...,1]<175)&(f[...,2]<f[...,1]))|((f.max(-1)<152)&(f[...,2]<f[...,1])&(f[...,0]<f[...,1]*1.15+4))
if __name__=='__main__' and A_[1]=='build':
    B=Bag(HS); G=Bag(HH); P=np.zeros((2,HH,W)); rng=np.random.default_rng(0); L=[(i,k,im.copy(),Rc,C) for i,k,im,Rc,C in frames(17)]; print(len(L)); rng.shuffle(L)
    for i,k,im,Rc,C in L:
        a,el,d=sky(Rc); hm=hillmask(im); ok=OK&~hidden(Rc,C); near=cv2.dilate(hm.astype(np.uint8),np.ones((5,5),np.uint8))>0; y=((el-EL0)/DE).astype(int); m=ok&~near&(el>.5)&(y<HS); B.add(y[m],(a[m]*W).astype(int)%W,im[m])
        a,h=cyl(d,C,RH); y=((h/RH-HR0)/DH); m=ok&(y>=0)&(y<HH); y=y.astype(int); x=(a*W).astype(int)%W; np.add.at(P[0],(y[m],x[m]),1.); m2=m&hm; np.add.at(P[1],(y[m2],x[m2]),1.); er=cv2.erode(hm.astype(np.uint8),np.ones((5,5),np.uint8))>0; m2=m&er; G.add(y[m2],x[m2],im[m2])
    s,c=B.med(); g,cg=G.med(); p=P[1]/np.maximum(P[0],1); np.savez('fit/pano_raw.npz',sky=s,skyn=c,hill=g,hilln=cg,p=p,pn=P[0]); print('sky seen',(c>0).mean().round(3),'hills seen',(P[0]>0).mean().round(3))
    cv2.imwrite('out/z6.png',np.vstack([s[::-1],np.repeat((p[::-1]*255)[...,None],3,2),g[::-1]]).astype(np.uint8)[:,:2048]); cv2.imwrite('out/z7.png',np.vstack([s[::-1],np.repeat((p[::-1]*255)[...,None],3,2),g[::-1]]).astype(np.uint8)[:,2048:])
def layers():
    """-> sky (rows elevation, rgb), hills (rows height, rgb + cover); holes filled"""
    from scipy.ndimage import median_filter,gaussian_filter1d
    z=np.load('fit/pano_raw.npz'); s=z['sky']; c=z['skyn']; h=z['hill']; cn=z['hilln']; p=z['p']; pad=200; wrap=lambda a:np.concatenate([a[:,-pad:],a,a[:,:pad]],1); cut=lambda a:a[:,pad:-pad]
    top=np.nonzero((c>2).mean(1)>.98)[0].max(); bot=np.nonzero((c>2).mean(1)>.80)[0].min(); m=(c<2).astype(np.uint8); m[top+1:]=0; m[:bot]=0; S=cut(cv2.inpaint(wrap(s).clip(0,255).astype(np.uint8),wrap(m),4,cv2.INPAINT_TELEA)).astype(np.float32); S[top+1:]=S[top]; S[:bot]=cv2.GaussianBlur(np.repeat(S[bot:bot+3].mean(0)[None],3,0),(31,1),0)[0]
    S=cv2.GaussianBlur(S,(3,3),0)
    q=cv2.medianBlur((wrap(p)*255).astype(np.uint8),5)/255.; prof=(q>.5).cumprod(0).sum(0).astype(float); prof=median_filter(prof,15); prof=gaussian_filter1d(prof,3.); prof=prof[pad:-pad]; A=np.clip(prof[None]-np.arange(HH)[:,None]+.5,0,1)
    m=(cn<3)|(np.arange(HH)[:,None]>prof[None]-2); H=h.copy(); 
    for x in range(W): k=np.nonzero(~m[:,x])[0]; H[:,x]=H[k[-1],x] if len(k) and False else H[:,x]
    I=cv2.inpaint(wrap(H).clip(0,255).astype(np.uint8),wrap(m.astype(np.uint8)),5,cv2.INPAINT_TELEA) if m[:int(prof.max())+3].any() else H; H=cut(np.asarray(I)).astype(np.float32); H=cv2.bilateralFilter(H,5,20,3)
    return S[...,::-1].copy()/255,np.concatenate([H[...,::-1]/255,A[...,None]],-1).astype(np.float32)
if __name__=='__main__' and A_[1] in('build','layers'):
    S,H=layers(); np.savez('fit/pano.npz',sky=S.astype(np.float32),hill=H,rh=RH,el0=EL0,de=DE,hr0=HR0,dh=DH); X=S[::-1].copy(); Y=H[::-1,:,:3]*H[::-1,:,3:]+(1-H[::-1,:,3:])*S[30][None]; cv2.imwrite('out/z6.png',(np.vstack([X[:,:2048],Y[:,:2048],X[:,2048:],Y[:,2048:]])[...,::-1]*255).astype(np.uint8))
