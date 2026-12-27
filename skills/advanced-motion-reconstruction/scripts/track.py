import os; os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['NUMBA_NUM_THREADS']='1'
import sys,time; from fit import *
F=Fitter('R15'); V=kick_views(); H=[F.rig.idx[a+b] for a in('Left','Right') for b in('LowerArm','LowerLeg')]; HF=[F.rig.idx[a+b] for a in('Left','Right') for b in('Hand','Foot')]
def load(i): return [cv2.imread(f'frames/k/{i:04d}.png'),cv2.imread(f'frames/k/{i+244:04d}.png')]
def bbox(q,v,pad=45):
    W,T=F.fk(q); c=(T-v.C)@v.R.T; r=v.f*1.0/c[:,2]; x=v.f*c[:,0]/c[:,2]+v.cx; y=v.f*c[:,1]/c[:,2]+v.cy
    a,b=max(0,int((x-r).min()-pad)),max(0,int((y-r).min()-pad)); c_,d=min(1280,int((x+r).max()+pad)),min(720,int((y+r).max()+pad)); return (a//4*4,b//4*4,(c_-a)//8*8,(d-b)//8*8)
_sb={}
def seedbox(img,pad=60):
    k=(img.ctypes.data,int(img[::37,::41].sum())); 
    if k in _sb: return _sb[k]
    c=rd.classify(img); o=cv2.morphologyEx(np.isin(c,(1,3,4,5)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); o[:,:200]=0; o[:60]=0; o[:,900:]=0; y,x=np.nonzero(o)
    r=(max(0,x.min()-pad),max(0,y.min()-pad-10),min(1280,x.max()+pad),min(720,y.max()+pad),np.median(x),np.median(y)) if len(x)>50 else (400,100,900,650,640,360); _sb.clear() if len(_sb)>50 else None; _sb[k]=r; return r
def ubox(q,v,img,pad):
    b=bbox(q,v,pad); r=seedbox(img); a,c=min(b[0],r[0]),min(b[1],r[1]); d,e=max(b[0]+b[2],r[2]),max(b[1]+b[3],r[3]); a=int(a)//4*4;c=int(c)//4*4; return (a,c,max(80,int(d-a)//8*8),max(80,int(e-c)//8*8))
def triangulate(im,views):
    A=np.zeros((3,3));b=np.zeros(3)
    for v,g in zip(views,im):
        r=seedbox(g); d=v.R.T@np.array([(r[4]-v.cx)/v.f,(r[5]-v.cy)/v.f,1]); d/=np.linalg.norm(d); P=np.eye(3)-np.outer(d,d); A+=P; b+=P@v.C
    return np.linalg.solve(A,b)
_dm={}
def dummy_mask(v):
    k=round(v.f)
    if k not in _dm:
        from rig import Rig; r=Rig('R6'); W,T=r.fk((0,3,0),np.repeat(np.eye(3)[None],r.n,0)); m=np.zeros((720,1280),np.uint8)
        for i in range(r.n):
            for tilt in(0,.12,.25):
                M=R.from_euler('x',tilt).as_matrix(); P=(rd.C.reshape(-1,3)*r.size[i]+T[i])@M.T; c=(P-v.C)@v.R.T; p=np.c_[v.f*c[:,0]/c[:,2]+v.cx,v.f*c[:,1]/c[:,2]+v.cy].astype(np.float32); cv2.fillConvexPoly(m,cv2.convexHull(p).astype(int),1)
        _dm[k]=cv2.dilate(m,np.ones((9,9),np.uint8))
    return _dm[k]
def ignore(q,v,b,img,pad=30):
    """pose-independent mask: red/yellow/purple/blue exist only on the figure -> green/white/beige far from them is effect or dummy"""
    m=np.ones(img.shape[:2],np.float32); x0,y0,w,h=b; a=img[y0:y0+h,x0:x0+w]; c=rd.classify(a); a=a.astype(int)
    own=np.isin(c,(1,3,4,5)).astype(np.uint8); own=cv2.morphologyEx(own,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); near=cv2.dilate(own,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(71,71))); near2=cv2.dilate(own,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    ig=(((near==0)&(c==2))|((near2==0)&(c>=6))).astype(np.float32)
    hd=cv2.morphologyEx((c==7).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(hd)
    for k in range(1,n):   # whole head blob counts if it touches the figure
        if (near2[l==k]>0).mean()>.35: ig[cv2.dilate((l==k).astype(np.uint8),np.ones((9,9),np.uint8))>0]=0
    gl=(a[...,1]>185)&(a[...,1]>a[...,2]+12)&(a.min(-1)>70); ig[cv2.dilate(gl.astype(np.uint8),np.ones((5,5),np.uint8))>0]=.92
    fx=(c==2)&(a[...,0]>.35*a[...,1])&(a[...,2]>.15*a[...,1]); fx=cv2.morphologyEx(fx.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); ig[cv2.dilate(fx,np.ones((7,7),np.uint8))>0]=.95
    wh=cv2.dilate((a.min(-1)>246).astype(np.uint8),np.ones((11,11),np.uint8)); ig[wh>0]=.95
    D=dummy_mask(v)[y0:y0+h,x0:x0+w]; ig[(D>0)&((c>=6)|(c==0))]=.9
    m[y0:y0+h,x0:x0+w]=ig; return m
hinge=np.zeros(F.np); 
for i in H: hinge[3+3*i+1:6+3*i]=60
for i in HF: hinge[3+3*i:6+3*i]=6
hinge[6:9]=2
KNEE=[F.rig.idx[x+'LowerLeg'] for x in('Left','Right')]; ELB=[F.rig.idx[x+'LowerArm'] for x in('Left','Right')]; UP=F.rig.idx['UpperTorso']
def anat(q):
    z=q.copy(); w=hinge.copy()
    for i in H:
        z[3+3*i+1:6+3*i]=0; x=q[3+3*i]; lo,hi=(-2.6,.05) if i in KNEE else (-.05,2.6)
        if not lo<=x<=hi: z[3+3*i]=np.clip(x,lo,hi); w[3+3*i]=60
    for i in HF: z[3+3*i:6+3*i]=0
    z[6:9]=0; w[6:9]=8
    return (z,w)
LIMB=[[F.rig.idx[s_+p] for p in P] for s_ in('Left','Right') for P in(('UpperArm','LowerArm','Hand'),('UpperLeg','LowerLeg','Foot'))]
CH=np.array([1,1,1,1,1,.35,.6],np.float32)
def bcost(Q,vb,O,k,sig):
    Q=np.asarray(Q); Rj=R.from_rotvec(Q[:,3:].reshape(-1,3)).as_matrix().reshape(len(Q),F.n,3,3); out=np.zeros(len(Q)); r=F.rig; kr=F.ker(sig)
    for (v,b),(o,sw) in zip(vb,O): rd.batch_cost(Q[:,:3].copy(),Rj,r.par,r.c0,r.c1,r.size,F.tex,F.isHead,F.noseC,F.noseS,*scaled(v,b,k),rd.C,rd.FCOL,kr,o,sw,.35,out)
    return out
def limbsearch(q,im,n=120,seed=0,views=None,limbs=None):
    rng=np.random.default_rng(seed); vb=[(v,ubox(q,v,f,30)) for v,f in zip(views or V,im)]
    O=[F.obs(f,v,b,.25,1.2,ignore(q,v,b,f,110)) for (v,b),f in zip(vb,im)]; O=[(o,(np.sqrt(w)[...,None]*CH).astype(np.float32)) for o,w in O]; best=bcost([q],vb,O,.25,1.2)[0]
    names=F.rig.names; order=[l for l in LIMB] if limbs is None else [LIMB[i] for i in limbs]
    A_,B_=[l for l in LIMB if l[1] in KNEE]; m=n*3; Q=np.repeat(q[None],m,0)   # both legs at once (escapes left/right mix-ups)
    for L in(A_,B_):
        sd=1 if names[L[0]].startswith('Right') else -1; r=R.random(m*7,rng=rng); d=r.apply([0,-1,0]); r=r[(d[:,1]<.55)&(abs(r.as_euler('YXZ')[:,0])<1.2)&(d[:,0]*sd>-.6)][:m]
        rv=r.as_rotvec(); k=np.resize(np.arange(len(rv)),m); u=3+3*L[0]; Q[:,u:u+3]=rv[k]; Q[:,3+3*L[1]:6+3*L[1]]=0; Q[:,3+3*L[1]]=-rng.uniform(0,2.2,m); Q[:,3+3*L[2]:6+3*L[2]]=0
    c=bcost(Q,vb,O,.25,1.2); t=np.argsort(c)[:8]; pop,pc=Q[t],c[t]; sg=.35
    for _ in range(7):
        k=np.repeat(np.arange(len(pop)),8); D=pop[k].copy()
        for L in(A_,B_):
            u=3+3*L[0]; D[:,u:u+3]=(R.from_rotvec(D[:,u:u+3])*R.from_rotvec(rng.normal(0,sg,(len(D),3)))).as_rotvec(); D[:,3+3*L[1]]=-np.clip(abs(D[:,3+3*L[1]])+rng.normal(0,sg*1.4,len(D)),0,2.5)
        c=bcost(D,vb,O,.25,1.2); X=np.vstack([pop,D]); xc=np.r_[pc,c]; t=np.argsort(xc)[:8]; pop,pc=X[t],xc[t]; sg*=.72
    if pc[0]<best: best,q=pc[0],pop[0].copy()
    for sweep in range(2):
        rng.shuffle(order)
        for L in order:
            leg=L[1] in KNEE; u=3+3*L[0]; e=3+3*L[1]; hnd=3+3*L[2]; sd=1 if names[L[0]].startswith('Right') else -1
            r=R.random(n*5,rng=rng); d=r.apply([0,-1,0]); tw=r.as_euler('YXZ')[:,0]; ok=(d[:,1]<.55)&(abs(tw)<1.2)&(d[:,0]*sd>-.6) if leg else d[:,0]*sd>-.75
            r=r[ok][:n]; r2=R.from_rotvec(q[u:u+3])*R.from_rotvec(rng.normal(0,.45,(n//2,3))); rv=np.vstack([r.as_rotvec(),r2.as_rotvec()]); m=len(rv)
            fl=np.r_[rng.uniform(0,2.3,len(r)),np.clip(abs(q[e])+rng.normal(0,.5,len(r2)),0,2.5)]
            Q=np.repeat(q[None],m,0); Q[:,u:u+3]=rv; Q[:,e:e+3]=0; Q[:,e]=-fl if leg else fl; Q[:,hnd:hnd+3]=0
            c=bcost(Q,vb,O,.25,1.2); top=np.argsort(c)[:5]; pop=np.vstack([Q[top],q[None]]); pc=np.r_[c[top],best]; sg=.3
            for _ in range(5):   # small evolution around the best poses
                k=np.repeat(np.arange(len(pop)),6); D=pop[k].copy(); D[:,u:u+3]=(R.from_rotvec(D[:,u:u+3])*R.from_rotvec(rng.normal(0,sg,(len(D),3)))).as_rotvec(); x=abs(D[:,e])+rng.normal(0,sg*1.4,len(D)); D[:,e]=np.clip(x,0,2.5)*(-1 if leg else 1)
                c=bcost(D,vb,O,.25,1.2); A=np.vstack([pop,D]); ac=np.r_[pc,c]; t=np.argsort(ac)[:5]; pop,pc=A[t],ac[t]; sg*=.65
            if pc[0]<best-1e-6: best,q=pc[0],pop[0].copy()
    return q
def fitframe(cands,im,levels=((.25,2.6,5),(.25,1.4,5),(.5,1.,5)),wt=.3,views=None):
    """cands: start poses; all run on the coarse level, the best continues"""
    vs=views or V; best=None
    for base in cands:
        w=np.r_[np.full(3,2.),np.full(3*F.n,wt)]; pr=[(base,w),anat(base)]
        vb=[(v,ubox(base,v,f,20)) for v,f in zip(vs,im)]; ig=[ignore(base,v,b,f) for (v,b),f in zip(vb,im)]
        q,c=F.solve(base,vb,im,levels=levels[:-1],prior=pr,ign=ig)
        if best is None or c<best[1]: best=(q,c,pr)
    q,c,pr=best
    for l in levels[-1:]:
        vb=[(v,ubox(q,v,f,12)) for v,f in zip(vs,im)]; ig=[ignore(q,v,b,f) for (v,b),f in zip(vb,im)]; q,c=F.solve(q,vb,im,levels=(l,),prior=pr,ign=ig)
    return q,c
if __name__=='__main__':
    a,b,src,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; q=np.load(src); st=1 if b>a else -1; res={}; pv=None; hist=[]; t=time.time()
    for r_ in range(3): q,_=fitframe([limbsearch(q,load(a),seed=90+r_)],load(a))
    for i in range(a,b+st,st):
        im=load(i); c=[q]
        if pv is not None: c.append(F.retract(q,.8*F.diff(q,pv)))
        n,cost=fitframe(c,im); hist.append(cost); bad=cost>1.12*np.median(hist[-6:]) or i%4==0 or len(hist)<3
        alt,ac=fitframe([limbsearch(n,im,seed=i)],im) if bad else (n,cost); lost=ac<cost*.97
        if lost: n,cost=alt,ac
        pv,q=(q if not lost else None),n; res[i]=np.r_[q,cost]; print(i,round(cost,1),'*' if lost else '',round(time.time()-t,1),flush=True)
        if i%5==0: np.save(out,np.array([np.r_[k,v] for k,v in res.items()]))
    np.save(out,np.array([np.r_[k,v] for k,v in res.items()]))
