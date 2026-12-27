"""gait loop from ONE step of the film whose first frames still turn from the direction before. The film frames stay, only the difference between start and end of the step is spread softly over the first frames (offset closure, no cross-fade between two different poses). python seamloop.py KIND"""
import sys; SL=sys.argv[:]; sys.argv=['x']; from kinkfix import *; from mvloop2 import *  # floorshift etc.
import loopcost
from scipy.spatial.transform import Slerp
def at(Q,x,rots,pl):
    a=np.clip(np.floor(x).astype(int),0,len(Q)-2); u=x-a; O=Q[a]*(1-u[:,None])+Q[a+1]*u[:,None]
    for r in rots: A=R.from_rotvec(Q[a,r:r+3]); O[:,r:r+3]=(A*R.from_rotvec((A.inv()*R.from_rotvec(Q[a+1,r:r+3])).as_rotvec()*u[:,None])).as_rotvec()
    return O
def make(k,c,tau,z):
    a,b=c['src']; f0=int(z['fr'][0]); N=len(c['Q']); T=c['rep'].get('period',N); X=z['G'][a-f0:b-f0+1]; n=FT[k].rig.n; rots=[3+3*j for j in range(n)]; pl=[j for j in range(X.shape[1]) if not 3<=j<3+3*n]
    E=int(np.floor((len(X)-1-T)*N/T)); t=np.arange(N+E+1)*T/N; S=at(X,t,rots,pl)   # phases 0..N+E, E = how far the step reaches over one cycle
    if E<0: return None
    O=S[:N].copy(); H=tau-E; s=np.arange(N,dtype=float)
    def corr(D):   # D: difference (end - start) at phases 0..E -> soft way back to zero at tau
        o=np.zeros((N,D.shape[1])); o[:E+1]=D; m0=(D[E]-D[max(0,E-2)])/max(1,min(E,2)) if E>0 else -.8*D[0]/tau; g=np.arange(E+1,tau); o[g]=herm(D[E],0*D[E],np.clip(m0,-.12,.12),0*m0,H,(g-E).astype(float)); return o
    if pl: O[:,pl]+=corr(S[N:N+E+1][:,pl]-S[:E+1][:,pl])
    for r in rots:
        D=(R.from_rotvec(S[:E+1,r:r+3]).inv()*R.from_rotvec(S[N:N+E+1,r:r+3])).as_rotvec(); O[:,r:r+3]=(R.from_rotvec(O[:,r:r+3])*R.from_rotvec(corr(D))).as_rotvec()
    return O
def feetfix(k,c,Q):
    N=len(Q); X=np.concatenate([Q]*3); tr=np.outer(np.arange(3*N)-N,c['dir'])*c['speed']/c['fps']; X[:,0]+=tr[:,0]; X[:,2]+=tr[:,1]; W,T=world(k,X); y=soles(k,W,T)[1].min(1); X[:,1]+=np.maximum(0,-y); O=contactfix.fix(k,X); O[:,0]-=tr[:,0]; O[:,2]-=tr[:,1]; return O[N:2*N]
if __name__=='__main__':
    for k in SL[1:]:
        z=dict(np.load(f'mv/full_{k}.npz'))
        for g in('Walk','Run','Sprint'):
            p=f'mv/loops_{k}_{g}.pkl'; C=pickle.load(open(p,'rb')); th=THR[g]
            for c in C:
                a0=change(k,c['Q']); 
                if a0.max()<=th or c['src'][1]-c['src'][0]>1.6*len(c['Q']): continue
                ob=lambda a: float((np.maximum(0,a-th*.9)**2).sum())+.2*a.max(); own=loopcost.cost(c,2,8); L=[]
                for tau in(8,10,12,14,16):
                    if tau>.5*len(c['Q'])+1: continue
                    Q=make(k,c,tau,z)
                    if Q is None: continue
                    Q=feetfix(k,c,Q); a=change(k,Q); x=loopcost.cost(dict(c,Q=Q),2,8); L.append((ob(a)+(.25*max(0,x-own)-.12*min(1.2,max(0,own-x)))+.002*tau,tau,Q,a.max(),x))
                if not L: print(k,c['name'],'no overlap'); continue
                b=min(L,key=lambda t:t[0]); ok=b[0]<ob(a0)
                print(k,c['name'],'worst change %.2f -> %.2f'%(a0.max(),b[3]),'picture %.2f -> %.2f'%(own,b[4]),'tau',b[1],'taken' if ok else 'kept',[(t[1],round(float(t[3]),2),round(t[4],2)) for t in L],flush=True)
                if ok: c['Q']=b[2]; c['rep']['method']='one step, offset closed'; c['rep']['tau']=b[1]; st=np.linalg.norm(np.diff(feats(k,np.concatenate([c['Q'],c['Q'][:1]])),axis=0),axis=1); c['rep']['seam']=st[-1]; c['rep']['step']=(np.median(st),st.max())
            pickle.dump(C,open(p,'wb'))
