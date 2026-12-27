"""look at the film floor from straight above: rectify film frames of both views onto a plane at height h.  floormap.py out.jpg h f1,f2 [ours track]"""
import sys; FM=sys.argv[:]; sys.argv=['x']
from fit import *; from kworld import *; V=kick_views()
def top(i,j,h,R=7.,n=560,cx=0.,cz=4.1,im=None):
    v=wv(V[j],i,SHK[i,j]); g=np.linspace(-R,R,n); X,Z=np.meshgrid(cx+g,cz+g); P=np.stack([X,np.full_like(X,h),Z],-1)-np.ravel(v.C); q=P@v.R.T; u=(q[...,0]/q[...,2]*v.f+v.cx).astype(np.float32); w=(q[...,1]/q[...,2]*v.f+v.cy).astype(np.float32); u[q[...,2]<.5]=-99
    im=cv2.imread(f'frames/k/{i+244*j:04d}.png') if im is None else im; return cv2.remap(im,u,w,cv2.INTER_LINEAR)
if __name__=='__main__':
    h=float(FM[2]); r=[]
    for f in FM[3].split(','): f=int(f); T=[top(f,j,h) for j in(0,1)]; [cv2.putText(t,f'{f} {n}',(6,24),0,.7,(0,255,255),2) for t,n in zip(T,('side','behind'))]; r.append(np.hstack(T))
    cv2.imwrite(FM[1],np.vstack(r))
    # height of the glass: both views agree best
    for f in(178,184):
        for h in(0,.1,.2,.3,.45,.6):
            a,b=[cv2.GaussianBlur(np.clip(t[...,1].astype(np.float32)-np.maximum(t[...,0],t[...,2]),0,255),(0,0),3) for t in(top(f,0,h),top(f,1,h))]; a[:, :150]=0; m=np.zeros_like(a); m[200:460,120:420]=1; a*=m; b*=m
            s,_=cv2.phaseCorrelate(a,b); c=cv2.matchTemplate(b,a[230:430,160:380],cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(c); print(f,h,'best shift studs',((ml[0]-160)/40,(ml[1]-230)/40),'corr',round(mv,3))
