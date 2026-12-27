"""a half hidden limb jumps between two possible places: find those spots, collect every place the limb takes in the neighbouring frames, search each one in each frame and take the best PATH through time (Viterbi), not the best single picture.
python pathfix.py KIND in.npz out.npz [passes]"""
import sys; PF=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from chjump import *; import chjump
from scipy.ndimage import median_filter
def slots(S,k,names): 
    ks=[S.rig.idx[n] for n in names]; o=[x for kk in ks for x in range(3+3*kk,6+3*kk)]
    return np.array(o+(list(range(S.nr+3*(ks[0]-1),S.nr+3*ks[0])) if k=='R6' else []))
def dist(a,b,k):
    """how far a limb pose is from another one, degrees"""
    n=1 if k=='R6' else 3; w=(1.,.7,.3); d=0.
    for j in range(n): d+=(w[j]*np.degrees((R.from_rotvec(a[3*j:3*j+3]).inv()*R.from_rotvec(b[3*j:3*j+3])).magnitude()))**2
    if k=='R6': d+=(35*np.linalg.norm(a[3:]-b[3:]))**2
    return np.sqrt(d)
def jobp(a):
    k,i,im,q,todo,seed=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.useS=S.useS and ground(C.Z,i); rng=np.random.default_rng(seed+i); out={}
    for g,cs in todo.items():
        sl=slots(S,k,LIMB[k][g]); L=[]
        for n,c in enumerate(cs):
            o=q.copy(); o[sl]=c; S.begin(o,60); S.half=True; v,o=limb(S,o,LIMB[k][g],rng,.16 if n else .06,.07,9,6); S.half=False; S.begin(o,60); L.append((val(S,o,o),o[sl]))
        out[g]=L
    return i,out
def jobc(a):
    k,i,im,q=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.begin(q,60); S.half=False; return i,S.ch(q)
def spots(P,F,k):
    """P frames x limb values -> list of (first,last)"""
    d=np.array([dist(P[j],P[j+1],k) for j in range(len(P)-1)]); m=median_filter(d,25); b=np.nonzero((d>np.maximum(24 if k=='R6' else 28,2.6*m)))[0]; I=[]
    for j in b:
        lo,hi=max(0,j-6),min(len(P)-1,j+7)
        if I and lo<=I[-1][1]+2: I[-1][1]=hi
        else: I.append([lo,hi])
    return I,b
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out=PF[1:4]; NP=int(PF[4]) if len(PF)>4 else 2; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0)
    r=np.load(src); F=r['fr'].astype(int); Q=r['Q'].copy(); c=r['c'].copy(); S0=MP(k,Z); f0=F[0]; assert (np.diff(F)==1).all(); t=time.time()
    for ps in range(NP):
        jobs={}; spans=[]
        for g,names in enumerate(LIMB[k]):
            sl=slots(S0,k,names); P=Q[:,sl]; I,b=spots(P,F,k); print('pass',ps,names[0],len(b),'jumps in',len(I),'spots',flush=True)
            for lo,hi in I:
                if hi-lo<4: continue
                spans.append((g,lo,hi))
                for j in range(lo,hi+1):
                    cs=[P[j]]
                    for d in range(1,13):
                        for e in(j-d,j+d):
                            if 0<=e<len(P) and all(dist(P[e],x,k)>17 for x in cs) and len(cs)<6: cs.append(P[e])
                    w=(j-lo)/(hi-lo); mid=np.concatenate([(R.from_rotvec(P[lo][3*x:3*x+3])*R.from_rotvec(w*(R.from_rotvec(P[lo][3*x:3*x+3]).inv()*R.from_rotvec(P[hi][3*x:3*x+3])).as_rotvec())).as_rotvec() for x in range(1 if k=='R6' else 3)]+([P[lo][3:]*(1-w)+P[hi][3:]*w] if k=='R6' else []))
                    if hi-lo<26 and all(dist(mid,x,k)>14 for x in cs): cs.append(mid)
                    jobs.setdefault(int(F[j]),{})[g]=cs
        if not jobs: break
        FR=sorted(jobs); print(len(FR),'frames',flush=True); R_={}
        with mp.get_context('fork').Pool(4) as p:
            for n,(i,o) in enumerate(p.imap_unordered(jobp,((k,i,im,Q[i-f0],jobs[i],ps) for i,im in frames(k,FR)))):
                R_[i]=o
                if n%200==199: print(n+1,round((time.time()-t)/60,1),'min',flush=True)
        ch=set()
        for g,lo,hi in spans:
            sl=slots(S0,k,LIMB[k][g]); L=[R_[int(F[j])][g] for j in range(lo,hi+1)]; own=Q[lo:hi+1][:,sl].copy()
            pen=lambda a,b: .16*min((dist(a,b,k)/25)**2,7)
            V=[np.array([v+pen(own[0],x)*2 for v,x in L[0]])]; B=[]
            for n in range(1,len(L)):
                M=np.array([[V[-1][a]+pen(L[n-1][a][1],x) for a in range(len(L[n-1]))] for _,x in L[n]]); B.append(M.argmin(1)); V.append(M.min(1)+np.array([v for v,_ in L[n]]))
            V[-1]=V[-1]+np.array([2*pen(own[-1],x) for _,x in L[-1]]); s=int(V[-1].argmin()); path=[s]
            for b in B[::-1]: s=int(b[s]); path.append(s)
            path=path[::-1]
            for n,s in enumerate(path):
                if dist(L[n][s][1],own[n],k)>3 : Q[lo+n,sl]=L[n][s][1]; ch.add(int(F[lo+n]))
        ch=sorted(ch); o0=c[np.array(ch)-f0].sum(1).mean()
        with mp.get_context('fork').Pool(4) as p:
            for i,x in p.imap_unordered(jobc,((k,i,im,Q[i-f0]) for i,im in frames(k,ch))): c[i-f0]=x
        print('changed',len(ch),'frames, cost %.3f -> %.3f'%(o0,c[np.array(ch)-f0].sum(1).mean()),round((time.time()-t)/60,1),'min',flush=True); np.savez(out,fr=F,Q=Q,c=c)
    for g,names in enumerate(LIMB[k]): I,b=spots(Q[:,slots(S0,k,names)],F,k); print('left',names[0],[int(F[x+1]) for x in b])
