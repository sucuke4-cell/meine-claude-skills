# ruhig.py <mocap> <seconds> <max yaw> clip...: calm windows: how far the hips turn, how far the hands travel, how high they are
import sys, glob, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bvh
M,W,Y=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); out=[]
for c in sys.argv[4:]:
    b=bvh.load(f'{M}/{c}.bvh'); P=b.P; f=b.fps; j=b.j
    n=[x for x in b.names]; L,R='LeftUpLeg','RightUpLeg'
    h=P[:,j(L)]-P[:,j(R)]; y=np.degrees(np.unwrap(np.arctan2(h[:,0],h[:,2]))); H=P[:,j('Head'),1].max()-P[:,:,1].min()
    hl,hr=[ (P[:,j(k)]-P[:,j('Hips')])/H for k in ('LeftHand','RightHand')]
    w=int(W*f)
    for a in range(0,len(P)-w,int(.25*f)):
        s=slice(a,a+w,max(1,int(f/30))); r=np.ptp(y[s])
        if r>Y: continue
        tl,tr=[np.abs(np.linalg.norm(np.diff(q[s],axis=0),axis=1)).sum() for q in (hl,hr)]; vm=max(np.linalg.norm(np.diff(q[s],axis=0),axis=1).max()*30 for q in (hl,hr))
        hip=np.linalg.norm(np.diff(P[s][:,j('Hips')],axis=0),axis=1).sum()/H
        out.append((c,round(a/f,2),round(r),round(tl,2),round(tr,2),round(vm,2),round(hl[s][:,1].mean(),2),round(hr[s][:,1].mean(),2),round(np.abs(hl[s][:,[0,2]]).max(),2),round(hip,2)))
print('clip start yaw pathL pathR vmax heightL heightR wideL hipway')
last=None
for o in sorted(out,key=lambda o:(o[0],o[1])):
    if last and last[0]==o[0] and o[1]-last[1]<.6: continue
    last=o; print(*o)
