"""last look at the gait loops: a limb whose step changes suddenly (seam of a direction the film shows for one step only) gets a soft curve over that spot, as short as possible, everything else stays. python kinkfix.py KIND"""
import sys; KF=sys.argv[:]; sys.argv=['x']; from mvloops import *; import pickle, contactfix; from penet import *
THR=dict(Walk=.20,Run=.28,Sprint=.40,Crouch=.22,Climb=.30)
def change(k,Q):
    W,T=world(k,Q); W=np.array(W); T=np.array(T); s=T[:,:,None]+.7*np.swapaxes(W,2,3); v=np.roll(s,-1,0)-s; a=np.linalg.norm(v-np.roll(v,1,0),axis=-1).max(2); return a   # periodic, frame x part
def slotsof(k,p):
    r=FT[k].rig; nr=3+3*r.n; n=r.names[p]
    if p==0: return [3],[0,1,2]
    if k=='R6': return [3+3*p],list(range(nr+3*(p-1),nr+3*p))
    for s in('Left','Right'):
        for ch in(('UpperLeg','LowerLeg','Foot'),('UpperArm','LowerArm','Hand')):
            if n in[s+c for c in ch]: return [3+3*r.idx[s+c] for c in ch],[]
    return [3+3*p],[]
def herm(p0,p1,m0,m1,L,t): u=(t/L)[:,None]; return (2*u**3-3*u**2+1)*p0+(u**3-2*u**2+u)*L*m0+(-2*u**3+3*u**2)*p1+(u**3-u**2)*L*m1
def bridge(Q,c,wl,wr,ro,pl):
    """soft curve from frame c-wl to c+wr (periodic). Right after the seam the film still turns from the direction before, so the curve may reach further into that side"""
    N=len(Q); I=np.arange(c-wl-1,c+wr+2)%N; L=wl+wr; t=np.arange(0,L+1.); O=Q.copy(); J=I[1:-1]
    if pl: Y=Q[np.ix_(I,pl)]; O[np.ix_(J,pl)]=herm(Y[1],Y[-2],Y[1]-Y[0],Y[-1]-Y[-2],L,t)
    for r in ro:
        A=R.from_rotvec(Q[I,r:r+3]); b=A[len(A)//2]; Y=(b.inv()*A).as_rotvec(); O[np.ix_(J,range(r,r+3))]=(b*R.from_rotvec(herm(Y[1],Y[-2],Y[1]-Y[0],Y[-1]-Y[-2],L,t))).as_rotvec()
    return O
if __name__=='__main__':
    for k in KF[1:]:
        for g,th in THR.items():
            p=f'mv/loops_{k}_{g}.pkl'; C=pickle.load(open(p,'rb'))
            for c in C:
                Q=c['Q'].copy(); N=len(Q); a0=change(k,Q).max(); log=[]
                for _ in range(24):
                    a=change(k,Q); i,j=np.unravel_index(a.argmax(),a.shape)
                    if a[i,j]<=th: break
                    ro,pl=slotsof(k,j); ob=lambda a: float((np.maximum(0,a-th*.9)**2).sum())+.2*a.max(); best=(ob(a),None)
                    if FT[k].rig.names[j]=='Head' and k=='R15' and False: break
                    c0=0 if (min(i,N-i)<=4 and g in('Walk','Run','Sprint')) else i   # one-cycle loops: the seam is at frame 0
                    for wl in((1,2,3) if c0==0 and i!=0 or g in('Walk','Run','Sprint') else (1,2,3,5,7)):
                        for wr in range(2,max(4,N//3)):
                            q=bridge(Q,c0,wl,wr,ro,pl); b=change(k,q); f=ob(b)+.010*wl+.003*wr
                            if f<best[0]-.003: best=(f,q,(wl,wr))
                    if best[1] is None: break
                    Q=best[1]; log.append((FT[k].rig.names[j],int(i),best[2]))
                if log:
                    if g in('Walk','Run','Sprint','Crouch'):
                        X=np.concatenate([Q]*3); tr=np.outer(np.arange(3*N)-N,c['dir'])*c['speed']/c['fps']; X[:,0]+=tr[:,0]; X[:,2]+=tr[:,1]; W,T=world(k,X); y=soles(k,W,T)[1].min(1); X[:,1]+=np.maximum(0,-y); O=contactfix.fix(k,X); O[:,0]-=tr[:,0]; O[:,2]-=tr[:,1]; Q=O[N:2*N]
                    c['Q']=Q; c['rep']['seam_softened']=log
                    st=np.linalg.norm(np.diff(feats(k,np.concatenate([Q,Q[:1]])),axis=0),axis=1); c['rep']['seam']=st[-1]; c['rep']['step']=(np.median(st),st.max())
                    print(k,c['name'],'worst change %.2f -> %.2f'%(a0,change(k,Q).max()),log,flush=True)
            pickle.dump(C,open(p,'wb'))
