"""whole moveset as one clean continuous motion. python mvfull.py KIND a b -> mv/full_KIND.npz
G: pose in the HumanoidRootPart frame (root part x=z=0, facing -z, floor y=0 at H0), psi/pos: heading and place of the root part in the world, fy: floor height in the HRP frame, wall: wall travel"""
import sys; from mvloops import *; from hidden import repair
AIRL=('Jump','Fall','Fly','Climb')
def rootpath(kind,fr):
    t=np.load(f'mv/tr_{kind}.npy'); t={int(r[0]):r for r in t}; N=len(fr); lab=[next((x for x in TL[kind] if x[0]<=f<=x[1]),None) for f in fr]; V=np.zeros((N,4)); n=np.zeros(N)
    for i,f in enumerate(fr):
        if f in t: V[i]=t[f][1:5]; n[i]=t[f][5]
    i=np.arange(N); g=n>=18
    for j in range(4): V[:,j]=np.interp(i,i[g],V[g,j])
    med=median_filter(V,(5,1)); V=np.where(np.abs(V-med)>np.array([.12,.12,.012,.012]),med,V); V=gaussian_filter1d(V,1.2,axis=0)
    name=[x[2] if x else '' for x in lab]; air=np.array([(m in AIRL) for m in name]); climb=np.array([m=='Climb' for m in name])
    if climb.any(): w={int(r[0]):r for r in np.load(f'mv/wall_{kind}.npy')}; 
    psi=np.zeros(N); pos=np.zeros((N,2)); lH=np.zeros(N); wl=np.zeros((N,2))
    for k in range(1,N):
        psi[k]=psi[k-1]-(0 if climb[k] else V[k,2]); c,s=np.cos(psi[k]),np.sin(psi[k]); d=V[k,:2]*(0 if climb[k] else 1); pos[k]=pos[k-1]+[c*d[0]+s*d[1],-s*d[0]+c*d[1]]; lH[k]=lH[k-1]+V[k,3]*(air[k])
        wl[k]=wl[k-1]+([-w[fr[k]][1],w[fr[k]][2]] if climb[k] and fr[k] in w else [0,0])
    # height: grounded frames sit on the floor; airborne pieces are bent so that they start and end on it
    h=np.exp(lH); H=np.ones(N); k=0
    while k<N:
        if air[k]:
            e=k
            while e+1<N and air[e+1]: e+=1
            s=h[k:e+1]/h[max(0,k-1)]; end=s[-1] if (e+1<N) else 1.; 
            cl=climb[k:e+1].any(); 
            H[k:e+1]=s if cl else np.exp(np.log(s)-np.log(end)*np.linspace(0,1,e-k+1)); k=e+1
        else: k+=1
    # climbing height: every climb starts on the floor; the fall afterwards goes back to it; the long climb ends on the platform
    ch=np.zeros(N); k=0; top=0.; edge=None
    while k<N:
        if climb[k]:
            e=k
            while e+1<N and climb[e+1]: e+=1
            dy=np.r_[0,np.clip(np.diff(wl[k:e+1,1]),-.125,.125)]; h_=np.cumsum(dy); q=e
            if fr[e]>4400: h_=np.minimum(h_,h_[min(e-k,4452-fr[k])]); top=h_[-1]; edge=k
            ch[k:e+1]=h_-h_[0]
            if fr[e]>4400:
                while q+1<N and fr[q+1]<=4648: q+=1; ch[q]=top
                g=e; 
                for m in range(k,q+1):   # over the edge onto the platform
                    u=np.clip((fr[m]-4440)/32,0,1); u=u*u*(3-2*u); pos[m]+=np.array([-np.sin(psi[min(m,e)]),-np.cos(psi[min(m,e)])])*2.6*u
                for m in range(q+1,N): pos[m]+=np.array([-np.sin(psi[e]),-np.cos(psi[e])])*2.6
            else:
                g=e
                while g+1<N and (name[g+1] in('Fall','Climb','') ): g+=1
                n_=g-e; ch[e+1:g+1]=ch[e]*(1-(np.arange(1,n_+1)/max(1,n_))**2)
            k=g+1 if fr[e]<4400 else q+1
        else: k+=1
    H_=H.copy(); m=ch>0; H[m]=1+ch[m]/REFH[kind]; 
    # flights: the floor flow gives the height relative to a known height (ground at take-off, or the platform jump = platform + normal jump height); the fast fall at the end is a free fall
    l=np.cumsum(V[:,3]*air); k=0
    while k<N:
        if name[k]!='Fly': k+=1; continue
        e=k
        while e+1<N and name[e+1]=='Fly': e+=1
        a_=k
        while a_>0 and air[a_-1]: a_-=1
        f=e
        while f+1<N and name[f+1]=='Fall': f+=1
        if ch[a_]>0 or (top>0 and fr[a_]<4649<=fr[k]):
            t0=int(np.nonzero(fr==4612)[0][0]); ap=t0+20; u=(np.arange(t0,ap+1)-t0)/20; hh=top+7.1*(1-(1-u)**2); H[t0:ap+1]=1+hh/REFH[kind]; H[ap:e+1]=H[ap]*np.exp(l[ap:e+1]-l[ap])
        elif f>e: H[a_:e+1]=np.exp(l[a_:e+1]-l[max(0,a_-1)])
        else: k=e+1; continue
        if f>e:
            n_=f-e; H[e+1:f+1]=1+(H[e]-1)*(1-(np.arange(1,n_+1)/n_)**2)
        x=slice(max(0,k-3),f+1); H[x]=np.maximum(1.,gaussian_filter1d(H,1.5)[x]); k=f+1
    if (~climb&air).any():   # the measured travel is in camera heights: scale it with the height
        d=np.diff(pos,axis=0,prepend=pos[:1]); d[air&~climb]*=H[air&~climb][:,None]; 
        if top>0:   # the curve run on the small platform: too little floor to track, so the measured run speed (24.5) along the heading is used (ESTIMATED path)
            pf=(fr>=4549)&(fr<=4612); v=24.5/60*np.clip((fr-4548)/8,0,1); d[pf]=(np.stack([-np.sin(psi),-np.cos(psi)],1)*v[:,None])[pf]
        pos=np.cumsum(d,0)
    global CTOP,CEDGE; CTOP=top; CEDGE=edge
    return psi,pos,H,wl,air,climb,name
