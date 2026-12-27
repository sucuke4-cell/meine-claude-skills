"""measure the film colours: every pixel of clean frames -> class, light share, up share, view angle from our geometry; robust fit of shadow colour + sun colour + rim"""
from aovtest import *; from jointtime import at
S=mk(); S.aov=np.zeros((720,1280,4),np.float32); TS=np.load('out/Kj2_time.npy'); X=[];Y=[]; FX=[];FY=[]
rng=np.random.default_rng(0)
for i in list(range(1,12,2))+list(range(29,36,2))+list(range(51,58,2))+list(range(73,81,2))+list(range(95,104,2))+list(range(128,150,3))+list(range(214,243,6)):
    for j in(0,1):
        o=cv2.imread(f'frames/k/{i+244*j:04d}.png').astype(np.float32)/255; S.frame([wq(at(Q,i+TS[i,j])[0],i),wq(dq(D[i]),i)],wv(V[j],i,SHK[i,j]),off=GRID,ss=1); a=S.aov.copy(); m=a[...,0]>0
        e=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0; c=a[...,0]; same=(cv2.erode(c,np.ones((5,5)))==cv2.dilate(c,np.ones((5,5)))); q=np.argwhere(e&same); q=q[rng.permutation(len(q))[:4000]]; X.append(a[q[:,0],q[:,1]]); Y.append(o[q[:,0],q[:,1],::-1])
        f=np.argwhere((c==-1)&(cv2.erode((c==-1).astype(np.uint8),np.ones((25,25)))>0)); f=f[f[:,0]>64]; f=f[rng.permutation(len(f))[:2500]]; FX.append(np.c_[a[f[:,0],f[:,1]],f,np.full(len(f),j)]); FY.append(o[f[:,0],f[:,1],::-1])
X=np.concatenate(X);Y=np.concatenate(Y);FX=np.concatenate(FX);FY=np.concatenate(FY); np.savez('out/calcol.npz',X=X,Y=Y,FX=FX,FY=FY)
np.set_printoptions(precision=3,suppress=True,linewidth=160)
for cl in(1,2,3,4,5,6,7,8,9):
    m=X[:,0]==cl; x,y=X[m],Y[m]
    if len(x)<200: print(cl,len(x)); continue
    A=np.c_[np.ones(len(x)),x[:,1],x[:,2]-.5,(1-np.clip(x[:,3],0,1))**3]; w=np.ones(len(x))
    for _ in range(12): B=np.linalg.lstsq(A*w[:,None],y*w[:,None],rcond=None)[0]; r=np.abs(A@B-y).max(1); w=np.sqrt(1/(1+(r/.05)**2))
    print(cl,len(x),'shadow',B[0],'sun',B[1],'up',B[2],'rim',B[3],'median err',np.median(r).round(3),'p80',np.percentile(r,80).round(3))
