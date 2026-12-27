"""edges of the rebuild drawn over the original, both views. python overlay.py KIND 'mv/pre_%s.npz' '[frames]' out.png"""
import sys,os; A_=sys.argv[:]; os.environ['FULL']=A_[2]; sys.argv=['x']; from fullvid import *; from mvcam import frames
K=A_[1]; Z=loadz(K); S=dress(Scene([(FT[K],None)])); P=[]
def ed(a): e=np.zeros(a.shape[:2],bool); d=np.abs(np.diff(a.astype(int),axis=0)).sum(-1)>70; e[1:]|=d; d=np.abs(np.diff(a.astype(int),axis=1)).sum(-1)>70; e[:,1:]|=d; return e
for i,im in frames(K,eval(A_[3])):
    a,b=rend(S,K,Z,i); o=cv2.resize(im,(1024,576),interpolation=cv2.INTER_AREA); ins=cv2.resize(im[18:246,868:1272],(640,360),interpolation=cv2.INTER_CUBIC); R_=[]
    for p,q,(y0,y1,x0,x1) in((o,a,(240,480,340,600)),(ins,b,(60,360,160,480))):
        c=cv2.resize(p[y0:y1,x0:x1],(780,720),interpolation=cv2.INTER_CUBIC); d=cv2.resize(q[y0:y1,x0:x1],(780,720),interpolation=cv2.INTER_NEAREST); m=c.copy(); m[ed(d)]=(0,255,255); R_+= [c,m]
    P.append(np.hstack(R_))
cv2.imwrite(A_[4],np.vstack(P))
