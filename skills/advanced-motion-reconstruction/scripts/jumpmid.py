"""limbs that still jump between two frames: new places found from the middle of the good neighbours (all limbs that jump at the same moment together), then the best path of old and new.
python jumpmid.py KIND in.npz out.npz [passes]"""
import sys; JM=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *; from scipy.spatial.transform import Slerp
def rots(names,S,k): return [3+3*S.rig.idx[n] for n in names]
def jobm(a):
    k,i,im,q,qa,qb,w,gs,seed,ex=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.useS=S.useS and ground(C.Z,i); rg=np.random.default_rng(seed+i); S.half=False; sl=[slots(S,k,LIMB[k][g]) for g in gs]; nr=1 if k=='R6' else 3
    def mix(q,w2,which):
        o=q.copy()
        for s in which:
            for j in range(nr): t=s[3*j:3*j+3]; o[t]=Slerp([0,1],R.from_rotvec(np.stack([qa[t],qb[t]])))([w2])[0].as_rotvec()
            if k=='R6': t=s[3:6]; o[t]=qa[t]*(1-w2)+qb[t]*w2
        return o
    S.begin(q,60); whole=q.copy(); whole[:3]=qa[:3]*(1-w)+qb[:3]*w; whole[S.nr:]=qa[S.nr:]*(1-w)+qb[S.nr:]*w
    for b in range(3,S.nr,3): whole[b:b+3]=Slerp([0,1],R.from_rotvec(np.stack([qa[b:b+3],qb[b:b+3]])))([w])[0].as_rotvec()
    W=[]   # the whole figure from the middle of both neighbours
    for e in ([whole] if not ex else [min(ex,key=lambda x:val(S,x,x))]): S.begin(e,60); v,g=search(S,e,rg,1,.10,.04); W.append(g)
    if not gs:
        S.begin(W[0],60); return i,[(val(S,x,x),x) for x in [q]+W]
    mid=mix(q,w,sl); S.begin(mid,60); T=[]
    for w2 in np.clip(np.linspace(w-.35,w+.35,7),0,1): g=mix(q,w2,sl); T.append((val(S,g,g),g))
    if len(sl)>1:   # one after the other too
        for s in sl:
            g=mix(q,w,[s]); T.append((val(S,g,g),g))
    for e in ex:   # what the neighbouring frames found
        g=q.copy()
        for s in sl: g[s]=e[s]
        T.append((val(S,g,g),g))
    pen=lambda g:(.0025 if not ex else .0012)*sum(dist(mid[s],g[s],k) for s in sl); T=sorted([(v+pen(g),g) for v,g in T],key=lambda t:t[0])[:6]; B=list(T)
    for t in range((500 if not ex else 350)*len(sl)):
        g=B[rg.integers(min(8,len(B)))][1].copy(); z=rg.choice([.05,.16,.45,.9]); s=sl[rg.integers(len(sl))]
        for j in range(nr): tt=s[3*j:3*j+3]; g[tt]=(R.from_rotvec(g[tt])*R.from_rotvec(rg.normal(0,1,3)*np.array([.6,.45,.45])*z*(1,.8,.4)[j])).as_rotvec()
        if k=='R6': g[s[3:6]]+=rg.normal(0,1,3)*.35*z
        B.append((val(S,g,g)+pen(g),g)); B=sorted(B,key=lambda t:t[0])[:10]
    v,g=B[0]; S.begin(g,60); v2,g2=search(S,g,rg,1,.05,.02); S.begin(g2,60); L=[(val(S,x,x),x) for x in [q,g2]+W]; return i,L
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out=JM[1:4]; NP=int(JM[4]) if len(JM)>4 else 2; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0)
    r=np.load(src); F=r['fr'].astype(int); Q=r['Q'].copy(); c=r['c'].copy(); S0=MP(k,Z); f0=F[0]; t=time.time(); G=range(len(LIMB[k])); SL=[slots(S0,k,LIMB[k][g]) for g in G]; ALLQ=np.arange(Q.shape[1]); done=set()
    for ps in range(NP):
        J=[]
        for g in G:
            P=Q[:,SL[g]]; d=np.array([dist(P[j],P[j+1],k) for j in range(len(P)-1)]); m=median_filter(d,25); J+=[(int(j),g) for j in np.nonzero(d>np.maximum(24 if k=='R6' else 30,2.2*m))[0]]
        w=R.from_rotvec(Q[:,3:6]); d=np.degrees((w[:-1].inv()*w[1:]).magnitude()); J+=[(int(j),-1) for j in np.nonzero(d>np.maximum(9,3*median_filter(d,25)))[0]]
        J.sort(); SP=[]
        for j,g in J:
            if SP and j-1<=SP[-1][1]-2: SP[-1][1]=max(SP[-1][1],j+3); SP[-1][2].add(g)
            else: SP.append([j-2,j+3,{g}])
        SP=[(max(0,a),min(len(F)-1,b),tuple(sorted(x for x in g if x>=0))) for a,b,g in SP]; SP=[x for x in SP if x[1]-x[0]<=(14 if x[2] else 9) and x not in done]; done|=set(SP); jobs={int(F[j]):(k,int(F[j]),None,Q[j],Q[a],Q[b],(j-a)/(b-a),g,ps*7,[]) for a,b,g in SP for j in range(a+1,b)}; print('pass',ps,len(J),'jumps',len(SP),'spots',len(jobs),'frames',flush=True); R_={}
        for rd in(0,1):   # second round: start from what the frames beside have found
            if rd:
                nx={}
                for a,b,g in SP:
                    for j in range(a+1,b): nx[int(F[j])]=jobs[int(F[j])][:9]+([min(R_[int(F[e])][1:],key=lambda t:t[0])[1] for e in(j-1,j+1) if a<e<b],)
                old={i:R_[i] for i in jobs}; jobs=nx
            with mp.get_context('fork').Pool(4) as p:
                for n,(i,L) in enumerate(p.imap_unordered(jobm,((k,i,im)+jobs[i][3:] for i,im in frames(k,sorted(jobs))))):
                    if rd: L=L+old[i][1:]
                    R_[i]=L
                    if n%200==199: print(rd,n+1,round((time.time()-t)/60,1),'min',flush=True)
        ch=[]
        for a,b,g in SP:
            alls=[SL[x] for x in G]; pen=lambda x,y:sum(.10*min((dist(x[s],y[s],k)/25)**2,7) for s in alls)+.12*min((np.degrees((R.from_rotvec(x[3:6]).inv()*R.from_rotvec(y[3:6])).magnitude())/7)**2,7); L=[[(0,Q[a])]]+[R_[int(F[j])] for j in range(a+1,b)]+[[(0,Q[b])]]; V=[np.array([0.])]; BT=[]
            for n in range(1,len(L)):
                M=np.array([[V[-1][u]+pen(L[n-1][u][1],y) for u in range(len(L[n-1]))] for _,y in L[n]]); BT.append(M.argmin(1)); V.append(M.min(1)+np.array([v for v,_ in L[n]]))
            s=0; path=[0]
            for x in BT[::-1]: s=int(x[s]); path.append(s)
            path=path[::-1]
            for n in range(1,len(L)-1):
                if path[n]: Q[a+n]=L[n][path[n]][1]; ch.append(int(F[a+n]))
        o0=c[np.array(ch)-f0].sum(1).mean()
        with mp.get_context('fork').Pool(4) as p:
            for i,x in p.imap_unordered(jobc,((k,i,im,Q[i-f0]) for i,im in frames(k,sorted(ch)))): c[i-f0]=x
        left=[]
        for g in G:
            P=Q[:,SL[g]]; d=np.array([dist(P[j],P[j+1],k) for j in range(len(P)-1)]); m=median_filter(d,25); left+=[(int(F[j]),LIMB[k][g][0],int(d[j])) for j in np.nonzero(d>np.maximum(24 if k=='R6' else 30,2.2*m))[0]]
        print('changed',len(ch),'frames, cost %.3f -> %.3f'%(o0,c[np.array(ch)-f0].sum(1).mean()),'jumps left',len(left),'over 60:',[x for x in left if x[2]>60],round((time.time()-t)/60,1),'min',flush=True); np.savez(out,fr=F,Q=Q,c=c)
