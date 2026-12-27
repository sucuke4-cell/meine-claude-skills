"""where do the green sparks hang after a hit: film against ours, both views (studs from the hit, in the picture plane). python sparkstat.py dirfx dirclean"""
import sys; SS=sys.argv[:]; sys.argv=['x']; from vfxvid3 import *; from vfx3 import HIT
fx,cl=SS[1],SS[2]; K=np.ones((5,5),np.uint8); ker=np.ones((15,15),np.uint8); X0=None
def green(b): b=b.astype(int); m=(b[...,1]>105)&(b[...,1]>1.55*b[...,2])&(b[...,1]>1.3*b[...,0]); return m
for hi,ages in((0,(9,12,15,18)),(1,(8,11,14)),(2,(9,12,15)),(3,(8,10,12)),(4,(5,)),(5,(7,10,14,18,22))):
    h,c,*_=HIT[hi]
    for j in(0,1):
        r=[[],[]]
        for a in ages:
            n=int(round(h+a))+244*j; A=cv2.imread(f'{fx}/{n:04d}.jpg'); B=cv2.imread(f'{cl}/{n:04d}.jpg')
            if A is None or B is None: continue
            w=A.shape[1]//2; v=V[j]; body=B[:,w:].astype(int); sat=cv2.dilate(((body.max(2)-body.min(2))>70).astype(np.uint8),ker)>0; lab=np.zeros(body.shape[:2],bool); lab[:46]=1; lab[-46:]=1
            for s in(0,1):
                m=green(A[:,s*w:(s+1)*w])&~sat&~lab; nn,L_,st,ce=cv2.connectedComponentsWithStats(m.astype(np.uint8)); p=v.R@(c-v.C); u=np.array([v.f*p[0]/p[2]+v.cx-200,v.f*p[1]/p[2]+v.cy-60])
                for q in range(1,nn):
                    if st[q,4]>=4: r[s].append(np.r_[(ce[q]-u)*p[2]/v.f,st[q,4]])
        o=[]
        for s in(0,1):
            z=np.array(r[s]); z=z[(abs(z[:,0])<5)&(abs(z[:,1])<3.5)] if len(z) else np.zeros((0,3)); 
            o.append(f"{['film','ours'][s]} n/pic {len(z)/len(ages):5.1f} area {np.median(z[:,2]) if len(z) else 0:4.0f}  right {np.mean(z[:,0]) if len(z) else 0:+.2f}±{np.std(z[:,0]) if len(z) else 0:.2f}  up {-np.mean(z[:,1]) if len(z) else 0:+.2f}±{np.std(z[:,1]) if len(z) else 0:.2f}")
        print('hit',hi+1,['side','back'][j],' | '.join(o))
