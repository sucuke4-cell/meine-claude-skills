"""short loss next to the wall: interpolation between two safe frames, refined on the big camera only (the small one is swinging). python bridge.py KIND a b"""
import sys; from solver import *; from mv_gap import mix; from mvplot import load,climbing
kind,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); CLIMB[0]=climbing(kind,(a+b)//2); D=load(kind); S=Solver(kind); A,B=D[a][1:-4],D[b][1:-4]; cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a+1); res=[]; prev=None
for i in range(a+1,b):
    S.setframe(half(cap.read()[1],kind)); m=mix(S,A,B,(i-a)/(b-a)); best=(1e9,None)
    for q in [m]+([prev] if prev is not None else []):
        n,c=S.fit([S.rescale(q)],insetOn=False,levels=((.25,2.,6),(.5,.9,5))); d=np.linalg.norm(S.diff(n,m)[3:S.nr]); c_=c+12*max(0,d-1.); 
        if c_<best[0]: best=(c_,n,c)
    prev=best[1]; res.append(np.r_[i,best[1],S.off,best[2]]); print(i,round(best[2]),'was',round(D[i][-1]),end=' | ',flush=True)
np.save(f'mv/{kind}_c_{a+1}_{b-1}.npy',np.array(res)); print()