REFH={}
from scipy.ndimage import median_filter
def toworld(Q,psi,pos,sg=1):
    O=Q.copy(); Ry=R.from_euler('Y',psi[:,None])
    if sg>0: O[:,:3]=Ry.apply(Q[:,:3]); O[:,[0,2]]+=pos; O[:,3:6]=(Ry*R.from_rotvec(Q[:,3:6])).as_rotvec()
    else: x=Q[:,:3].copy(); x[:,[0,2]]-=pos; O[:,:3]=Ry.inv().apply(x); O[:,3:6]=(Ry.inv()*R.from_rotvec(Q[:,3:6])).as_rotvec()
    return O
def soft(kind,S,n,lim):
    """only where the track jumps (second difference of the pose > lim): wider smoothing, faded in and out over 6 frames"""
    S=S.copy(); tot=0
    for _ in range(3):
        f=feats(kind,S); s=np.r_[0,np.linalg.norm(np.diff(f,2,axis=0),axis=1),0]; bad=s>lim; tot+=int(bad.sum()) if _==0 else 0
        if not bad.any(): break
        w=np.zeros(len(S)); idx=np.nonzero(bad)[0]
        for d in range(7): w[np.clip(idx-d,0,len(S)-1)]=np.maximum(w[np.clip(idx-d,0,len(S)-1)],1-d/7); w[np.clip(idx+d,0,len(S)-1)]=np.maximum(w[np.clip(idx+d,0,len(S)-1)],1-d/7)
        O=S.copy(); X=[0,1,2]+list(range(3+3*n,S.shape[1])); t0=np.arange(-8,9)
        for i in np.nonzero(w>0)[0]:
            j=np.clip(i+t0,0,len(S)-1); g=np.exp(-.5*(t0/(.3+2.7*w[i]))**2); g/=g.sum(); O[i,X]=g@S[np.ix_(j,X)]
            for k in range(n): q=R.from_rotvec(S[j,3+3*k:6+3*k]); c=q[8]; O[i,3+3*k:6+3*k]=(c*R.from_rotvec(g@(c.inv()*q).as_rotvec())).as_rotvec()
        S=O
    print(kind,'softened frames',tot); return S
