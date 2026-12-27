"""seamless loops with pinned feet. clip space: HumanoidRootPart at x=z=0, floor y=0, facing -z. python mvloops.py KIND GAIT"""
import sys,pickle,os; from mvclean import *; from mvworld import soles,ground,FEET
from scipy.ndimage import minimum_filter1d,gaussian_filter1d; from scipy.spatial.transform import Slerp
NOM=dict(Walk=14.,Run=25.,Sprint=34.,Crouch=6.5)
def nominal(a,b,k,kind):
    """speed rule of the original (measured over all segments): forward 14 / 25 / 34 / 6.5, sideways x .9, backwards x .8 (crouch backwards measured .83)"""
    q=[t[2] for t in TL[kind] if t[0]<=(a+b)/2<=t[1]]; q=q[0] if q else ''; c=set(k.split('+')); n=NOM.get(q)
    if n is None: return None
    return n*((.83 if q=='Crouch' else .8) if 'S' in c else 1. if 'W' in c else .9)
def travel_speed(kind,a,b,k):
    r=np.load(f'mv/tr_{kind}.npy' if os.path.exists(f'mv/tr_{kind}.npy') else 'mv/tr_R6.npy'); m=(r[:,0]>=a)&(r[:,0]<=b)&(r[:,5]>18); V=r[m,1:3]*60; d=keydir(k); p=V@d; j=p>=np.percentile(p,45) if d.any() else p>-1; v=np.median(V[j],0); g=nominal(a,b,k,kind)
    if g and min(abs(np.median(p)/g-1),abs(v@d/g-1))<.08: v=d*g   # speed rule of the game, found on the painted floor
    return v,m.sum()   # upper half: the start of a segment still accelerates
def floorshift(e):
    """how far a loop has to sink so that its lowest sole just touches the floor; steps that really float keep their height, soles below the floor come up"""
    c=max(0.,float(e.min())); p=np.minimum(e-c,0); return c+gaussian_filter1d(minimum_filter1d(p,5,mode='wrap'),1.5,mode='wrap')
def spans(m,mn=4,gap=2):
    out=[];i=0;m=m.copy();N=len(m)
    for g in range(1,gap+1):
        for i in range(1,N-g):
            if m[i-1] and not m[i:i+g].any() and i+g<N and m[i+g]: m[i:i+g]=True
    i=0
    while i<N:
        if m[i]:
            j=i
            while j+1<N and m[j+1]: j+=1
            if j-i+1>=mn: out.append((i,j))
            i=j+1
        else: i+=1
    return out
def stances(kind,Q,h=.13 if MVSRC else .16,vmax=None,v=(0,0)):
    """per foot: frames where the sole is low and stands still in the world (Q already in world space)"""
    W,T=world(kind,Q); P,lo=soles(kind,W,T); s=np.linalg.norm(np.gradient(P,axis=0)[:,:,[0,2]],axis=2)*60; sp=np.linalg.norm(v); vm=vmax or max(4.,.55*sp); return [spans((lo[:,f]<h)&(gaussian_filter1d(s[:,f],1.)<vm)) for f in(0,1)],P,lo,s
def pin(kind,Q,ST,ease=4):
    """ST: [spans left, spans right]; R15 two-bone IK, R6 leg slides in the hip"""
    if kind=='R15':
        import footlock as fl; L=[(s,a,b,.45) for s,sp in zip(('Left','Right'),ST) for a,b in sp]; q=Q[:,:3+3*15]; O=Q.copy(); O[:,:3+45]=fl.lock(q,L,ease=ease); return O
    Q=Q.copy(); F=FT[kind]; r=F.rig; nr=F.nr; W,T=world(kind,Q); P,lo=soles(kind,W,T); N=len(Q)
    for f,nm in enumerate(FEET[kind]):
        k=r.idx[nm]; D=np.zeros((N,3)); w=np.zeros(N); low=lo[:,f]
        for a,b in ST[f]:
            c=np.median(P[a:b+1,f],0)
            for i in range(a,b+1): D[i]=[c[0]-P[i,f,0],-low[i],c[2]-P[i,f,2]]; w[i]=1
            for j in range(1,ease+1):
                e=1-j/(ease+1); e=e*e*(3-2*e)
                for i,i0 in((a-j,a),(b+j,b)):
                    if 0<=i<N and w[i]<e: w[i]=e; D[i]=D[i0]*e
        for i in range(N):
            d=D[i].copy(); 
            if low[i]+d[1]<0: d[1]=-low[i]
            p=r.par[k]; j=nr+3*(k-1); Q[i,j:j+3]+=W[i,p].T@d
    return Q
