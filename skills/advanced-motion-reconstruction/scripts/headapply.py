"""puts the MEASURED head direction (nose.py) into mv/full_KIND.npz and into every loop. python headapply.py  (always starts from mv/old/nohead, so it can be repeated)
yaw: relative to the running median (the small camera is not at exactly the same angle everywhere; the head looks straight ahead on average); pitch: idle = level; roll: only what is clearly there (contour angle is noisy)
no nose (hidden by an arm, turned away): gaps < 16 frames interpolated, longer ones from the relation between head and chest of the same kind of move"""
import sys; KA=[x for x in sys.argv[1:] if x in('R6','R15')]
from headdir import *; import pickle,glob; from mvclean import feats
from scipy.ndimage import median_filter,gaussian_filter1d
D='mv/old/nohead/'; MOV=('Idle','Turn','Walk','Run','Sprint','Jump','Land','Stop','Dash','Crouch','Climb','Fall','Fly')
def euler(a): y,p,r=np.radians(a).T; return (R.from_euler('Y',y[:,None])*R.from_euler('X',p[:,None])*R.from_euler('Z',r[:,None]))   # yaw, pitch (+ = up), roll
def reg(W,p): U=W[:,p,:,1]; F=-W[:,p,:,2]; y=np.degrees(np.arctan2(-F[:,0],-F[:,2])); return np.stack([np.ones(len(W)),np.degrees(U[:,2]),np.degrees(U[:,0]),np.clip(y,-50,50)],1)
def fit(X,Y,lam=(.0,60,60,60)): 
    m=~np.isnan(Y[:,0]); A=X[m]; 
    if m.sum()<8: return None
    B=np.linalg.solve(A.T@A+np.diag(lam)*max(1,m.sum()/8),A.T@Y[m]); e=np.abs(Y[m]-A@B).max(1)<25; A=A[e]; return np.linalg.solve(A.T@A+np.diag(lam)*max(1,m.sum()/8),A.T@Y[m][e])
def corr(k,A,fr):
    """fixed error of the nose measurement, found on our own pictures with a known head (nosecal.py)"""
    B=np.load(f'fit/nosecal_{k}.npz')['B']; C=np.load('fit/campath.npy')[0 if k=='R6' else 1][fr.astype(int)]; X=A; Q=np.stack([np.ones(len(X)),X[:,0]/30,X[:,1]/30,X[:,2]/30,C/40,(C/40)**2,X[:,0]*X[:,1]/900,X[:,0]*C/1200],1); return A+Q@B
def measured(k,z,W):
    """the small camera is calibrated on the place, so the head direction is absolute (first version: relative to its running median, mv/old/headapply_v1.py)"""
    O,M=heads(k,z,W); fr=O[:,0]; A=corr(k,ypr(M),fr); ok=~np.isnan(A[:,0]); C=np.load('fit/campath.npy')[0 if k=='R6' else 1][fr.astype(int)]; ok&=(O[:,8]>(26 if k=='R6' else 26))&(np.abs(A[:,0])<65)
    i=np.nonzero(ok)[0]; bad=np.zeros(len(A),bool)
    for c in range(3): m=median_filter(A[i,c],9); bad[i]|=np.abs(A[i,c]-m)>(12,12,16)[c]
    ok&=~bad; A[~ok]=np.nan; tl=[next(((q,x) for a,b,q,x in TL[k] if a<=q_<=b),('','')) for q_ in fr]
    side_=C<-40; ok&=~(side_&(O[:,8]<40)); A[~ok]=np.nan   # climbing from the side: the nose is only a thin line there
    return A,ok
def measured2(k,z,W):
    """new since 27.12.: direction from the neck point of the body and the nose alone (nosesolve.py), the head outline is not used any more for yaw and pitch"""
    q=np.load(f'mv/nosesolve_{k}.npz'); A=q['A'].copy(); ok=q['ok'].copy(); i=np.nonzero(ok)[0]; bad=np.zeros(len(A),bool)
    for c in range(3): m=median_filter(A[i,c],9); bad[i]|=np.abs(A[i,c]-m)>(12,12,16)[c]
    ok&=~bad; A[~ok]=np.nan; return A,ok
