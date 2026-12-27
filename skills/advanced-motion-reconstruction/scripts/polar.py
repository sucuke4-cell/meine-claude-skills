import sys; sys.argv=['x']; from mvcam import *; import cv2
K={}; r=np.arange(1,48,.05); an=np.arange(0,360,.25); acc=[]
for k in('R6','R15'):
    Z=loadz(k); K=float(np.load(f'fit/path_{k}.npz')['K']); fy=float(np.load(f'fit/fy0_{k}.npy'))
    for i,im in frames(k,range(20,2800,20)):
        v=mainv(Z,i); A,Rr=np.meshgrid(np.radians(an),r); P=np.stack([Rr*np.sin(A)*K,np.full_like(A,fy),-Rr*np.cos(A)*K],-1); c=(P-v.C)@v.R.T; z=c[...,2]; x=v.f*c[...,0]/np.maximum(z,.1)+v.cx; y=v.f*c[...,1]/np.maximum(z,.1)+v.cy
        ok=(z>3)&(z<30)&(x>3)&(x<1270)&(y>5)&(y<700); fig=np.zeros((720,1280),bool); fig[250:640,270:900]=True; 
        X=np.clip(x,0,1279).astype(int); Y=np.clip(y,0,719).astype(int); fig[600:,:]=True; fig[:,860:]|=False; fig[500:720,0:330]=True; fig[:260,860:]=True; ok&=~fig[Y,X]
        g=cv2.remap(im,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR)[...,2]; acc.append(np.where(ok,g,np.nan).astype(np.float16))
a=np.stack(acc); np.save('out/polar.npy',a)
import warnings; warnings.simplefilter('ignore'); n=np.isfinite(a).sum(0); m=np.nanmedian(a.astype(np.float32),0); print('covered',(n>0).mean()); m[n==0]=128
cv2.imwrite('out/z9.png',cv2.resize(m.astype(np.uint8),None,fx=1.4,fy=1.,interpolation=cv2.INTER_AREA)); np.save('fit/polar_floor.npy',m); np.save('fit/polar_n.npy',n)
