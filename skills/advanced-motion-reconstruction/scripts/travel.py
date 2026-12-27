"""Real travel of the character over the ground, from the floor lines of the video (the camera follows the character).
Per frame pair: floor features (LK) -> rays -> solve dx, dz, yaw, height change on the floor plane. out: rows frame, dx, dz (studs, character frame), dyaw (rad), dlnH, inliers"""
import sys,cv2,numpy as np; from inset import mainview; import json
AIR=('Jump','Fall','Fly','Climb','Land')
from scipy.optimize import least_squares
cv2.setNumThreads(1)
def rays(p,v): d=np.c_[(p[:,0]-v.cx)/v.f,(p[:,1]-v.cy)/v.f,np.ones(len(p))]@v.R; return d
def run(kind,a,b,out,H=7.22):
    v=mainview(hor=253.6); TL=json.load(open('timeline_moveset.json'))[kind]; air=np.zeros(6000,bool)
    for t in TL: air[t[0]-2:t[1]+4]|=t[2] in AIR
    cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a); pg=None; res=[]; M=np.zeros((720,1280),np.uint8); M[300:,:]=255; M[:260,840:]=0; M[560:,:440]=0
    for i in range(a,b+1):
        ok,f=cap.read(); 
        if not ok: break
        f=f[:720] if kind=='R6' else f[720:]; g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        if pg is not None:
            m=M.copy(); m[140:640,480:800]=0; p=cv2.goodFeaturesToTrack(pg,250,.004,9,mask=m); r=[i,0,0,0,0,0]
            if p is not None and len(p)>=8:
                q,st,_=cv2.calcOpticalFlowPyrLK(pg,g,p,None,winSize=(25,25),maxLevel=4); bk,s2,_=cv2.calcOpticalFlowPyrLK(g,pg,q,None,winSize=(25,25),maxLevel=4); ok=(st[:,0]>0)&(s2[:,0]>0)&(np.linalg.norm(bk-p,axis=2)[:,0]<.6); p=p[ok,0];q=q[ok,0]
                da=rays(p,v); k=da[:,1]<-.08; p=p[k];q=q[k];da=da[k]
                if len(p)>=8:
                    A=da*(H/-da[:,1:2])
                    def proj(x): c,s=np.cos(x[2]),np.sin(x[2]); X=np.c_[c*A[:,0]+s*A[:,2]-x[0]*1.,A[:,1]*np.exp(x[3]*air[i]),-s*A[:,0]+c*A[:,2]-x[1]]; Y=X@v.R.T; return np.c_[v.f*Y[:,0]/Y[:,2]+v.cx,v.f*Y[:,1]/Y[:,2]+v.cy]
                    s=least_squares(lambda x:(proj(x)-q).ravel(),np.zeros(4),loss='cauchy',f_scale=.7); e=np.linalg.norm(proj(s.x)-q,axis=1); r=[i,*s.x,int((e<1.5).sum())]
            res.append(r)
        pg=g
    res=np.array(res); np.save(out,res); return res
if __name__=='__main__':
    r=run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]); 
    for i in range(0,len(r),10): x=np.median(r[i:i+10],0); print(int(r[i,0]),'v studs/s',(x[1:3]*60).round(2),'yaw deg/s',round(x[3]*60*57.3,1),'dlnH/s',round(x[4]*60,2),'n',int(x[5]))
