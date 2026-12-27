"""frames that sit in a wrong valley (leg in front instead of behind ...): every limb is swung to other places and searched again, plus poses from one gait cycle away and the mirrored half cycle.
python chjump.py KIND in.npz out.npz "list of frames"|limit"""
import sys; CJ=sys.argv[:]; sys.argv=['x']; import chpolish as C; from chpolish import *; from mirror import mir; from mvclean import TL; sys.argv=CJ
PER={'R6':dict(Walk=42.4,Run=36.2,Sprint=28.25,Crouch=45.5),'R15':dict(Walk=42.25,Run=34.,Sprint=27.2,Crouch=45.)}
CLP=dict(W=68.,S=45.,A=54.,D=54.)   # climbing: frames per round, measured on the arms
import os; NT=int(os.environ.get('NT','1'))   # more throws for stubborn frames
LIMB={'R6':[['Left Leg'],['Right Leg'],['Left Arm'],['Right Arm']],'R15':[[s+p for p in ps] for ps in(('UpperLeg','LowerLeg','Foot'),('UpperArm','LowerArm','Hand')) for s in('Left','Right')]}
def limb(S,q,names,rng,sr=.28,st=.08,lam=8,its=5):
    """search over one limb chain only"""
    r=S.rig; ks=[r.idx[n] for n in names]; n=3*len(ks)+(3 if S.kind=='R6' else 0); best=val(S,q,q); mu=np.zeros(n); sg=np.r_[np.full(3,sr),np.full(3*(len(ks)-1),sr*.8),np.full(3,st) if S.kind=='R6' else []]; s=1.
    def app(d):
        o=q
        for j,k in enumerate(ks): o=turn(o,3+3*k,d[3*j:3*j+3])
        if S.kind=='R6': o=o.copy(); t=S.nr+3*(ks[0]-1); o[t:t+3]=q[t:t+3]+d[-3:]
        return o
    b0=(best,mu)
    for _ in range(its):
        X=mu+rng.normal(size=(lam,n))*sg*s; f=np.array([val(S,app(x),q) for x in X]); o=np.argsort(f)[:3]
        if f[o[0]]<b0[0]: b0=(f[o[0]],X[o[0]])
        else: s*=.75
        mu=.5*b0[1]+.5*np.array([.5,.3,.2])@X[o]
    return b0[0],app(b0[1])
