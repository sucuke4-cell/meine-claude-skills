"""head rotation in the body (HRP) frame from mv/nose_KIND.npy"""
from fullvid import *; from nose import cam
def heads(k,z,W):
    O=np.load(f'mv/nose_{k}.npy'); h=FT[k].rig.idx['Head']; N=len(O); M=np.full((N,3,3),np.nan); RN=.675
    for i,o in enumerate(O):
        if not(o[9]>.3): continue
        v=cam(k,o[0]); x=(o[6]-o[1])/o[5]; y=(o[7]-o[2])/o[5]; n=np.hypot(x,y)
        if n>RN*1.12: continue
        if n>RN*.995: x,y=x*RN*.995/n,y*RN*.995/n
        ray=v.R.T@np.array([(o[1]+868-v.cx)/v.f,(o[2]+18-v.cy)/v.f,1.]); ray/=np.linalg.norm(ray); r=v.R[0]-ray*(v.R[0]@ray); r/=np.linalg.norm(r); d=np.cross(ray,r)
        z_=-np.sqrt(max(1e-6,RN**2-x*x-y*y)); f=(x*r+y*d+z_*ray)/RN; a=np.radians(o[11]); u=np.sin(a)*r-np.cos(a)*d; fz=f@ray
        up=u-ray*(u@f)/fz if abs(fz)>.4 else u-f*(u@f); up/=np.linalg.norm(up); b=-f; M[i]=np.stack([np.cross(up,b),up,b],1)
    return O,M
def ypr(M): return np.degrees(np.stack([np.arctan2(M[:,0,2],M[:,2,2]),-np.arcsin(np.clip(M[:,1,2],-1,1)),np.arctan2(M[:,1,0],M[:,1,1])],1))
if __name__=='__main__':
    for k in('R6','R15'):
        z=loadz(k); W,T=world(k,z['G']); W=np.array(W); h=FT[k].rig.idx['Head']; p=FT[k].rig.par[h]; O,M=heads(k,z,W); ok=~np.isnan(M[:,0,0]); A=ypr(M); B=ypr(W[:,h]); C=ypr(W[:,p])
        print(k,'found',ok.mean().round(3),'  measured yaw/pitch(+down?)/roll  | current | chest   | step median')
        for n,kk in(('Idle',''),('Walk','W'),('Walk','A'),('Walk','D'),('Walk','S'),('Run','W'),('Sprint','W+Sh'),('Crouch','W+Ct'),('Jump','W'),('Climb','W'),('Climb','A'),('Fly',''),('Fly','W'),('Fly','Sp'),('Fly','Ct'),('Fly','W+Sh')):
            m=np.array([any(a<=f<=b for a,b,q,x in TL[k] if q==n and x==kk) for f in O[:,0]]); g=m&ok
            if g.any(): st=np.nanmedian(np.linalg.norm(np.diff(A[m],axis=0),axis=1)); print(f'{n:7}{kk:6}',(g.sum()/m.sum()).round(2),np.median(A[g],0).round(0),A[g].std(0).round(0),'|',np.median(B[g],0).round(0),'|',np.median(C[g],0).round(0),'|',st.round(1))
