"""what the computer sees: colour classes of the small (or main) view next to the classes of our pose. python labsee.py KIND frame poses.npz out.png"""
import sys; LS=sys.argv[:]; sys.argv=['x']; from loopcost import *; import refit
PAL=np.array([[60,60,60],[200,60,200],[60,200,60],[230,140,30],[40,210,240],[40,40,220],[240,240,240],[0,120,255],[90,90,0],[0,0,0]]+[[0,0,0]]*20,np.uint8)
def pic(L): return PAL[np.minimum(L.astype(int),20)]
if __name__=='__main__':
    k,f,src,out=LS[1],int(LS[2]),LS[3],LS[4]; S,Z,G,F,IM=ctx(k); s=np.load(src); i0=int(np.nonzero(s['fr']==f)[0][0]); im=dict(frames(k,[f]))[f]; S.at(im,f,RA.u_(k,f)); q=s['Q'][i0]; print(S.ch(q))
    x0,y0,w,h=refit.IBX; a=im[y0:y0+h,x0:x0+w]; b=pic(S.ob[1][0]); c=pic(refit.lab(S,q,S.small,refit.IBX,1.,True)[0]); x0,y0,w,h=refit.MBX; A=im[y0:y0+h,x0:x0+w][::2,::2]; B=pic(S.ob[0][0]); C=pic(refit.lab(S,q,S.main,refit.MBX,.5,False)[0])
    H=600; z=lambda i:cv2.resize(i,(int(i.shape[1]*H/i.shape[0]),H),interpolation=cv2.INTER_NEAREST); cv2.imwrite(out,np.vstack([np.hstack([z(a),z(b),z(c)])[:,:1700],np.hstack([z(A),z(B),z(C)])[:,:1700]])) if False else cv2.imwrite(out,np.hstack([z(a),z(b),z(c)])); cv2.imwrite(out.replace('.png','_m.png'),np.hstack([z(A),z(B),z(C)]))
