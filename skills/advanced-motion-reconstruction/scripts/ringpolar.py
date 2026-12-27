"""film ring frames unrolled: columns = angle, rows = radius, for a ring plane (centre, tilt). A ring lies in the plane when its band is a straight line in BOTH views.  ringpolar.py out.jpg cx,cy,cz,tiltx,tiltz f1,f2"""
import sys; RP=sys.argv[:]; sys.argv=['x']
from fit import *; from kworld import *; V=kick_views(); RR_=np.linspace(2.5,9.5,281); AA_=np.linspace(-180,180,720,endpoint=False); IM={}
def film(i,j):
    if (i,j) not in IM: IM[i,j]=cv2.imread(f'frames/k/{i+244*j:04d}.png').astype(np.float32)/255
    return IM[i,j]
def basis(p): M=R.from_euler('xz',[p[3],p[4]]).as_matrix(); return M@[1,0,0],M@[0,0,1]
def polar(i,j,p,img=None):
    e,f=basis(p); a=np.radians(AA_); P=np.array(p[:3])+RR_[:,None,None]*(np.cos(a)[None,:,None]*e+np.sin(a)[None,:,None]*f); v=wv(V[j],i,SHK[i,j]); q=(P-np.ravel(v.C))@v.R.T; u=(q[...,0]/q[...,2]*v.f+v.cx).astype(np.float32); w=(q[...,1]/q[...,2]*v.f+v.cy).astype(np.float32); u[q[...,2]<.5]=-99
    return cv2.remap(film(i,j) if img is None else img,u,w,cv2.INTER_LINEAR)
if __name__=='__main__':
    p=[float(x) for x in RP[2].split(',')]; p[3:]=np.radians(p[3:]); r=[]
    for f in RP[3].split(','):
        T=[np.clip(polar(int(f),j,p)*255,0,255).astype(np.uint8) for j in(0,1)]
        for t,n in zip(T,('side','behind')):
            for q in range(3,10): cv2.line(t,(0,int((q-2.5)*40)),(10,int((q-2.5)*40)),(0,200,255),2)
            for q in(5,6,7): cv2.line(t,(0,int((q-2.5)*40)),(720,int((q-2.5)*40)),(0,0,255) if q==5 else (0,160,255),1)
            cv2.putText(t,f'{f} {n}',(14,24),0,.7,(0,255,255),2)
        r.append(np.hstack(T))
    cv2.imwrite(RP[1],np.vstack(r))
