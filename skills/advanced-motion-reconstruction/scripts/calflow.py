import cv2,numpy as np,sys; from inset import mainview; from scipy.optimize import least_squares; from travel import rays
def pairs(kind,rng):
    cap=cv2.VideoCapture('ref/moveset.mp4'); out=[]
    for a,b in rng:
        cap.set(1,a); fs=[]
        for i in range(a,b): f=cap.read()[1]; fs.append(cv2.cvtColor(f[:720] if kind=='R6' else f[720:],cv2.COLOR_BGR2GRAY))
        for i in range(0,len(fs)-4,4):
            m=np.zeros((720,1280),np.uint8); m[300:]=255; m[560:,:440]=0; m[140:640,470:810]=0; p=cv2.goodFeaturesToTrack(fs[i],200,.004,9,mask=m); p0=p
            for j in range(4): q,st,_=cv2.calcOpticalFlowPyrLK(fs[i+j],fs[i+j+1],p,None,winSize=(25,25),maxLevel=4); k=st[:,0]>0; p=q[k]; p0=p0[k]
            out.append((p0[:,0],p[:,0]))
    return out
for kind in('R15','R6'):
    P=pairs(kind,[(330,392),(410,438),(448,484),(542,574)])
    def res(x,full=False):
        v=mainview(x[0]*500,x[1]*300); r=[]; X=x[2:].reshape(-1,3)
        for (p,q),d in zip(P,X):
            da=rays(p,v); A=da/-da[:,1:2]; c,s=np.cos(d[2]),np.sin(d[2]); Y=np.c_[c*A[:,0]+s*A[:,2]-d[0],A[:,1],-s*A[:,0]+c*A[:,2]-d[1]]@v.R.T; r.append(np.clip((np.c_[v.f*Y[:,0]/Y[:,2]+v.cx,v.f*Y[:,1]/Y[:,2]+v.cy]-q),-50,50)/np.sqrt(len(p)))
        return np.concatenate(r).ravel()
    from scipy.sparse import lil_matrix
    s=least_squares(res,np.r_[514/500,279/300,np.zeros(3*len(P))],loss='cauchy',f_scale=.05); print(kind,'f',s.x[0]*500,'hor',s.x[1]*300,'cost',s.cost,'speed*H',(s.x[2:].reshape(-1,3)[::3]*15).round(2).tolist())
    s2=least_squares(lambda y:res(np.r_[514.15/500,y]),np.r_[279/300,np.zeros(3*len(P))],loss='cauchy',f_scale=.05); print(' f fixed: hor',s2.x[0]*300,s2.cost)
