"""texture map of the climbing wall (x -19..19, height -1..24) and camera tracking on it.
python wallmap.py build            -> fit/wallmap.npy from well located frames
python wallmap.py track KIND a b out.npy h,psi,x,z [-1]"""
import sys; WW=sys.argv[:]; from wall3 import *
ZW=-94.; XA,XB,YA,YB=-19.,19.,-1.,24.; RR=20; NX,NY=int((XB-XA)*RR),int((YB-YA)*RR)
MK=np.ones((720,1280),np.uint8); MK[:14]=0; MK[555:,:430]=0; MK[15:252,860:1280]=0; MK[:95,:180]=0
yy,xx=np.mgrid[0:720,0:1280]
def rays(x,y): X,Y=(x-640)/FC,(360-y)/FC; c,s=np.cos(PT),np.sin(PT); return np.stack([X,Y*c-s,-(c+Y*s)],-1)
def hit(R,u):
    c,s=np.cos(u[1]),np.sin(u[1]); X=c*R[...,0]+s*R[...,2]; Z=-s*R[...,0]+c*R[...,2]; t=(ZW-u[3])/np.where(Z<-.05,Z,-1e9); return u[2]+t*X,u[0]+t*R[...,1],(Z<-.05)
def body(im):
    m=np.zeros((720,1280),np.uint8); c=classify2(im,False); own=np.isin(c,(2,3,4)).astype(np.uint8); own[:,:380]=0; own[:,820:]=0; own=cv2.morphologyEx(own,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); y,x=np.nonzero(own); m[300:640,420:680]=1
    if len(x)>50: m[max(0,np.percentile(y,1).astype(int)-90):np.percentile(y,99.5).astype(int)+45,max(0,np.percentile(x,1).astype(int)-45):np.percentile(x,99).astype(int)+45]=1
    return m
def gray(im): return cv2.GaussianBlur(im.astype(np.float32),(0,0),.8)
GX,GY=np.meshgrid(XA+(np.arange(NX)+.5)/RR,YB-(np.arange(NY)+.5)/RR)
def unwarp(im,u,bad):
    """picture of the wall from this frame"""
    d0=GX-u[2]; d1=GY-u[0]; d2=ZW-u[3]; c,s=np.cos(u[1]),np.sin(u[1]); X=c*d0-s*d2; Z=s*d0+c*d2; ca,sa=np.cos(PT),np.sin(PT); fwd=-Z*ca-d1*sa; up=d1*ca-Z*sa; ok=fwd>.5; f_=np.where(ok,fwd,1.); px=640+FC*X/f_; py=360-FC*up/f_; ok&=(px>2)&(px<1277)&(py>2)&(py<717); w=cv2.remap(im,px.astype(np.float32)-.5,py.astype(np.float32)-.5,cv2.INTER_LINEAR); m=cv2.remap(((MK>0)&(bad==0)).astype(np.float32),px.astype(np.float32)-.5,py.astype(np.float32)-.5,cv2.INTER_NEAREST)>.5; return w,ok&m,FC/f_
