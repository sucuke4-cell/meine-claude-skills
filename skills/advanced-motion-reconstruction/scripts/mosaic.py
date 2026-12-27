"""top view of the painted floor from ground frames with the measured path. python mosaic.py KIND a b step out.png"""
import sys; BB=sys.argv[:]; from mvcam import *; sys.argv=BB
RES=8.; EXT=90.
def rayfloor(v,X,Y,h): d=np.stack([(X-v.cx)/v.f,(Y-v.cy)/v.f,np.ones_like(X)],-1)@v.R; t=(h-v.C[1])/d[...,1]; return v.C+d*t[...,None],t
def dark(im):
    """painted navy lines"""
    b,g,r=[im[...,i].astype(np.float32) for i in range(3)]; return ((r<120)&(b>55)&(b<175)&(b-r>30)&(g<140)&(g>35)&(b-g>8)).astype(np.uint8)
if __name__=='__main__':
    k,a,b,st=BB[1],int(BB[2]),int(BB[3]),int(BB[4]); Z=loadz(k); F0=.11; n=int(2*EXT*RES); A=np.zeros((n,n)); C=np.zeros((n,n)); Y,X=np.mgrid[380:560:1,40:1240:2].astype(float)
    for i,im in frames(k,range(a,b+1,st)):
        v=mainv(Z,i); m=dark(im)[380:560:1,40:1240:2]; P,t=rayfloor(v,X,Y,F0); bx=np.zeros(m.shape,bool); bx[:,(450-40)//2:(780-40)//2]=True; ok=(t>0)&(t<70)&~bx; ok&=~((X<425)&(Y>550)); ix=((P[...,0]+EXT)*RES).astype(int); iz=((P[...,2]+EXT)*RES).astype(int); ok&=(ix>=0)&(iz>=0)&(ix<n)&(iz<n); np.add.at(A,(iz[ok],ix[ok]),m[ok]); np.add.at(C,(iz[ok],ix[ok]),1)
    np.savez(BB[5]+'.npz',A=A,C=C); g=np.where(C>0,255-255*np.clip(A/np.maximum(C,1)*1.5,0,1),160).astype(np.uint8); cv2.imwrite(BB[5],g); print('path',Z['pos'][::400].round(1).tolist())