def pintrim(kind,Q,ST,tol=.42):
    """pin; where the leg is too short to hold the sole the stance is cut at the end that slides"""
    if MVSRC:   # second build: only the sole corner that carries the weight is held, the leg keeps its measured pose
        import contactfix; return contactfix.fix(kind,Q,None,.09,.045,6,.07),ST
    for _ in range(14):
        O=pin(kind,Q,ST); W,T=world(kind,O); P,_l=soles(kind,W,T); ch=False; S2=[]
        for f in(0,1):
            q=[]
            for a,b in ST[f]:
                x=P[a:b+1,f][:,[0,2]]; e=np.linalg.norm(x-np.median(x,0),axis=1)*20
                if e.max()>tol:
                    ch=True
                    if e[0]>=e[-1]: a+=1
                    else: b-=1
                if b-a>=2: q.append((a,b))
            S2.append(q)
        if not ch: return O,ST
        ST=S2
    return pin(kind,Q,ST),ST
def slide(kind,Q,ST):
    W,T=world(kind,Q); P,lo=soles(kind,W,T); o=[]
    if MVSRC:   # rolling from heel to toe is no sliding: follow the corner that carries the weight
        from slidecheck import touch; return [x[3] for x in touch(kind,np.array(W),np.array(T),np.zeros(2),False)],lo.min()
    for f in(0,1):
        for a,b in ST[f]: x=P[a:b+1,f][:,[0,2]]; o.append(100*np.linalg.norm(x-x.mean(0),axis=1).max()*2/5)
    return o,lo.min()