class Map:
    def __init__(s,f='fit/wallmap.npz'):
        if os.path.exists(f): z=np.load(f); s.M,s.W=z['M'].astype(np.float32),z['W'].astype(np.float32)
        else: s.M=np.zeros((NY,NX,3),np.float32); s.W=np.zeros((NY,NX),np.float32)
        s.pyr()
    def pyr(s): s.P={0:s.M}; s.P.update({v:cv2.GaussianBlur(s.M,(0,0),v) for v in(1.5,4.)}); s.ok=(s.W>0).astype(np.float32)
    def add(s,im,u,bad,k=1.):
        w,ok,q=unwarp(im,u,bad); ok&=(GX>-18)&(GX<18)&(GY<22)&(GY>.05); a=(q/20)**2*ok*k; s.M=(s.M*s.W[...,None]+w*a[...,None])/np.maximum(s.W+a,1e-6)[...,None]; s.W=np.minimum(s.W+a,30); s.pyr()
    def fit(s,im,bad,u0,sg,lev=((4.,3.),(1.5,1.2),(0,.8)),n=5000,seed=0):
        ok=(MK>0)&(bad==0); y,x=np.nonzero(ok); j=np.random.default_rng(seed).choice(len(x),min(4*n,len(x)),replace=False); x,y=x[j]+.5,y[j]+.5; R=rays(x,y); X,Y,k=hit(R,u0); q=k&(X>-17.6)&(X<17.6)&(Y>.2)&(Y<21.6); x,y,R=x[q][:n],y[q][:n],R[q][:n]; u=np.array(u0,float); 
        if len(x)<400: return u,1.,0
        for v,bl in lev:
            I=cv2.GaussianBlur(im,(0,0),max(.6,v*.9)) if v else im; o=cv2.remap(I,(x-.5).astype(np.float32)[None],(y-.5).astype(np.float32)[None],cv2.INTER_LINEAR)[0]; T=s.P[v]
            def f(u,full=False):
                X,Y,k=hit(R,u); a=((X-XA)*RR-.5).astype(np.float32)[None]; b=((YB-Y)*RR-.5).astype(np.float32)[None]; m=cv2.remap(T,a,b,cv2.INTER_LINEAR)[0]; w=cv2.remap(s.ok,a,b,cv2.INTER_NEAREST)[0]*(X>-18)*(X<18); mm=(m*w[:,None]).sum(0)/max(w.sum(),1); oo=(o*w[:,None]).sum(0)/max(w.sum(),1); d=((o-oo)-(m-mm))/22.; e=np.sqrt(1-np.exp(-.5*(d**2).sum(1)))*w/np.sqrt(max(w.sum(),200)); 
                return float((e**2).sum()) if full else np.r_[e,(u-u0)/sg*.03]
            r=least_squares(f,u,x_scale=[.1,.01,.1,.1],diff_step=3e-4,max_nfev=20); u=r.x
        return u,f(u,True),len(x)
def track(k,a,b,u,out,step=1,M=None,upd=True,sg=(.25,.006,.25,.12)):
    M=M or Map(); Z,C0=setup(k); O=[]; pr=None; f0=int(Z['fr'][0])
    def seq():
        if step>0: yield from frames(k,range(a,b+1))
        else:
            for e in range(b,a-1,-48): yield from reversed([(i,im.copy()) for i,im in frames(k,range(max(a,e-47),e+1))])
    v=np.zeros(4)
    for i,im in seq():
        g=gray(im); bad=body(im); p=u+v*(len(O)>1); w,c,n=M.fit(g,bad,p,np.array(sg)); w2,c2,_=M.fit(g,bad,u,np.array(sg)) if c>.35 else (w,9,0)
        if c2<c: w,c=w2,c2
        v=.7*(w-u) if len(O) else v; u=w; O.append([i,*u,c,n])
        if upd and c<.45: M.add(im.astype(np.float32),u,bad,.3)
        if len(O)%25==1: print(i,'h %.2f psi %.2f x %.2f z %.2f err %.2f n %d'%(u[0]-7.15,np.degrees(u[1]),u[2],u[3],c,n),flush=True); np.save(out,np.array(sorted(O,key=lambda r:r[0])))
    np.save(out,np.array(sorted(O,key=lambda r:r[0]))); return M
if __name__=='__main__':
    if WW[1]=='build':
        M=Map('none')
        for k,FR in(('R15',(3488,3492,3496,3500,3504,3508,3512,3516,3520,3524,3528)),('R6',(3540,3544,3548,3552,3556,3560))):
            D={int(r[0]):r[1:5] for r in np.load(f'fit/t1_{k}.npy')}
            for i,im in frames(k,FR):
                u=D[i].copy(); u[0]=7.15; bad=body(im)
                if M.W.max()>0: u,c,n=M.fit(gray(im),bad,u,np.array([.05,.01,.3,.3])); print(k,i,D[i].round(3),u.round(3),'err %.2f'%c)
                M.add(im.astype(np.float32),u,bad)
        np.savez('fit/wallmap.npz',M=M.M,W=M.W); cv2.imwrite('out/z1.png',M.M.astype(np.uint8))
    else: k,a,b,out=WW[2],int(WW[3]),int(WW[4]),WW[5]; u=np.array([float(x) for x in WW[6].split(',')]); u[1]=np.radians(u[1]); M=track(k,a,b,u,out,-1 if WW[7:]==['-1'] else 1); cv2.imwrite(out[:-4]+'_map.png',M.M.astype(np.uint8)); np.savez(out[:-4]+'_map.npz',M=M.M,W=M.W)