def jobj(a):
    k,i,im,qs,seed=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.useS=S.useS and ground(C.Z,i); rng=np.random.default_rng(seed+i); S.begin(qs[0],70); S.half=False; c0=val(S,qs[0],qs[0]); S.half=True; L=[(val(S,q,q),q) for q in qs]; L.sort(key=lambda t:t[0]); O=[]; hd=S.rig.idx['Head']
    for v,q in L[:2]:
        for names in LIMB[k]:
            kk=S.rig.idx[names[0]]; W=[]
            for ax,an in(((1,0,0),50),((1,0,0),-50),((1,0,0),95),((1,0,0),-95),((0,0,1),35),((0,0,1),-35),((0,1,0),70),((0,1,0),-70)):
                o=q.copy(); b=3+3*kk; o[b:b+3]=(R.from_rotvec(np.radians(an)*np.array(ax,float))*R.from_rotvec(q[b:b+3])).as_rotvec(); W.append((val(S,o,o),o))
            b=3+3*kk; t=S.nr+3*(kk-1)
            for _ in range((70 if k=='R6' else 50)*NT):   # free throws over the whole range of the limb, with the shoulder / hip off its place (R6 limbs are detached on purpose)
                o=q.copy(); e=rng.uniform([-1.9,-.5,-.6],[2.4,.5,.6]); o[b:b+3]=(R.from_euler('yzx',[e[1],e[2],e[0]])).as_rotvec()
                if k=='R6': o[t:t+3]=rng.uniform([-.35,-.3,-1.3],[.35,1.1,.8]) if rng.random()<.7 else 0
                else:
                    kn=S.rig.idx[names[1]]; o[3+3*kn:6+3*kn]=[(-1 if 'Leg' in names[1] else 1)*rng.uniform(0,2.2),0,0]
                W.append((val(S,o,o),o))
            W.sort(key=lambda t:t[0]); T=[limb(S,o,names,rng,.28,.16,10,7) for _,o in W[:4+NT]]+[(v,q)]; v,q=min(T,key=lambda t:t[0])
        # head: upright and looking ahead is a good start too
        W,_=S.fk(q); p=S.rig.par[hd]; psi=np.arctan2(W[p][0,2],W[p][2,2]) if False else None
        for e in(.0,.5): o=q.copy(); o[3+3*hd:6+3*hd]*=e; T=limb(S,o,['Head'],rng); 
        if T[0]<v: v,q=T
        O.append((v,q))
    S.half=False; O.append((0,qs[0])); O=[(val(S,q,q),q) for _,q in O]; O.sort(key=lambda t:t[0]); S.begin(O[0][1],50); v,q=search(S,O[0][1],rng,2,.14,.05); S.begin(q,60); return i,q,S.ch(q),c0,v
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out,what=CJ[1:5]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); c=dict(zip(r['fr'].astype(int).tolist(),r['c'].sum(1))); t=time.time()
    if what.startswith('range') or what.startswith('['): FR=list(eval(what))
    else:   # worse than the limit, or clearly worse than its neighbours
        from scipy.ndimage import median_filter; f=np.array(sorted(c)); v=np.array([c[x] for x in f]); m=median_filter(v,31); FR=[int(x) for x in f[(v>float(what))|(v>m+.45)]]
    S0=MP(k,Z)
    def nb(i):
        g=next((x for x in TL[k] if x[0]<=i<=x[1]),None); o=[(i+d,False) for d in(-3,3,-8,8)]
        if g and (g[2] in PER[k] or (g[2]=='Climb' and g[3] in CLP)):
            T=PER[k][g[2]] if g[2] in PER[k] else CLP[g[3]]; same=lambda j:any(x[2]==g[2] and x[3]==g[3] and x[0]<=j<=x[1] for x in TL[k])
            o+=[(j,False) for n in(-3,-2,-1,1,2,3) for j in[int(round(i+n*T))] if same(j)]
            if 'A' not in g[3] and 'D' not in g[3]: o+=[(j,True) for n in(-2.5,-1.5,-.5,.5,1.5,2.5) for j in[int(round(i+n*T))] if same(j)]
        return o
    from scipy.spatial.transform import Slerp
    LF=np.array(sorted(c)); CV=np.array([float(np.sum(c[x])) for x in LF]); from scipy.ndimage import percentile_filter; OKF=set(LF[CV<percentile_filter(CV,60,61)+.12].tolist())
    def mix(i):   # between the last good frame before and the first good one after
        lo=next((j for j in range(i-1,i-26,-1) if j in OKF),None); hi=next((j for j in range(i+1,i+26) if j in OKF),None)
        if lo is None or hi is None: return []
        A,B=conv(Z,D[lo],lo,i),conv(Z,D[hi],hi,i); w=(i-lo)/(hi-lo); q=A*(1-w)+B*w; nr=3*(RIGN(k)+1) if False else None
        n=S0.nr
        for b in range(3,n,3): q[b:b+3]=Slerp([0,1],R.from_rotvec(np.stack([A[b:b+3],B[b:b+3]])))([w])[0].as_rotvec()
        return [q]
    def get(i):
        q=[D[i]]
        q+=mix(i)
        for j,mi in nb(i):
            if j not in D: continue
            if not mi: q.append(conv(Z,D[j],j,i)); continue
            a=j-int(Z['fr'][0]); g=toworld(D[j][None],Z['psi'][a:a+1],Z['pos'][a:a+1],-1); g=mir(k,g); b=i-int(Z['fr'][0]); q.append(toworld(g,Z['psi'][b:b+1],Z['pos'][b:b+1])[0])
        return q
    from mvfull import toworld; print(k,len(FR),'frames',flush=True); o=[]
    with mp.get_context('fork').Pool(4) as p:
        for n,x in enumerate(p.imap_unordered(jobj,((k,i,im,get(i),0) for i,im in frames(k,FR)))):
            o.append(x)
            if len(o)%40==0: print(len(o),'%.2f -> %.2f'%tuple(np.mean([y[3:] for y in o],0)),round((time.time()-t)/60,1),'min',flush=True)
    o.sort(key=lambda x:x[0]); print('%.2f -> %.2f'%tuple(np.mean([y[3:] for y in o],0)),[(x[0],round(float(x[3]),2),round(float(x[4]),2)) for x in o][:60]); np.savez(out,fr=np.array([x[0] for x in o]),Q=np.array([x[1] for x in o]),c=np.array([x[2] for x in o]))
