"""measure the light of the small camera (Roblox ViewportFrame): median colour of every visible flat face against its normal and view direction"""
import sys; sys.argv=['x']; import chpolish as C; from chpolish import *; from scipy.optimize import least_squares
NR={1:(0,0,-1),2:(1,0,0),3:(-1,0,0),4:(0,0,1),5:(0,1,0),6:(0,-1,0)}; O=[]
for k,src in(('R6','fit/c8_R6.npz'),('R15','fit/n7_R15.npz')):
    C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); f=r['fr'].astype(int); c=r['c'].sum(1); D=dict(zip(f.tolist(),r['Q'])); S=MP(k,Z)
    FR=[int(i) for i in f if c[i-f[0]]<1.35 and (i%9==0 if k=='R15' else i%5==0) and (k=='R15' or 2838<=i<=3500 or i%25==0)]; print(k,len(FR))
    for i,im in frames(k,FR):
        v=smallv(Z,k,i,RA.u_(k,i)); q=D[i]; W,T=S.fk(q); L,ib=lab(S,q,v,IBX,1.,True); x0,y0,w,h=IBX; g=im[y0:y0+h,x0:x0+w][:,:,::-1].astype(float)/255; psi=0
        for p in range(len(W)):
            if S.isHead[p]: continue
            for cl,n in NR.items():
                m=cv2.erode(((ib==p)&(L==cl)).astype(np.uint8),np.ones((7,7),np.uint8))>0
                if m.sum()<25: continue
                px=g[m]; md=np.median(px,0); sp=np.median(abs(px-md),0).max()
                if sp>.03: continue
                N=W[p]@np.array(n,float); y,x=np.nonzero(m); u=np.array([(x.mean()+x0-v.cx)/v.f,(y.mean()+y0-v.cy)/v.f,1.]); d=v.R.T@u; d/=np.linalg.norm(d); O.append((k=='R15',i,p,cl,*N,*(-d),*md,m.sum()))
O=np.array(O); np.save('fit/litcal.npy',O); print(len(O),[(cl,int((O[:,3]==cl).sum())) for cl in range(1,7)])
