"""a limb was lost for a longer time: follow it frame by frame from the last good frame (forwards) and from the first good one after (backwards), then the best path of old, forward and backward.
python trackfix.py KIND in.npz out.npz '[(lo,hi,["Left Leg"]),...]'    lo and hi are good frames"""
import sys; TF=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *
def follow(a):
    k,fr,q0,Qo,limbs,seed,n=a; S=MP(k,C.Z); rg=np.random.default_rng(seed); ims=dict(frames(k,sorted(fr))); O={}; sl=[slots(S,k,x) for x in LIMB[k] if x[0] in limbs]; nr=1 if k=='R6' else 3; prev=q0; pp=None
    for i in fr:
        q=Qo[i].copy(); S.at(ims[i],i,RA.u_(k,i),ground(C.Z,i),0.); S.useS=S.useS and ground(C.Z,i); S.half=False
        st=[]
        for base in(q,conv(C.Z,prev,i-(1 if fr[-1]>fr[0] else -1),i)):
            g=base.copy()
            for s in sl: g[s]=prev[s]
            st.append(g)
            if pp is not None:   # same speed as before
                h=g.copy()
                for s in sl:
                    for j in range(nr): t=s[3*j:3*j+3]; h[t]=(R.from_rotvec(prev[t])*(R.from_rotvec(pp[t]).inv()*R.from_rotvec(prev[t]))).as_rotvec()
                    if k=='R6': t=s[3:6]; h[t]=2*prev[t]-pp[t]
                st.append(h)
        S.begin(st[0],60); pen=lambda g:.0022*sum(dist(prev[s],g[s],k) for s in sl); B=sorted([(val(S,g,g)+pen(g),g) for g in st],key=lambda t:t[0])
        for t in range(n*len(sl)):
            g=B[rg.integers(min(5,len(B)))][1].copy(); z=rg.choice([.04,.12,.3]); s=sl[rg.integers(len(sl))]
            for j in range(nr): tt=s[3*j:3*j+3]; g[tt]=(R.from_rotvec(g[tt])*R.from_rotvec(rg.normal(0,1,3)*np.array([.6,.45,.45])*z*(1,.8,.4)[j])).as_rotvec()
            if k=='R6': g[s[3:6]]+=rg.normal(0,1,3)*.3*z
            B.append((val(S,g,g)+pen(g),g)); B=sorted(B,key=lambda t:t[0])[:10]
        g=B[0][1]; S.begin(g,60); v,g=search(S,g,rg,1,.06,.03); S.begin(g,60); O[i]=(val(S,g,g),g); pp,prev=prev,g
        S.begin(q,60); O[-i]=val(S,q,q)
    return O
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out,what=TF[1:5]; n=int(TF[5]) if len(TF)>5 else 500; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); F=r['fr'].astype(int); Q=r['Q'].copy(); c=r['c'].copy(); f0=F[0]; S0=MP(k,Z); t=time.time(); J=[]; W=eval(what)
    for lo,hi,l in W:
        Qo={i:Q[i-f0] for i in range(lo,hi+1)}
        for fr,q in((list(range(lo+1,hi)),Q[lo-f0]),(list(range(hi-1,lo,-1)),Q[hi-f0])): J.append((k,fr,q,Qo,l,lo,n))
    with mp.get_context('fork').Pool(4) as p: O=p.map(follow,J,chunksize=1)
    alls=[slots(S0,k,x) for x in LIMB[k]]; pen=lambda x,y:sum(.10*min((dist(x[s],y[s],k)/25)**2,7) for s in alls)+.12*min((np.degrees((R.from_rotvec(x[3:6]).inv()*R.from_rotvec(y[3:6])).magnitude())/7)**2,7)
    for w,(lo,hi,l) in enumerate(W):
        A,B=O[2*w],O[2*w+1]; L=[[(0,Q[lo-f0])]]+[[(A[-i],Q[i-f0]),A[i],B[i]] for i in range(lo+1,hi)]+[[(0,Q[hi-f0])]]; V=np.array([0.]); BT=[]
        for m in range(1,len(L)): M=np.array([[V[u]+pen(L[m-1][u][1],y) for u in range(len(L[m-1]))] for _,y in L[m]]); BT.append(M.argmin(1)); V=M.min(1)+np.array([v for v,_ in L[m]])
        s=0; path=[0]
        for x in BT[::-1]: s=int(x[s]); path.append(s)
        path=path[::-1]; print(lo,hi,l,'cost old %.2f fwd %.2f bwd %.2f'%tuple(np.mean([[x[0] for x in L[m]] for m in range(1,len(L)-1)],0)),'path',''.join('ofb'[p_] for p_ in path[1:-1]),round((time.time()-t)/60,1),'min',flush=True)
        for m in range(1,len(L)-1): Q[lo-f0+m]=L[m][path[m]][1]
    ch=sorted({i for lo,hi,_ in W for i in range(lo+1,hi)})
    with mp.get_context('fork').Pool(4) as p:
        for i,x in p.imap_unordered(jobc,((k,i,im,Q[i-f0]) for i,im in frames(k,ch))): c[i-f0]=x
    np.savez(out,fr=F,Q=Q,c=c)
