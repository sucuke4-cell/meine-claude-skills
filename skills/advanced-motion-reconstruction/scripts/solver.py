"""Moveset solver: R6 or R15, chase camera + small front camera (offset of the front camera is a nuisance parameter)."""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time; from fitT import *; from cls2 import classify2; from inset import mainview,IB
CH=np.array([1,1,1,1,1,.35,.5],np.float32); CHI=np.array([1,1,1,1,1,0,0],np.float32)*.62
CLIMB=[False]; POSTS=[bool(os.environ.get('POSTS'))]
IYAW=[np.radians(156.)]   # the small camera moves to the side while climbing: set IYAW[0]
def insetview(root,off,yaw=None,dist=10.9,h=1.55,f=319.):
    yaw=IYAW[0] if yaw is None else yaw
    Rw=(R.from_euler('y',yaw)*R.from_euler('x',-np.arctan(41/f))).as_matrix(); fw=R.from_euler('y',yaw).apply([0,0,-1]); C=root-fw*dist+np.array([0,h,0])+off
    v=View(np.diag([1,-1,-1])@Rw.T,C,f,1070.5,133,None); v.cls=lambda x:classify2(x,True); v.chw=CHI; return v
FLY=[False]   # body lies in the air: the pale undersides are large, but there is no shadow near them that could be mistaken for them
def mask(img,b,ins):
    x0,y0,w,h=b; c=classify2(img[y0:y0+h,x0:x0+w],ins)
    if CLIMB[0] and not ins:   # the painted boards of the wall have body colours: long horizontal bars are not the body
        for k in(1,5): z=cv2.morphologyEx((c==k).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,95),np.uint8)); c[cv2.dilate(z,np.ones((13,13),np.uint8))>0]=0
    if POSTS[0] and ins:   # the red posts of the crouch tunnel in the small view: long upright bars away from the middle
        px=img[y0:y0+h,x0:x0+w].astype(int); z=((px[:,:,2]>165)&(px[:,:,1]>60)&(px[:,:,1]<125)&(px[:,:,0]<px[:,:,1]+8)&(px[:,:,2]-px[:,:,1]>75)).astype(np.uint8); P_=cv2.dilate(cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8))>0; P_[:,:int(w/2)-84]=True; P_[:,int(w/2)+84:]=True; P_[:26]=True; c[P_]=0
    own=cv2.morphologyEx(np.isin(c,(1,2,3,4,5) if CLIMB[0] else (1,2,3,4)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3 if ins else 5,)*2,np.uint8)); n,l,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(own,np.ones((9,9),np.uint8)))
    if n<2: return np.ones(img.shape[:2],np.float32),None
    cc=np.array([w/2,h/2]) if ins else np.array([640-x0-60,470-y0]); score=st[1:,4]*np.exp(-((ce[1:]-cc)**2).sum(1)/(2*(130 if not ins else 60)**2)); k=1+score.argmax(); U=(l==k).astype(np.uint8); g=45 if not ins else 15
    for _ in range(3):   # collect every coloured blob that lies close to the figure
        z=cv2.dilate(U,np.ones((g,g),np.uint8)); ids=[t for t in np.unique(l[z>0]) if t>0 and st[t,4]>(120 if not ins else 90)]; U=np.isin(l,ids).astype(np.uint8)
    near=cv2.dilate(U,np.ones((41,41) if not ins else (9,9),np.uint8)); near2=cv2.dilate(U,np.ones((17,17) if not ins else (5,5),np.uint8)); s=cv2.boundingRect(U); hd=cv2.dilate(U,np.ones((111,9) if not ins else (31,5),np.uint8))
    m=np.ones(img.shape[:2],np.float32); m[y0:y0+h,x0:x0+w]=((near==0)&(c>0)|(near2==0)&(c>=5)&~((c==7)&(hd>0))|((c>=6) if ins else False)).astype(np.float32)
    if FLY[0] and not ins: px=img[y0:y0+h,x0:x0+w].astype(int); pale=(c==6)&(px[:,:,0]>=px[:,:,2]+12)&(cv2.dilate(U,np.ones((131,131),np.uint8))>0); m[y0:y0+h,x0:x0+w][pale]=0.
    if POSTS[0] and ins: m[y0:y0+h,x0:x0+w][P_]=1.
    return m,(x0+s[0],y0+s[1],s[2],s[3])