def shift(Q,x0,z0,y0): Q=Q.copy(); Q[:,0]-=x0; Q[:,1]-=y0; Q[:,2]-=z0; return Q
def make(kind,name,a,b,k,T,ref,skip=6,extra=4,air=False,pool=None):
    fr,Q,c=track(kind,a,b+extra); x0,z0,y0=ref; Q=unblend(fr,Q,c,T,FT[kind].rig.n) if fr[-1]-fr[0]-4>=T-1 and fr[-1]-fr[0]<1.6*T else Q; L=loop(kind,fr,Q,c,T,skip=skip,extra=pool); N=len(L); raw=(fr,Q,c,skip); R3=np.concatenate([L]*3)
    # floor: the loop touches the ground, moved along the camera ray
    for _ in range(3):
        W,X=world(kind,R3); lo=soles(kind,W,X)[1].min(1); m=floorshift(lo-y0) if MVSRC and not air else gaussian_filter1d(minimum_filter1d(lo,N//2 if air else 9)-y0,5,mode='wrap'); C=np.zeros(3); ray=R3[:,:3]; ray=ray/ray[:,1:2]; ray=np.tile([0.,1.,0.],(len(R3),1)) if MVSRC else ray; R3[:,:3]-=ray*m[:,None]
    R3=shift(R3,x0,z0,y0); d=keydir(k); v,n=travel_speed(kind,a+skip,b-1,k); sp=float(v@d) if d.any() else 0.
    dt=T/N/60; tr=np.outer(np.arange(3*N)-N,d)*sp*dt; Wd=R3.copy(); Wd[:,0]+=tr[:,0]; Wd[:,2]+=tr[:,1]
    ST,P,lo,s=stances(kind,Wd,v=v if d.any() else(0,0)); Pn,ST=pintrim(kind,Wd,ST); sl,mn=slide(kind,Pn,ST); O=Pn.copy(); O[:,0]-=tr[:,0]; O[:,2]-=tr[:,1]; O=O[N:2*N]
    f=feats(kind,np.concatenate([O,O[:1]])); st=np.linalg.norm(np.diff(f,axis=0),axis=1)
    rep=dict(name=name,frames=N,period=T,speed=sp,meas=v.round(2).tolist(),stances=[[(x-N,y-N) for x,y in q if N<=x<2*N] for q in ST],slide=max(sl) if sl else None,low=mn,seam=st[-1],step=(np.median(st),st.max()),moved=float(abs(Pn[N:2*N]-Wd[N:2*N]).max()))
    return dict(kind=kind,name=name,Q=O,fps=60*N/T,loop=True,speed=sp,dir=d,priority='Movement',rep=rep,src=(a,b),raw=raw,L=L)
def reference(kind):
    """where the root part is in camera space + floor height, from standing/walking frames"""
    p=f'mv/ref_{kind}.npy'
    if MVSRC and not os.path.exists(p): return np.load(f'mv/full_{kind}.npz')['ref']
    if os.path.exists(p): return np.load(p)
    a,b=[(t[0],t[1]) for t in TL[kind] if t[2]=='Walk' and t[3]=='W'][0]; fr,Q,c=track(kind,a,b); W,X=world(kind,Q); y0=np.median(minimum_filter1d(soles(kind,W,X)[1].min(1),9)); return np.array([np.median(Q[:,0]),np.median(Q[:,2]),y0])
if __name__=='__main__':
    kind,g=sys.argv[1:3]; ref=reference(kind); print('ref',ref); seg=[t for t in TL[kind] if t[2]==g]; D=hload(kind); out=[]
    T=float(sys.argv[3]) if len(sys.argv)>3 else None
    if T is None: a,b=seg[0][:2]; fr,Q,c=track(kind,a+4,b,D); T,e,m=period(kind,Q,14,60); print('T',T,e,m)
    yaw=np.load(f'mv/tr_{kind}.npy'); ry=lambda a,b:abs(np.median(yaw[(yaw[:,0]>=a+5)&(yaw[:,0]<=b),3])*60*57.3); best={}
    for a,b,n,k in seg:
        if b+4 not in D or a not in D or b-a+4-6<T-6 or (ry(a,b)>25 and g!='Sprint'): continue
        try: c=make(kind,f'{g}_{k.replace("+","")}',a,b,k,T,ref)
        except Exception as e: print('failed',a,b,k,e); continue
        s_=c['rep']['step'][1]+(.5 if c['rep']['seam']>1.6*c['rep']['step'][0]+.1 else 0); print(k,a,b,'max step',round(float(s_),2),flush=True)
        if k not in best or s_<best[k][0]: best[k]=(s_,c)
    out=[v[1] for v in best.values()]; from mirror import mir; O={}; key={''.join(sorted(c['name'].split('_')[1])):c for c in out}; lim=.5 if g=='Walk' else .62
    for c in list(out):   # limbs that still jump: average with the mirrored opposite direction (same phase), the robust regression then drops the wrong samples
        k=''.join(sorted(c['name'].split('_')[1])); o=''.join(sorted({'A':'D','D':'A'}.get(x,x) for x in c['name'].split('_')[1])); z=key.get(o)
        if c['rep']['step'][1]<=lim or z is None: O[k]=c; continue
        A=feats(kind,c['L']); Lm=mir(kind,z['L']); B=feats(kind,Lm); N=len(A); e=[np.median(np.linalg.norm(A-np.roll(B,j,0),axis=1)) for j in range(N)]; sh=int(np.argmin(e)); fr,Q,cc,sk=z['raw']; ph=((fr-fr[0]-sk)+sh*T/N); w=conf(cc)*np.clip(np.minimum(fr-fr[0]-sk+3,fr[-1]-fr+3)/6.,.02,1)*(fr>=fr[0]+sk-2); Qm=mir(kind,Q)
        # keep the place of the body of this direction
        dp=np.median(c['L'][:,:3]-np.roll(Lm,sh,0)[:,:3],0); Qm[:,:3]+=dp; a,b=c['src']; ks=[t[3] for t in seg if t[0]==a][0]; z2=make(kind,c['name'],a,b,ks,T,ref,pool=(ph,Qm,w*.8)); z2['rep']['mirror_pool']=(z['name'],round(float(min(e)),2)); print(c['name'],'pooled with mirrored',z['name'],'diff',round(float(min(e)),2),'max step',round(float(c['rep']['step'][1]),2),'->',round(float(z2['rep']['step'][1]),2),flush=True); c['alts']=[z2]; O[k]=c
    out=list(O.values())
    for c in out: [q.pop('raw',None) for q in [c]+c.get('alts',[])]
    for c in out: r=c['rep']; print(r['name'],r['frames'],'speed',round(r['speed'],1),'slide %',None if r['slide'] is None else round(float(r['slide']),2),'low',round(float(r['low']),3),'seam/median/max step',[round(float(x),2) for x in(r['seam'],*r['step'])],r.get('mirror_pool',''))
    pickle.dump(out,open(f'mv/loops_{kind}_{g}.pkl','wb'))
