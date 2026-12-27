"""kick film: 1. which film frames are repeated (capture stutter)? 2. best time shift of our track against every film frame (both views). python kicktime.py track.npy [raw]"""
import sys; KT=sys.argv[:]; sys.argv=['x']; from fit import *; import multiprocessing as mp
F=Fitter('R15'); V=kick_views(); from scipy.spatial.transform import Slerp
def load(f): a=np.load(f); return a[:,1:-1] if a.shape[1]==50 else a
def at(Q,t):
    t=float(np.clip(t,0,len(Q)-1)); j=min(int(t),len(Q)-2); f=t-j; return F.retract(Q[j],F.diff(Q[j+1],Q[j])*f)
CHW=np.array([1,1,1,1,1,.35,.6],np.float32); SH=np.arange(-1.5,1.51,.25)
def box(q,v): 
    W,T=F.fk(q); p=(T-v.C)@v.R.T; u=np.c_[p[:,0]/p[:,2]*v.f+v.cx,p[:,1]/p[:,2]*v.f+v.cy]; lo=np.clip(u.min(0)-90,0,[1279,719]).astype(int)//4*4; hi=np.clip(u.max(0)+90,0,[1280,720]).astype(int)//4*4; return (int(lo[0]),int(lo[1]),int(hi[0]-lo[0]),int(hi[1]-lo[1]))
def one(i):
    r=[]
    for j in(0,1):
        im=cv2.imread(f'frames/k/{i+244*j:04d}.png'); b=box(Q[i],V[j]); O=[F.obs(im,V[j],b,.5,1.)]; r.append([F.cost(at(Q,i+d),[(V[j],b)],O,.5,1.,(),CHW) for d in SH])
    return i,np.array(r)
if __name__=='__main__':
    Q=load(KT[1]); P=None; dup=[[],[]]
    for j in(0,1):
        for i in range(244):
            g=cv2.imread(f'frames/k/{i+244*j:04d}.png')[60:]
            if i and np.abs(g.astype(int)-P).mean()<.35: dup[j].append(i)
            P=g.astype(int)
    print('repeated film frames side',[x for x in dup[0] if x<200],'\n behind',[x for x in dup[1] if x<200])
    with mp.Pool(3) as p: R_=dict(p.imap_unordered(one,range(2,200)))
    A=np.array([R_[i] for i in range(2,200)]); np.save('out/kt_'+KT[1].split('/')[-1],A); S=A.sum(1); b=S.argmin(1); z=len(SH)//2; g=S[:,z]-S.min(1)
    print('mean cost',S[:,z].mean().round(1),'best possible',S.min(1).mean().round(1)); print('frames with a clear shift (frame,shift,gain %):',[(i+2,float(SH[b[i]]),round(100*g[i]/S[i,z])) for i in range(198) if abs(SH[b[i]])>=.5 and g[i]>.04*S[i,z]])
