"""what the fit sees: observed colour classes and our pose, both views. python obsee.py KIND poses.npz frames out"""
import sys; OS_=sys.argv[:]; sys.argv=['x']; import chpolish as C; from chpolish import *; import scene2; sys.argv=OS_
k,src,FR,out=OS_[1],OS_[2],eval(OS_[3]),OS_[4]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); S=MP(k,Z); P=[]
pal=np.array([[60,60,60],[206,12,10],[22,172,48],[245,200,10],[92,32,184],[20,132,235],[236,238,242],[226,190,150],[0,0,0]],np.uint8)[:,::-1]
for i,im in frames(k,FR):
    S.at(im,i,RA.u_(k,i),ground(Z,i),0.); q=D[i]; L=S.ob[0][0]; M=S.ob[1][0]; a=lab(S,q,S.main,MBX,.5,False)[0]; b=lab(S,q,S.small,IBX,1.,True)[0]; S.begin(q,60); print(i,np.round(S.ch(q),2),S.sh(q)[0]); z=lambda x,s:cv2.resize(pal[np.minimum(x,8)],None,fx=s,fy=s,interpolation=0)
    A=np.hstack([z(L,1.6),z(a,1.6)]); B=np.hstack([z(M,2),z(b,2)]); h=440; f=lambda x:cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=0); o=np.hstack([f(A),f(B)]); cv2.putText(o,str(i),(5,30),0,1,(0,0,255),2); P.append(o)
w=max(p.shape[1] for p in P); cv2.imwrite(out,np.vstack([np.pad(p,((0,0),(0,w-p.shape[1]),(0,0))) for p in P]))
