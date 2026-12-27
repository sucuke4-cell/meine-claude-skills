"""sharp picture of the climbing wall: every frame is unrolled onto the wall (40 px per stud), moved onto the others by phase correlation, and every point takes the mean of its best resolved views
python wallsharp.py  -> fit/wallsharp.npz (M picture, S shifts of the frames in studs)"""
import sys; sys.argv=['x']; from mvcam import *; import cv2, multiprocessing as mp; from wallmap import body
RR=40; XA,XB,YA,YB=-19.,19.,-1.,24.; ZF=-93.67; NX,NY=int((XB-XA)*RR),int((YB-YA)*RR); GX,GY=np.meshgrid(XA+(np.arange(NX)+.5)/RR,YB-(np.arange(NY)+.5)/RR)
def un(im,v,K,fy,dx=0.,dy=0.):
    P=np.stack([(GX-dx)*K,(GY-dy)*K+fy,np.full_like(GX,ZF*K)],-1); c=(P-v.C)@v.R.T; z=c[...,2]; f_=np.where(z>.5,z,1.); px=(v.f*c[...,0]/f_+v.cx).astype(np.float32); py=(v.f*c[...,1]/f_+v.cy).astype(np.float32)
    ok=(z>.5)&(px>3)&(px<1276)&(py>3)&(py<716)&(GY>.1)&(GY<23.3)&(abs(GX)<17.7); m=np.ones((720,1280),np.float32); m[:16]=0; m[552:,:432]=0; m[13:254,858:1282]=0; m[:98,:184]=0; b=cv2.dilate(body(im).astype(np.uint8),np.ones((9,9),np.uint8)); m[b>0]=0
    ok&=cv2.remap(m,px-.5,py-.5,cv2.INTER_NEAREST)>.5; return cv2.remap(im,px-.5,py-.5,cv2.INTER_CUBIC),ok,v.f/f_*K
def hp(g): return cv2.GaussianBlur(g,(0,0),1.6)-cv2.GaussianBlur(g,(0,0),12)
def job(a):
    k,fr=a; Z=loadz(k); K=float(np.load(f'fit/path_{k}.npz')['K']); fy=float(np.load(f'fit/fy0_{k}.npy')); o=[]; R0=np.load('fit/wallref.npy')
    for i,im in frames(k,fr):
        v=mainv(Z,i); w,ok,q=un(im,v,K,fy)
        if ok.sum()<60000: continue
        g=hp(cv2.cvtColor(w.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32))*ok; r=R0*ok; dx=dy=0.
        ys,xs=np.nonzero(ok); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); h=np.outer(np.hanning(y1-y0),np.hanning(x1-x0)); (sx,sy),res=cv2.phaseCorrelate(r[y0:y1,x0:x1].astype(np.float64),g[y0:y1,x0:x1].astype(np.float64),h)
        o.append((i,float(np.median(q[ok])),-sx/RR,sy/RR,res))
    return k,o
if __name__=='__main__':
    z=np.load('fit/wallmap.npz'); M=cv2.resize(z['M'].astype(np.float32),(NX,NY),interpolation=cv2.INTER_CUBIC); np.save('fit/wallref.npy',hp(cv2.cvtColor(M.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)))
    J=[(k,list(range(a,b,12))) for k in('R6','R15') for a,b in((3440,3540),(3540,3700),(3700,3860),(3860,4020),(4020,4180))]
    with mp.get_context('fork').Pool(3) as p: R_=p.map(job,J,1)
    for k,o in R_:
        for r in o: print(k,r[0],'px/stud %.1f'%r[1],'dx %.3f dy %.3f conf %.2f'%r[2:])