def headfix(kind,S,name,cap=28.,ycap=48.,badt=42.):
    """the head is the least certain part (a small, nearly round, one-coloured block): outside of lying flight it may lean at most `cap` degrees in the world and turn at most `ycap` against the chest"""
    r=FT[kind].rig; h=r.idx['Head']; p=r.par[h]; W,T=world(kind,S); W=np.array(W); S=S.copy(); fly=gaussian_filter1d(np.array([float(n=='Fly') for n in name]),4); N=len(S); M=np.zeros((N,3,3)); ch=0; raw=np.degrees(np.arccos(np.clip(W[:,h,1,1],-1,1))); bad=gaussian_filter1d(np.maximum.reduce([np.roll((raw>badt).astype(float)*(fly<.3),j) for j in range(-10,11)]),4)   # tracking lost the head there: nearly upright, as in the video
    for i in range(N):
        A=W[i,h]; up=A[:,1]; t=np.degrees(np.arccos(np.clip(up[1],-1,1))); lim=cap+fly[i]*60-bad[i]*(cap-8)
        if t>lim: ax=np.cross(up,[0,1,0]); ax/=np.linalg.norm(ax)+1e-9; A=R.from_rotvec(np.radians(t-lim)*ax).as_matrix()@A; ch+=1
        L=W[i,p].T@A; y=np.degrees(np.arctan2(L[0,2],L[2,2]))
        if abs(y)>ycap: L=R.from_euler('Y',np.sign(y)*ycap-y,degrees=True).as_matrix()@L
        M[i]=L
    q=R.from_matrix(M); t0=np.arange(-6,7); g=np.exp(-.5*(t0/2.2)**2); g/=g.sum(); rv=np.zeros((N,3))
    for i in range(N): j=np.clip(i+t0,0,N-1); rv[i]=(q[i]*R.from_rotvec(g@(q[i].inv()*q[j]).as_rotvec())).as_rotvec()
    # the pose vector holds local or world rotations: use whichever the rig uses
    b=slice(3+3*h,6+3*h); loc=np.linalg.norm((R.from_rotvec(S[0,b])*R.from_matrix(W[0,p].T@W[0,h]).inv()).as_rotvec())<1e-4; assert loc,'head is not stored as local rotation'
    S[:,b]=rv; print(kind,'head leaning too far, limited in',ch,'frames'); return S
def build(kind,a,b,pinfeet=True):
    fr,Q,c=track(kind,a,b); assert (np.diff(fr)==1).all(),'missing frames'; n=FT[kind].rig.n; x0,z0,y0=reference(kind); S=repair(kind,smooth_track(fr,Q,c,n)); S=soft(kind,S,n,1.1 if kind=='R6' else 1.4); REFH[kind]=-y0; psi,pos,H,wl,air,climb,name=rootpath(kind,fr)
    S=headfix(kind,S,name); gr=~air; W,T=world(kind,S); lo=soles(kind,W,T)[1].min(1); i=np.arange(len(fr)); m=minimum_filter1d(lo,9)-y0
    for _ in range(3):
        W,T=world(kind,S); lo=soles(kind,W,T)[1].min(1); m=minimum_filter1d(lo,9)-y0; m=gaussian_filter1d(np.interp(i,i[gr],np.clip(m[gr],-1.2,1.2)),4); ray=S[:,:3]/S[:,1:2]; S[:,:3]-=ray*(m*np.where(gr,1,.7))[:,None]
    G=shift(S,x0,z0,y0); rep={}
    if pinfeet:
        Wd=toworld(G,psi,pos); W,T=world(kind,Wd); P,lo=soles(kind,W,T); sp=np.linalg.norm(np.gradient(P,axis=0)[:,:,[0,2]],axis=2)*60; body=np.linalg.norm(np.gradient(pos,axis=0),axis=1)*60; ST=[spans((lo[:,f]<.16)&gr&(gaussian_filter1d(sp[:,f],1.)<np.maximum(3.,.5*body))) for f in(0,1)]
        ST=[[(p,min(p+45,q)) for a_,q in s for p in range(a_,q-3,46)] for s in ST]; Pn,ST=pintrim(kind,Wd,ST); sl,mn=slide(kind,Pn,ST); rep=dict(stances=sum(map(len,ST)),slide_max=float(max(sl)),slide_med=float(np.median(sl)),moved=float(np.percentile(abs(Pn-Wd),99.9))); G2=toworld(Pn,psi,pos,-1)
        # stop the body from sinking below the floor in grounded frames
        G=G2
    if pinfeet:
        import contactfix; G=toworld(contactfix.fix(kind,toworld(G,psi,pos),gr),psi,pos,-1)
    W,T=world(kind,G); y=low(kind,W,T)[...,1].min((1,2)); G[:,1]+=np.where(gr&(y<0),-y,0)
    print(kind,'frames',len(fr),rep,'lowest corner grounded',y[gr].min().round(3)); fy=-(H-1)*(-y0)
    np.savez(f'mv/full_{kind}.npz',fr=fr,G=G,psi=psi,pos=pos,fy=fy,wl=wl,climb=climb,air=air,ref=np.array([x0,z0,y0]),c=c,top=CTOP,edge=-1 if CEDGE is None else CEDGE); return G
if __name__=='__main__': build(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
