"""polish single frames directly on the measured picture distance (chamfer of both views): part by part small evolution search, several starts (own pose, head raised, neighbours).
python chpolish.py KIND in.npz out.npz a b [rounds]   frames a..b ; or a file with a frame list as a and '-' as b"""
import sys; B_P=sys.argv[:]; from flyfix import *; import mvcam,time
import shfit as SF
class MP(SF.MS):   # both pictures + shadow on the floor
    def begin(s,q,m=22):
        """only the picture parts around the figure are looked at (same numbers, several times faster); the area hidden by the body is fixed for one search"""
        W,T=s.fk(q); s.bx=[]
        for v,box,k,(Lo,Do) in((s.main,MBX,.5,s.ob[0]),(s.small,IBX,1.,s.ob[1])):
            P=np.einsum('kij,kpj->kpi',W,s.CF)+T[:,None]; c=(P-v.C)@v.R.T; z=np.maximum(c[...,2],.3); u=np.stack([(v.f*c[...,0]/z+v.cx-box[0])*k,(v.f*c[...,1]/z+v.cy-box[1])*k],-1).reshape(-1,2); h,w=Lo.shape; p=m/k if k<1 else m*1.2; x0,y0=np.maximum(0,u.min(0)-p).astype(int); x1,y1=u.max(0)+p; x0=min(x0,w-20); y0=min(y0,h-20); st=int(round(1/k)); x1=int(np.clip(x1,x0+20,w)); y1=int(np.clip(y1,y0+20,h)); g=(slice(y0,y1),slice(x0,x1)); s.bx.append(((box[0]+x0*st,box[1]+y0*st,(x1-x0)*st,(y1-y0)*st),Lo[g],Do[(slice(None),)+g]))
        if s.useS: s.smask(q); s.sb=s.box(q); x0,y0,x1,y1=s.sb; s.sw=s.wm[y0:y1,x0:x1]**2; s.so=s.o1[y0:y1,x0:x1]
        return s
    half=False
    def ch(s,q,small=None):
        if s.half:   # quarter of the pixels: for throwing many far-away poses
            (b0,l0,d0),(b1,l1,d1)=s.bx; f=lambda b:(b[0],b[1],b[2]//4*4,b[3]//4*4); b0=f(b0); b1=(b1[0],b1[1],b1[2]//2*2,b1[3]//2*2); La=lab(s,q,s.main,b0,.25,False)[0]; La[La==7]=0; h,w=La.shape; Lb=lab(s,q,s.small,b1,.5,True)[0]; g,v=Lb.shape
            return refit.chamferm(La,l0[::2,::2][:h,:w],d0[:,::2,::2][:,:h,:w],w6=.7,sc=2),refit.chamfer(Lb,l1[::2,::2][:g,:v],d1[:,::2,::2][:,:g,:v],sc=2)
        (b0,l0,d0),(b1,l1,d1)=s.bx; La=lab(s,q,s.main,b0,.5,False)[0]; La[La==7]=0; return refit.chamferm(La,l0,d0,w6=.7),refit.chamfer(lab(s,q,s.small if small is None else small,b1,1.,True)[0],l1,d1)
    def sh(s,q):
        W,T=s.fk(q); lo=s.low(W,T)[s.ff]
        if not s.useS: return 0.,lo
        m=s.fill(s.polys(W,T),s.sb); n=cv2.dilate((m>.3).astype(np.uint8),np.ones((25,25),np.uint8)); w=s.sw*n; return float((((m-s.so)**2)*w).sum()/max(60.,(np.minimum(s.so,1)*w).sum())),lo
def ground(z,i): j=i-int(z['fr'][0]); return not z['air'][j] and not z['climb'][j]
def val0(S,q):
    c=S.ch(q)
    if S.half:
        return c[0]+c[1]+.2+(3*max(0.,-min(S.low(*S.fk(q))[S.ff])-.03) if S.useS else 0.)
    if not S.useS: return c[0]+c[1]
    e,l=S.sh(q); return c[0]+c[1]+3*e+3*max(0.,-min(l)-.03)
REG=dict(t=.25,h=0.)
def reg(S,q,q0):
    j=q[S.nr:].reshape(-1,3); a=.06*float((np.maximum(0,np.linalg.norm(j,axis=1)-.18)**2).sum()) if S.rig.n==6 or S.kind=='R6' else 0.; hd=S.rig.idx['Head']; r=np.linalg.norm(q[3+3*hd:6+3*hd]); return a+.05*max(0,r-1.45)**2*20
def bendwrong(S,q):
    """R15: degrees a knee or an elbow is bent the impossible way (a hidden shin is not seen by the picture)"""
    a=0.
    for n,sg in(('LeftLowerLeg',-1),('RightLowerLeg',-1),('LeftLowerArm',1),('RightLowerArm',1)):
        v=q[3+3*S.rig.idx[n]:6+3*S.rig.idx[n]]; t=np.linalg.norm(v)+1e-9; u=v/t; c_,s_=np.cos(t),np.sin(t); d=-np.array([-u[2]*s_+u[0]*u[1]*(1-c_),c_+u[1]*u[1]*(1-c_),u[0]*s_+u[1]*u[2]*(1-c_)]); f=np.degrees(np.arctan2(-d[2],-d[1])); a+=max(0.,-sg*f-8)
    return a
def val(S,q,q0): return val0(S,q)+reg(S,q,q0)+(.02*bendwrong(S,q) if S.kind=='R15' else 0.)
def turn(q,b,d): o=q.copy(); o[b:b+3]=(R.from_rotvec(q[b:b+3])*R.from_rotvec(d)).as_rotvec(); return o
def search(S,q,rng,rounds=2,sr=.30,st=.10,lam=10,its=9):
    r=S.rig; S.begin(q); best=val(S,q,q); names=r.names
    kids={n:[m for m in names if r.par[r.idx[m]]==r.idx[n]] for n in names}
    for rd_ in range(rounds):
        order=['ROOT','KEEP']+[n for n in names[1:]]
        for g in order:
            sg=np.r_[np.full(3,sr),np.full(3,st)]*(.6**rd_); mu=np.zeros(6); C=np.eye(6)
            def app(d):
                if g=='ROOT': o=turn(q,3,d[:3]); o[:3]=q[:3]+d[3:]; return o
                if g=='KEEP':   # torso turns, the limbs keep their direction in the world
                    o=turn(q,3,d[:3]); o[:3]=q[:3]+d[3:]; I=R.from_rotvec(d[:3]).inv()
                    for m in kids[names[0]]: b=3+3*r.idx[m]; o[b:b+3]=(I*R.from_rotvec(q[b:b+3])).as_rotvec()
                    return o
                k=r.idx[g]; o=turn(q,3+3*k,d[:3])
                if S.kind=='R6': t=S.nr+3*(k-1); o[t:t+3]=q[t:t+3]+d[3:]
                return o
            s=1.; b0=(best,np.zeros(6))
            for it in range(its):
                X=mu+(rng.normal(size=(lam,6))@np.linalg.cholesky(C+1e-6*np.eye(6)).T)*sg*s; f=np.array([val(S,app(x),q) for x in X]); o=np.argsort(f)[:4]; w=np.array([.45,.27,.17,.11])
                if f[o[0]]<b0[0]: b0=(f[o[0]],X[o[0]]); s*=1.08
                else: s*=.72
                Y=(X[o]-mu)/(sg*s); mu=.5*mu*0+(w@X[o])*.6+b0[1]*.4; C=.7*C+.3*(Y.T*w)@Y; C=C/np.trace(C)*6
            if b0[0]<best-1e-4: q=app(b0[1]); best=val(S,q,q)
    return best,q
def jobp(a):
    k,i,im,qs,mode,seed=a[:6]; wt=a[6] if len(a)>6 else .5; global S_
    if 'S_' not in globals(): S_=MP(k,Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(Z,i),0.); S.useS=S.useS and ground(Z,i); rng=np.random.default_rng(seed+i); hd=S.rig.idx['Head']; S.begin(qs[0],60); c0=val(S,qs[0],qs[0]); C=[(val(S,q,q),q) for q in qs]
    if mode=='key':
        if getattr(S,'hfree',False):
            for q in qs[:2]:
                for a_ in(45,65): o=q.copy(); o[3+3*hd:6+3*hd]=rx(a_).as_rotvec(); C.append((val(S,o,o),o))
        C.sort(key=lambda t:t[0]); O=[search(S,q,rng,1) for _,q in C[:2]]; S.begin(O[0][1],50); O=[(val(S,q,q),q) for _,q in O]; O.sort(key=lambda t:t[0]); v,q=search(S,O[0][1],rng,2,.16,.06)
    else:
        if mode in('odd','tiny') and len(qs)>2: S.begin(qs[0],50); w_=wt; m=S.retract(qs[1],w_*S.diff(qs[2],qs[1])); C.append((val(S,m,m),m))
        C.sort(key=lambda t:t[0]); v,q=search(S,C[0][1],rng,1,.05,.02,6,4) if mode in('odd','tiny') else search(S,C[0][1],rng,1 if mode=='fill' else 2,.10,.04,8,7)
    S.begin(q,60); return i,q,S.ch(q),c0,v
def run(p,K,IM,D,FR,mode,nb,t,val0):
    wo=lambda i:(lambda n:abs(i-n[0])/max(1,abs(n[1]-n[0])) if mode=='odd' and len(n)>1 and n[0]<i<n[1] else .5)([j for j in nb(i) if j in D]); J=[(K,i,IM[i],[D[i]]+[conv(Z,D[j],j,i) for j in nb(i) if j in D],mode,0,wo(i)) for i in FR]; n=0; x0=[]
    for i,q,c,c0,v in p.imap_unordered(jobp,J):
        D[i]=q; CC[i]=c; x0.append((c0,v)); n+=1
        if n%200==0: save(D)
        if n%200==0 or (len(FR)<600 and n%40==0): print(mode,n,'/',len(FR),'%.2f -> %.2f'%tuple(np.mean(x0[-200:],0)),round((time.time()-t)/60,1),'min',flush=True)
    print(mode,'%.2f -> %.2f worst %.2f'%(*np.mean(x0,0),np.max(np.array(x0)[:,1])),flush=True)
if __name__=='__main__':
    import fastch; fastch.install()
    K,src,out,a,b=B_P[1:6]; st=int(B_P[6]) if len(B_P)>6 else 6; Z=loadz(K); H.ZZ={K:Z}; SF.FY0=float(np.load(f'fit/fy0_{K}.npy')); mvcam.worldcam(K,SF.FY0); r=np.load(src); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); FR=list(range(int(a),int(b)+1)) if b!='-' else sorted(int(x) for x in open(a).read().split()); t=time.time(); CC={}
    IM=dict((i,im.copy()) for i,im in frames(K,FR)); KY=FR[::max(1,st)]; print('pictures read',round((time.time()-t)/60,1),'min',flush=True)
    def save(D): f=[i for i in FR if i in CC]; np.savez(out,fr=np.array(f),Q=np.array([D[i] for i in f]),c=np.array([CC[i] for i in f]))
    globals()['save']=save
    with mp.get_context('fork').Pool(4) as p:
        if b=='-' and st>0: run(p,K,IM,D,FR,'key',lambda i:(i-4,i+4,i-9,i+9),t,None)   # single difficult frames
        elif st==0: run(p,K,IM,D,FR,'fill',lambda i:(i-1,i+1),t,None)
        elif st<-2:   # keys (every -st frames) were searched widely (chjump): once more with their neighbours, then the middle ones, then the rest
            m=-st; ks=[i for i in FR if i%m==0]; h=[i for i in FR if i%m==m//2]; rest=[i for i in FR if i%m not in(0,m//2)]; run(p,K,IM,D,ks,'fill',lambda i:(i-m,i+m),t,None); run(p,K,IM,D,h,'fill',lambda i:(i-m//2,i+m-m//2),t,None)
            dn=np.array(sorted(j for j in D if j%m in(0,m//2) and abs(j-FR[0])<1200)); run(p,K,IM,D,rest,'odd',lambda i:(int(dn[dn<i].max()) if (dn<i).any() else i+1,int(dn[dn>i].min()) if (dn>i).any() else i-1),t,None)
        elif st==-2:   # whole film: every second frame searched, the ones between start from the middle of both neighbours
            run(p,K,IM,D,FR[::2],'fill',lambda i:(i-2,i+2),t,None); run(p,K,IM,D,FR[1::2],'odd',lambda i:(i-1,i+1),t,None)
        else:
            run(p,K,IM,D,KY,'key',lambda i:(i-st,i+st,i-2*st,i+2*st),t,None); run(p,K,IM,D,KY,'again',lambda i:(i-st,i+st),t,None)
            ks=np.array(KY); near=lambda i:[int(x) for x in ks[np.argsort(abs(ks-i))[:2]]]; run(p,K,IM,D,[i for i in FR if i not in set(KY)],'fill',near,t,None)
    save(D); print('saved')
