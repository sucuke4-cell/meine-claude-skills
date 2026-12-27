"""learns from the film itself which colours belong to which face (poses are already good: pixels well inside every face, and background around the figure) -> fit/seelut.npz (64^3 colour table per view)
python seelearn.py poses_R6.npz poses_R15.npz step"""
import sys; SL=sys.argv[:]; sys.argv=['x']; import chpolish as C; from chpolish import *; from scipy.ndimage import gaussian_filter
def coll(a):
    k,src,fr=a; global Z; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); S=MP(k,Z); H_=np.zeros((2,9,64**3),np.float32)
    for i,im in frames(k,fr):
        S.at(im,i,RA.u_(k,i),ground(Z,i),0.); q=D[i]
        for v,(cam,box,bl) in enumerate(((S.main,MBX,False),(S.small,IBX,True))):
            L=lab(S,q,cam,box,1.,bl)[0]; x0,y0,w,h=box; I=im[y0:y0+h,x0:x0+w]; L=L[:h,:w]; e=4 if v==0 else 3; mn=cv2.erode(L.astype(np.uint8),np.ones((2*e+1,)*2,np.uint8)); mx=cv2.dilate(L.astype(np.uint8),np.ones((2*e+1,)*2,np.uint8)); ok=(mn==mx)&(L>0)
            if v==0:   # writing is thin: smaller edge
                a_=cv2.erode(L.astype(np.uint8),np.ones((5,5),np.uint8)); b_=cv2.dilate(L.astype(np.uint8),np.ones((5,5),np.uint8)); ok|=(a_==b_)&((L==6)|(L==8))
            fig=(L>0).astype(np.uint8); far=cv2.dilate(fig,np.ones((31,31),np.uint8))==0; m=S.mM[y0:y0+h,x0:x0+w]>.5 if v==0 else np.zeros_like(ok); J=(I[...,2].astype(int)>>2)*4096+(I[...,1].astype(int)>>2)*64+(I[...,0]>>2)
            for c in range(1,9): H_[v,c]+=np.bincount(J[ok&(L==c)&~m],minlength=64**3)
            H_[v,0]+=np.bincount(J[far&~m],minlength=64**3)
    return H_
if __name__=='__main__':
    st=int(SL[3]); J=[(k,s,[i for i in range(4+o*st,5687,st*2)]) for k,s in(('R6',SL[1]),('R15',SL[2])) for o in(0,1)]
    with mp.get_context('fork').Pool(4) as p: H_=sum(p.map(coll,J,1))
    P=np.zeros((2,64,64,64),np.uint8); Q_=[]
    for v in(0,1):
        h=np.stack([gaussian_filter(H_[v,c].reshape(64,64,64)/max(1,H_[v,c].sum()),1.3) for c in range(9)]); pr=np.array([2.5,1,1,1,1,1,.8,1,1])[:,None,None,None]; h=h*pr; t=h.max(0); a=h.argmax(0).astype(np.uint8); a[t<1e-7]=0; P[v]=a
        J_=np.arange(64**3)
        print('view',v,'pixels',H_[v].sum(1).astype(int)); A_=a.reshape(-1)
        for c in range(9): d=np.bincount(A_,weights=H_[v,c],minlength=9)/max(1,H_[v,c].sum()); print('   true',c,'seen as',d.round(3))
    np.savez('fit/seelut.npz',P=P,H=H_)