class Solver(Fitter):
    def __init__(s,kind):
        super().__init__(kind); s.cls=classify2; s.kind=kind; nm=s.rig.idx; s.blank=np.zeros_like(s.tex); s.main=mainview(); s.off=np.zeros(3); s.offp=np.zeros(3); s.offw=.5
        s.leg=[] ; s.L=[]
        if kind=='R15':
            for a in('Left','Right'):
                for P in(('UpperArm','LowerArm','Hand'),('UpperLeg','LowerLeg','Foot')): s.L.append((nm[a+P[0]],nm[a+P[1]],nm[a+P[2]],P[0]=='UpperLeg',1 if a=='Right' else -1))
        else:
            for a in('Left','Right'):
                for P in('Arm','Leg'): s.L.append((nm[a+' '+P],None,None,P=='Leg',1 if a=='Right' else -1))
        w=np.zeros(s.np); tr=40. if kind=='R6' else 4000.; w[s.nr:]=tr
        if kind=='R6':   # R6 limbs may slide out of the joint (that is how the original shows a bent knee / elbow)
            for u,e,h,leg,sd in s.L: j=s.nr+3*(u-1); w[j:j+3]=(6.,2.5,2.5) if leg else (5.,4.,4.)
        for u,e,h,leg,sd in s.L:
            if e is not None: w[3+3*e+1:6+3*e]=60; w[3+3*h:6+3*h]=6
        if kind=='R15': i=nm['UpperTorso']; w[3+3*i:6+3*i]=6
        i=nm['Head']; w[3+3*i:6+3*i]=7; s.w0=w
    def anat(s,q):
        z=q.copy(); w=s.w0.copy(); z[s.nr:]=0; i=s.rig.idx['Head']; z[3+3*i:6+3*i]=0
        if getattr(s,'hfree',False): z[3+3*i:6+3*i]=q[3+3*i:6+3*i]   # lying flight: the head looks ahead, far from the straight neck
        if s.kind=='R15':
            i=s.rig.idx['UpperTorso']; z[3+3*i:6+3*i]=0
            for u,e,h,leg,sd in s.L:
                z[3+3*e+1:6+3*e]=0; z[3+3*h:6+3*h]=0; lo,hi=(-2.6,.05) if leg else (-.05,2.6); x=q[3+3*e]
                if not lo<=x<=hi: z[3+3*e]=np.clip(x,lo,hi); w[3+3*e]=60
        return z,w
    def setframe(s,img):   # img = 1280x720 half
        s.img=img; full=(340,60,520,656) ; s.mM,bx=mask(img,full,False); s.mI,bi=mask(img,IB,True); s.mbar=np.zeros(img.shape[:2],np.uint8)
        if CLIMB[0]:
            c=classify2(img,False)
            for k in(1,5): s.mbar|=cv2.dilate(cv2.morphologyEx((c==k).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,95),np.uint8)),np.ones((13,13),np.uint8))
            s.mbar[:,470:700]&=(cv2.morphologyEx((np.isin(c,(1,5))).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,200),np.uint8))[:,470:700]); s.mM[s.mbar>0]=1
        s.IBx=IB if bi is None else s.clip(bi); s.found=bx is not None
        if bx is None: bx=(500,380,150,220)
        a,b=max(0,(bx[0]-26)//4*4),max(0,(bx[1]-64)//4*4); s.B=(a,b,min((bx[2]+60)//8*8,(1280-a)//8*8),min((bx[3]+110)//8*8,(720-b)//8*8)); s.bx=bx; s._o={}
    @staticmethod
    def clip(b,m=16):
        x0,y0,w,h=IB; a=max(x0,b[0]-m); c=max(y0,b[1]-m-22); a-=(a-x0)%8; c-=(c-y0)%8; d=min(x0+w,b[0]+b[2]+m); e=min(y0+h,b[1]+b[3]+m); return (int(a),int(c),max(48,int(d-a+7)//8*8),max(48,int(e-c+7)//8*8))
    def rescale(s,q,it=3):
        """closed-form root correction: rendered size/centre of the coloured blob -> observed one (main view)"""
        m=getattr(s,'_blob',None)
        if m is None or m[0] is not s.img:
            x0,y0,w,h=s.B; c=classify2(s.img[y0:y0+h,x0:x0+w],False); o=np.isin(c,(1,2,3,4,5))&(s.mbar[y0:y0+h,x0:x0+w]==0)&(s.mM[y0:y0+h,x0:x0+w]<.5); y,x=np.nonzero(o); m=s._blob=(s.img,(np.percentile(x,[1,99])+x0,np.percentile(y,[1,99])+y0) if len(x)>300 else None)
        if m[1] is None: return q
        q=q.copy(); v=s.main; full=(200,0,880,720)
        for _ in range(it):
            lb=s.labels(q,v,full,.5)[0]; y,x=np.nonzero(np.isin(lb,(1,2,3,4,5)))
            if len(x)<100: break
            X=np.percentile(x,[1,99])*2+200; Y=np.percentile(y,[1,99])*2; ho,hr=m[1][1][1]-m[1][1][0],Y[1]-Y[0]; p=v.R@(q[:3]-v.C); z=p[2]; nz=z*np.clip(hr/ho,.8,1.25)
            u=(v.f*p[0]/z+m[1][0].mean()-X.mean())*nz/v.f; w=(v.f*p[1]/z+m[1][1].mean()-Y.mean())*nz/v.f; q[:3]=v.C+v.R.T@np.array([u,w,nz])
        return q
    def views(s,q,insetOn=True):
        v=[(s.main,s.B)]
        if insetOn: iv=insetview(q[:3],s.off); iv.tex=s.blank; v.append((iv,s.IBx))
        return v
    def data(s,vs,k,sig):
        O=[]
        for j,(v,b) in enumerate(vs):
            kk=k if j==0 else min(1.,2*k); key=(j,kk,sig)
            if key not in s._o: s._o[key]=s.obs(s.img,v,b,kk,sig,s.mM if j==0 else s.mI)
            O.append(s._o[key])
        return O
    def align(s,q,k=1.,sig=2.):
        """Gauss-Newton on the front-camera offset only"""
        for _ in range(4):
            v=s.views(q)[1]; o,wt=s.data(s.views(q),k/2,sig)[1]; sw=np.sqrt(wt)[...,None]*CHI; W,T=s.fk(q)
            def ft(d): vv=insetview(q[:3],s.off+d); vv.tex=s.blank; lb,_,_=rd.raster(W,T,s.rig.size,s.blank,s.isHead,s.noseC,s.noseS,*scaled(vv,s.IBx,k),rd.C,rd.FCOL); return cv2.GaussianBlur(rd.pool(lb,2)[...,1:],(0,0),sig,borderType=cv2.BORDER_CONSTANT)
            b=ft(np.zeros(3)); r=((b-o)*sw).ravel(); J=np.stack([((ft(e)-b)*sw).ravel()/.12 for e in np.eye(3)*.12]); A=J@J.T+np.eye(3)*s.offw; d=-np.linalg.solve(A+np.eye(3)*1e-3,J@r+s.offw*(s.off-s.offp)); d=np.clip(d,-.5,.5); s.off=s.off+d
            if abs(d).max()<.01: break
        s.off=np.clip(s.off,-2.5,2.5)
    def alignyaw(s,q,k=1.,sig=2.,w=30.,y0=None):
        """offset AND yaw of the small camera (climbing, where that camera swings to the side)"""
        y0=IYAW[0] if y0 is None else y0
        for _ in range(4):
            o,wt=s.data(s.views(q),k/2,sig)[1]; sw=np.sqrt(wt)[...,None]*CHI; W,T=s.fk(q)
            def ft(d): vv=insetview(q[:3],s.off+d[:3],IYAW[0]+d[3]); vv.tex=s.blank; lb,_,_=rd.raster(W,T,s.rig.size,s.blank,s.isHead,s.noseC,s.noseS,*scaled(vv,s.IBx,k),rd.C,rd.FCOL); return cv2.GaussianBlur(rd.pool(lb,2)[...,1:],(0,0),sig,borderType=cv2.BORDER_CONSTANT)
            st=np.array([.12,.12,.12,.04]); b=ft(np.zeros(4)); r=((b-o)*sw).ravel(); J=np.stack([((ft(e)-b)*sw).ravel()/h for e,h in zip(np.diag(st),st)]); A=J@J.T+np.diag([.5,.5,.5,w]); g=J@r+np.r_[.5*s.off,w*(IYAW[0]-y0)]; d=np.clip(-np.linalg.solve(A+np.eye(4)*1e-3,g),-.3,.3); s.off=s.off+d[:3]; IYAW[0]+=d[3]
            if abs(d).max()<.01: break
        s.off=np.clip(s.off,-2.5,2.5)
    def gn(s,q,k,sig,it,prior,insetOn=True):
        vs=s.views(q,insetOn); O=s.data(vs,k,sig); mu=1.; c0=s.costv(q,vs,O,k,sig,prior)
        for _ in range(it):
            A=np.zeros((s.np,s.np)); g=np.zeros(s.np)
            for j,(vb,o) in enumerate(zip(vs,O)): a,b,_c=s.step(q,[vb],[o],k if j==0 else min(1.,2*k),sig,(),0,CH); A+=a; g+=b
            for q0,w in prior: A+=np.diag(w); g+=w*s.diff(q,q0)
            ok=False
            for _t in range(5):
                d=np.clip(-np.linalg.solve(A+np.diag(mu*np.diag(A)*.1+mu*.05),g),-.4,.4); q1=s.retract(q,d); c1=s.costv(q1,vs,O,k,sig,prior)
                if c1<c0: ok=True; break
                mu*=4
            if not ok: break
            gain=(c0-c1)/c0; q,c0=q1,c1; mu=max(mu*.4,.01)
            if gain<.003: break
        return q,c0
    def costv(s,q,vs,O,k,sig,prior): return sum(s.cost(q,[vb],[o],k if j==0 else min(1.,2*k),sig,(),CH) for j,(vb,o) in enumerate(zip(vs,O)))+sum(.5*float((w*s.diff(q,q0)**2).sum()) for q0,w in prior)
    def fit(s,cands,wt=.3,levels=((.25,2.2,5),(.25,1.2,4),(.5,.9,5)),insetOn=True):
        best=None
        for b in cands:
            pr=[(b,np.r_[np.full(3,.5),np.full(3*s.n,wt),np.full(3*s.n-3,0.)]),s.anat(b)]; q=b
            for l in levels[:-1]: q,c=s.gn(q,*l,pr,insetOn)
            if best is None or c<best[1]: best=(q,c,pr)
        q,c,pr=best
        if insetOn: s.align(q)
        q,c=s.gn(q,*levels[-1],pr,insetOn); return q,c
    def bcost(s,Q,vs,O,k,sig):
        Q=np.asarray(Q); Rj=R.from_rotvec(Q[:,3:s.nr].reshape(-1,3)).as_matrix().reshape(len(Q),s.n,3,3); out=np.zeros(len(Q)); r=s.rig; kr=s.ker(sig)
        for j,((v,b),(o,wt)) in enumerate(zip(vs,O)):
            sw=(np.sqrt(wt)[...,None]*(CH if j==0 else CHI)).astype(np.float32); rd.batch_cost(Q[:,:3].copy(),Rj,r.par,r.c0,r.c1,r.size,s.tex if j==0 else s.blank,s.isHead,s.noseC,s.noseS,*scaled(v,b,k if j==0 else min(1.,2*k)),rd.C,rd.FCOL,kr,o,sw,.35,out)
        return out
    def limbs(s,q,n=90,seed=0,insetOn=True):
        n=n*4 if s.kind=='R6' else n; rng=np.random.default_rng(seed); vs=s.views(q,insetOn); O=s.data(vs,.25,1.2); q=q.copy(); r6=s.kind=='R6'; q[s.nr:]*=1. if r6 else 0.; best=s.bcost([q],vs,O,.25,1.2)[0]
        def prop(Q,L,m,sg=None):
            u,e,h,leg,sd=L; a=3+3*u; j=s.nr+3*(u-1)
            if r6:
                if sg is None: Q[:,j:j+3]=np.c_[rng.normal(0,.12,m),rng.uniform(-.1,.9,m),rng.uniform(-.8,.4,m)]*(rng.random(m)<.75)[:,None] if leg else rng.normal(0,.22,(m,3))
                else: Q[:,j:j+3]=np.clip(Q[:,j:j+3]+rng.normal(0,sg*.6,(m,3)),-1.2,1.2)
            if sg is None:
                r=R.random(m*7,rng=rng); d=r.apply([0,-1,0]); ok=(d[:,1]<.6)&(abs(r.as_euler('YXZ')[:,0])<1.2)&(d[:,0]*sd>-.6) if leg else d[:,0]*sd>-.75; Q[:,a:a+3]=r.as_rotvec()[ok][np.resize(np.arange(ok.sum()),m)]
                if e is not None: Q[:,3+3*e:6+3*e]=0; Q[:,3+3*e]=rng.uniform(0,2.3,m)*(-1 if leg else 1); Q[:,3+3*h:6+3*h]=0
            else:
                Q[:,a:a+3]=(R.from_rotvec(Q[:,a:a+3])*R.from_rotvec(rng.normal(0,sg,(m,3)))).as_rotvec()
                if e is not None: Q[:,3+3*e]=np.clip(abs(Q[:,3+3*e])+rng.normal(0,sg*1.4,m),0,2.5)*(-1 if leg else 1)
        legs=[l for l in s.L if l[3]]; arms=[l for l in s.L if not l[3]]
        for pair in(legs,arms):   # left/right look the same: always try the swapped assignment
            c=q.copy()
            for j_ in range(3):
                a,b=pair[0][j_],pair[1][j_]
                if a is not None: c[3+3*a:6+3*a],c[3+3*b:6+3*b]=q[3+3*b:6+3*b],q[3+3*a:6+3*a]
                if r6 and a is not None: ja,jb=s.nr+3*(a-1),s.nr+3*(b-1); c[ja:ja+3],c[jb:jb+3]=q[jb:jb+3]*[-1,1,1],q[ja:ja+3]*[-1,1,1]
            for grp_ in(pair,):
                pop=np.vstack([c[None],q[None]]); pc=s.bcost(pop,vs,O,.25,1.2); sg=.35
                pop=c[None]; pc=pc[:1]
                for _ in range(6):
                    k=np.repeat(np.arange(len(pop)),12 if len(pop)<3 else 6); D=pop[k].copy(); [prop(D,L,len(D),sg) for L in grp_]; cc=s.bcost(D,vs,O,.25,1.2); X=np.vstack([pop,D]); xc=np.r_[pc,cc]; t=np.argsort(xc)[:6]; pop,pc=X[t],xc[t]; sg*=.7
                if pc[0]<best-1e-6: best,q=pc[0],pop[0].copy()
        for grp in ([legs]+[[l] for l in s.L]+[[l] for l in s.L]):
            m=n*2 if len(grp)>1 else n; Q=np.repeat(q[None],m,0)
            for L in grp: prop(Q,L,m)
            c=s.bcost(Q,vs,O,.25,1.2); t=np.argsort(c)[:5]; pop=np.vstack([Q[t],q[None]]); pc=np.r_[c[t],best]; sg=.32
            for _ in range(5):
                k=np.repeat(np.arange(len(pop)),6); D=pop[k].copy(); [prop(D,L,len(D),sg) for L in grp]; c=s.bcost(D,vs,O,.25,1.2); X=np.vstack([pop,D]); xc=np.r_[pc,c]; t=np.argsort(xc)[:5]; pop,pc=X[t],xc[t]; sg*=.66
            if pc[0]<best-1e-6: best,q=pc[0],pop[0].copy()
        return q
    def scratch(s,seed=0,yaws=None,pitch=0.,insetOn=False):
        """pose from nothing"""
        rng=np.random.default_rng(seed); bx=s.bx; v=s.main; s.off=np.zeros(3); best=None; ns=10 if yaws is None else len(yaws)
        for a in(range(-60,61,30) if yaws is None else yaws):
            q=np.zeros(s.np); ray=v.R.T@np.array([(bx[0]+bx[2]/2-v.cx)/v.f,(bx[1]+bx[3]*.38-v.cy)/v.f,1]); q[:3]=ray*9.9; q[3:6]=eul(a,pitch,0); vs=s.views(q,False); O=s.data(vs,.25,2.); c0=s.bcost([q],vs,O,.25,2.)[0]; sg=.35
            for _ in range(9):
                D=np.repeat(q[None],24,0); D[:,:3]+=rng.normal(0,sg*.7,(24,3)); D[:,3:6]=(R.from_rotvec(D[:,3:6])*R.from_rotvec(rng.normal(0,sg*.7,(24,3)))).as_rotvec(); c=s.bcost(D,vs,O,.25,2.); j=c.argmin()
                if c[j]<c0: c0,q=c[j],D[j]
                else: sg*=.7
            q=s.limbs(q,60,seed,False); q,c=s.fit([q],insetOn=False)
            if best is None or c<best[1]: best=(q,c)
        q=best[0]
        s.align(q); q,c=s.fit([q])
        for r_ in range(3):
            q2=s.limbs(q,80,seed+r_+1,r_!=0); o=s.off.copy(); q2,c2=s.fit([q2])
            if c2<c: q,c=q2,c2
            else: s.off=o
        return q,c
def half(fr,kind): return fr[:720] if kind=='R6' else fr[720:]
def overlayI(s,q):
    vs=s.views(q); a=overlay(s,q,s.main,(400,300,320,336),s.img); iv=vs[1][0]; W,T=s.fk(q); lb,_,_=rd.raster(W,T,s.rig.size,s.blank,s.isHead,s.noseC,s.noseS,*scaled(iv,IB,1.),rd.C,rd.FCOL); c=s.img[IB[1]:IB[1]+IB[3],IB[0]:IB[0]+IB[2]]; b=np.hstack([c,np.where((lb>0)[...,None],PAL[lb],c)])
    return np.hstack([a[:,:640],cv2.resize(b,(int(b.shape[1]*336/216),336))])
if __name__=='__main__':
    kind=sys.argv[1]; import multiprocessing as mp
    def job(i):
        f=f'out/mm{i}.png'
        if not os.path.exists(f): os.system(f'ffmpeg -v error -y -ss {i/60-.001:.4f} -i ref/moveset.mp4 -frames:v 1 {f}')
        S=Solver(kind); S.setframe(half(cv2.imread(f),kind)); t=time.time(); q,c=S.scratch(); print(kind,i,round(c,1),'off',S.off.round(2),'root',q[:3].round(2),round(time.time()-t,1),flush=True); return overlayI(S,q)
    fr=[int(x) for x in sys.argv[2].split(',')]
    if len(sys.argv)>3: IYAW[0]=np.radians(float(sys.argv[3])); CLIMB[0]=True
    with mp.get_context('fork').Pool(3) as p: cv2.imwrite(f'out/sv_{kind}.png',np.vstack(p.map(job,fr,1)))
