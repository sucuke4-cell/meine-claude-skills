"""tile joints: thin grey lines on the floor. top view from well located frames. python tiles.py out.png"""
import sys; EE=sys.argv[:]; from loctrack import *
K_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))
def thin(im): g=cv2.GaussianBlur(im[...,2],(3,3),0); return cv2.subtract(cv2.morphologyEx(g,cv2.MORPH_CLOSE,K_),g)   # red channel: navy lines very dark, joints a little darker
if __name__=='__main__':
    RS=10; EX=60; n=2*EX*RS; A=np.zeros((n,n)); C=np.zeros((n,n)); YY,XX=np.mgrid[360:716,20:1262:2].astype(float); XX+=.5; YY+=.5; bad=((XX>465)&(XX<765))|((XX<430)&(YY>555)); L,ok,_=local(XX.ravel(),YY.ravel(),P0,F0_,640.,360.); ok&=~bad.ravel()&(np.hypot(*L.T)<3.5); L=L[ok]
    for k in('R15','R6'):
        O=np.load(f'fit/loc_{k}.npy'); g=[i for i in range(0,3100,6) if O[i,5]<.9 and 7.1<O[i,1]<7.2]
        for i,im in frames(k,g):
            t=thin(im)[360:716,20:1262:2].ravel()[ok].astype(float); P=world(L,*O[i,1:5]); ix=((P+EX)*RS).astype(int); q=(ix>=0).all(1)&(ix<n).all(1); np.add.at(A,(ix[q,1],ix[q,0]),np.minimum(t[q],40)); np.add.at(C,(ix[q,1],ix[q,0]),1)
    M=A/np.maximum(C,1); np.savez('fit/tiles.npz',M=M,C=C); cv2.imwrite(EE[1],np.where(C>2,255-np.clip(M*9,0,255),160).astype(np.uint8))
    W=np.where(C>2,M,np.nan)
    for ax in(0,1):
        s=np.nanmean(np.where(W<30,W,np.nan),axis=ax); s=s-np.nanmedian(s); pk=[(round(j/RS-EX,1),round(float(s[j]),1)) for j in range(2,n-2) if s[j]==np.nanmax(s[max(0,j-8):j+9]) and s[j]>2.5]; print('xz'[ax],pk)