def limit(E): return np.stack([np.clip(E[:,0],-50,50),np.clip(E[:,1],-65,45),np.clip(E[:,2],-40,40)],1)
def resid(k,c,z,D,fr):
    """what the head does in the film beyond the simple relation to the chest, sorted into the phases of the loop"""
    a,b=c['src']; N=len(c['Q']); T=c['rep'].get('period',N); I=np.arange(a+(8 if c['name'].split('_')[0] in('Walk','Run','Sprint','Crouch') else 0),b+1); f0=int(fr[0]); o=np.zeros((N,3)); 
    if len(I)<12: return o
    fl=feats(k,c['Q']); F=feats(k,z['G'][I-f0]); e=[np.median(np.linalg.norm(fl[(np.round((I-a)*N/T+s)%N).astype(int)]-F,axis=1)) for s in range(N)]; s=int(np.argmin(e))
    if min(e)>.45: return o
    p=(np.round((I-a)*N/T+s)%N).astype(int); w=np.zeros(N); d=np.clip(D[I-f0],-20,20); np.add.at(o,p,d); np.add.at(w,p,1.); g=lambda v:gaussian_filter1d(v,2.5,axis=0,mode='wrap'); return g(o)/(g(w)[:,None]+.15)
rep={}
if __name__=='__main__':
    for k in(KA or('R6','R15')):
        z=dict(np.load(D+f'full_{k}.npz')); G=z['G']; W,T=world(k,G); W=np.array(W); h=FT[k].rig.idx['Head']; p=FT[k].rig.par[h]; A,ok=measured2(k,z,W); X=reg(W,p); fr=z['fr'].astype(int); lab=np.array([next((q for a,b,q,_ in TL[k] if a<=f<=b),'') for f in fr])
        ALL=fit(X,A); F=X@ALL
        for m in MOV:
            s=lab==m; B=fit(X[s],A[s]); 
            if B is not None and (ok&s).sum()>40: F[s]=X[s]@B
        F=np.stack([gaussian_filter1d(F[:,c],3) for c in range(3)],1); i=np.nonzero(ok)[0]; n=np.arange(len(A)); I=np.stack([np.interp(n,i,A[i,c]) for c in range(3)],1)
        # gaps
        prv=np.maximum.accumulate(np.where(ok,n,-9999)); nxt=np.minimum.accumulate(np.where(ok,n,99999)[::-1])[::-1]; gap=nxt-prv; d=np.minimum(n-prv,nxt-n); w=np.where(gap<16,0.,np.clip(d/8,0,1)); w=w*w*(3-2*w)
        I=np.where((gap>=16)[:,None],np.where((n-prv<=nxt-n)[:,None],A[np.clip(prv,0,len(A)-1)],A[np.clip(nxt,0,len(A)-1)]),I); I=np.where(np.isnan(I),F,I); E=I*(1-w[:,None])+F*w[:,None]; E=limit(np.stack([gaussian_filter1d(E[:,c],2.) for c in range(3)],1))
        Hd=euler(E); L=R.from_matrix(W[:,p]).inv()*Hd; old=R.from_matrix(W[:,h]); ch=np.degrees((old.inv()*Hd).magnitude()); G=G.copy(); G[:,3+3*h:6+3*h]=L.as_rotvec(); z['G']=G; np.savez(f'mv/full_{k}.npz',**z)
        st=np.degrees((Hd[:-1].inv()*Hd[1:]).magnitude()); na=np.degrees(L.magnitude()); print(k,'measured frames',ok.mean().round(3),'from chest relation',(w>.5).mean().round(3),'| change to before median/p95',np.percentile(ch,[50,95]).round(1),'| largest turn per frame',st.max().round(1),'at',fr[st.argmax()],'| neck angle max',na.max().round(0),'at',fr[na.argmax()])
        for pth in sorted(glob.glob(D+f'loops_{k}_*.pkl')):
            C=pickle.load(open(pth,'rb'))
            for c in C:
                a,b=c['src']; s=(fr>=a)&(fr<=b); Wq,_=world(k,c['Q']); Wq=np.array(Wq); q=reg(Wq,p); B=fit(X[s],E[s]); e=limit(q@B+resid(k,c,z,E-X@B,fr)); e[:,0]-=e[:,0].mean() if not c['name'].startswith('Climb') else 0; Q=c['Q'].copy(); Q[:,3+3*h:6+3*h]=(R.from_matrix(Wq[:,p]).inv()*euler(e)).as_rotvec(); c['Q']=Q; rep[k,c['name']]=e.mean(0).round(0)
            pickle.dump(C,open('mv/'+pth.split('/')[-1],'wb'))
        print({n[1]:v.tolist() for n,v in rep.items() if n[0]==k})
