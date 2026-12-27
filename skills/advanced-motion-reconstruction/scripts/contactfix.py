"""last foot pass on world-space poses: the sole corner that carries the weight stays where it is (rolling heel->toe is allowed); a foot that skims the floor while it still swings gets a little clearance.
fix(kind,Q,mask) -> Q ; python contactfix.py KIND treats the loops, mvfull uses it for the whole take"""
from penet import *; from mvloops import spans,FEET; import render as rd; import footlock as fl
C0=np.unique(np.array(rd.C,float).reshape(-1,3),axis=0); C0=C0*(1 if abs(C0).max()<.6 else .5)
def corners(kind,Q,nm):
    r=FT[kind].rig; k=r.idx[nm]; W,T=world(kind,Q); return np.einsum('fij,pj->fpi',np.array(W)[:,k],C0*r.size[k])+np.array(T)[:,None,k]
def carry(C):
    """movement of the carrying corner per frame step (x,z)"""
    d=np.zeros((len(C),2)); low=C[:,:,1]
    for i in range(len(C)-1): j=np.argmin(low[i]+low[i+1]); d[i]=(C[i+1,j]-C[i,j])[[0,2]]
    return d
def move(kind,q,nm,off):
    q=q.copy()
    if kind=='R6': F=FT[kind]; k=F.rig.idx[nm]; W,T=F.fk(q); j=F.nr+3*(k-1); q[j:j+3]+=W[F.rig.par[k]].T@off; return q
    if KEEP: from legkeep import keepleg; q[:48]=keepleg(q[:48],nm[:-4],np.asarray(off,float)); return q
    q0=q[:3+45]; W,T=fl.fk(q0); k=fl.r.idx[nm]; so=T[k]-W[k]@[0,.15,0]+off; s=nm[:-4]; q[:48]=fl.solve_leg(q0,s,so,W[k],None) if PV is None else fl.solve_leg(q0,s,so,W[k],PV); return q
PV=None; import os; CUT=float(os.environ.get('CUT','.14')); KEEP=os.environ.get('LEGKEEP','1')=='1'   # 1: the leg keeps its measured twist, 0: old pure hinge
def fix(kind,Q,mask=None,vmax=.055,clear=.045,ease=5,h=.03,minlen=3):
    global PV
    Q=Q.copy(); N=len(Q); rep=[]
    for nm in FEET[kind]:
        poles=fl.poles(Q[:,:48],nm[:-4]) if kind=='R15' else None
        for it in range(2):
            C=corners(kind,Q,nm); low=C[:,:,1].min(1); on=low<h
            if mask is not None: on&=mask
            d=carry(C); sp=np.linalg.norm(d,axis=1); off=np.zeros((N,3)); w=np.zeros(N); still=on&(np.minimum(sp,np.r_[sp[:1],sp[:-1]])<vmax); core=np.zeros(N,bool)
            for a,b in spans(still,minlen,1):
                s=np.vstack([[0,0],np.cumsum(d[a:b],0)]); s-=np.median(s,0)
                # a contact that would need a long correction is cut
                while len(s)>minlen and np.linalg.norm(s,axis=1).max()>CUT:
                    if np.linalg.norm(s[0])>np.linalg.norm(s[-1]): s=s[1:]; a+=1
                    else: s=s[:-1]; b-=1
                    s=s-np.median(s,0)
                core[a:b+1]=True; off[a:b+1,0]=-s[:,0]; off[a:b+1,2]=-s[:,1]; off[a:b+1,1]=-low[a:b+1]; w[a:b+1]=1
                for x in range(1,ease+1):
                    e=1-x/(ease+1); e=e*e*(3-2*e)
                    for i,i0 in((a-x,a),(b+x,b)):
                        if 0<=i<N and w[i]<e: w[i]=e; off[i]=off[i0]*e
            lift=np.where(on&~core,np.maximum(0,clear-low),0); # clearance grows with the distance to the contact
            lift=gaussian_filter1d(np.maximum.reduce([np.roll(lift,x) for x in(-1,0,1)]),1.)*(~core); off[:,1]=np.where(core,off[:,1],np.maximum(off[:,1],lift))
            for i in np.nonzero(np.linalg.norm(off,axis=1)>1e-4)[0]:
                PV=None if poles is None else poles[i]; Q[i]=move(kind,Q[i],nm,off[i])
    PV=None; return Q
from scipy.ndimage import gaussian_filter1d
if __name__=='__main__':
    for k in sys.argv[1:]:
        for g in('Walk','Run','Sprint','Crouch'):
            p=f'mv/loops_{k}_{g}.pkl'; C=pickle.load(open(p,'rb'))
            for c in C:
                Q=np.concatenate([c['Q']]*3); N=len(c['Q']); tr=np.outer(np.arange(3*N)-N,c['dir'])*c['speed']/c['fps']; Q[:,0]+=tr[:,0]; Q[:,2]+=tr[:,1]; O=fix(k,Q); O[:,0]-=tr[:,0]; O[:,2]-=tr[:,1]; c['Q']=O[N:2*N]
            pickle.dump(C,open(p,'wb'))
