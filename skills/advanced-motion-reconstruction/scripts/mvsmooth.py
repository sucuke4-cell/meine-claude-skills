"""from single-frame solutions to one calm motion. python mvsmooth.py KIND r2.npz out.npz [a b]
For every body part and frame: the widest smoothing window that does not make the picture (both cameras) worse. Fast hits keep their sharpness, slow parts lose the measuring noise.
Local quadratic regression (keeps peaks), weights: distance in time * quality of the frame * robust (outliers drop out)."""
import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA; import refitall as RA, time
from scipy.ndimage import gaussian_filter1d,median_filter,minimum_filter1d; from mvfull import toworld
SG=(.0,1.3,2.4,4.2,7.); LAM={'R6':.035,'R15':.035}
GR={'R6':lambda r:[['Torso'],['Head'],['Left Leg'],['Right Leg'],['Left Arm'],['Right Arm']],'R15':lambda r:[['LowerTorso','UpperTorso'],['Head']]+[[s+p for p in ps] for ps in(('UpperLeg','LowerLeg','Foot'),('UpperArm','LowerArm','Hand')) for s in('Left','Right')]}
def cols(kind,rig,nq):
    """columns of the pose vector per group: (rotation slices, plain columns)"""
    o=[]; nr=3+3*rig.n
    for g,names in enumerate(GR[kind](rig)):
        ro=[]; pl=[]
        for nm in names:
            k=rig.idx[nm]; ro.append(3+3*k)
            if k and nq>nr: pl+=list(range(nr+3*(k-1),nr+3*k))
        if g==0: pl=[0,1,2]+pl
        o.append((ro,pl))
    return o
def wreg(t,Y,w):
    """robust weighted quadratic fit, value at t=0"""
    A=np.stack([np.ones_like(t),t,t*t],1); u=w.copy()
    for _ in range(4):
        B=A*u[:,None]; M=A.T@B+np.diag([1e-9,1e-6,1e-5]); c=np.linalg.solve(M,B.T@Y); e=np.linalg.norm(Y-A@c,axis=1); s=1.48*np.median(e[w>.05*w.max()])+1e-4; u=w/(1+(e/(2.*s))**2)
    return c[0]
def smooth(G,q,sg,rots,plain):
    """G frames x dof, q quality weight"""
    N=len(G); O=G.copy(); H=int(np.ceil(2.6*sg)); H=max(H,3)
    for i in range(N):
        j=np.arange(max(0,i-H),min(N,i+H+1)); t=(j-i).astype(float); w=np.exp(-.5*(t/sg)**2)*q[j]
        if plain: O[i,plain]=wreg(t,G[np.ix_(j,plain)],w)
        for r in rots:
            q_=R.from_rotvec(G[j,r:r+3]); c=q_[int(np.argmax(w))]; 
            for _ in range(2): d=(c.inv()*q_).as_rotvec(); c=c*R.from_rotvec(wreg(t,d,w))
            O[i,r:r+3]=c.as_rotvec()
    return O
def mixq(A,l,C):
    """pose from the level stack A (levels x dof) with a (fractional) level per group"""
    o=A[0].copy()
    for (ro,pl),x in zip(C,l):
        a=int(np.floor(x)); b=min(a+1,len(A)-1); f=x-a; o[pl]=A[a,pl]*(1-f)+A[b,pl]*f
        for r in ro:
            if f<1e-6: o[r:r+3]=A[a,r:r+3]
            else: p=R.from_rotvec(A[a,r:r+3]); o[r:r+3]=(p*R.from_rotvec(f*(p.inv()*R.from_rotvec(A[b,r:r+3])).as_rotvec())).as_rotvec()
    return o
def w1(q,psi,p): return toworld(q[None],np.array([psi]),p[None])[0]
def pick(a):
    i,im,A,psi,p=a; S=ST; S.at(im,i,RA.u_(K,i)); L=len(A); l=np.full(len(C_),L-1); f=lambda l:sum(S.ch(w1(mixq(A,l,C_),psi,p))); best=f(l)+0; raw=f(np.zeros(len(C_),int)); lam=LAM[K]
    for ps in range(2):
        ch=False
        for g in range(len(C_)):
            s=[]
            for x in range(L):
                m=l.copy(); m[g]=x; s.append((best if x==l[g] else f(m))+lam*(L-1-x))
            x=int(np.argmin(s))
            if x!=l[g]: best=s[x]-lam*(L-1-x); l[g]=x; ch=True
        if not ch: break
    return i,l,best,raw
def callev(s): return globals()['lev'](s)
def init(k,z):
    global ST; ST=MV(k,z)
def final(a): i,im,q=a; ST.at(im,i,RA.u_(K,i)); return i,ST.ch(q)
if __name__=='__main__':
    import fastch; fastch.install()
    K,src,out=sys.argv[1:4]; r=np.load(src); Z=loadz(K); import mvcam; mvcam.worldcam(K,float(np.load(f'fit/fy0_{K}.npy'))); fr=r['fr']; a,b=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (fr[0],fr[-1]); m=(fr>=a)&(fr<=b); fr=fr[m]; assert (np.diff(fr)==1).all(); Q=r['Q'][m]; c=r['c'][m].sum(1); j=fr-int(Z['fr'][0]); psi,pos=Z['psi'][j],Z['pos'][j]; G=toworld(Q,psi,pos,-1); rig=Fitter(K).rig if not hasattr(MV,'rig') else MV.rig; C_=cols(K,rig,G.shape[1]); t0=time.time()
    ref=np.minimum(median_filter(c,41),2.2); q=1/(1+(np.maximum(0,c-ref)/.18)**2)+.02
    def lev(s):
        if s==0: return G
        O=G.copy()
        for ro,pl in C_: X=smooth(G,q,s,ro,pl); idx=pl+[x for r_ in ro for x in range(r_,r_+3)]; O[:,idx]=X[:,idx]
        return O
    globals()['lev']=lev
    with mp.get_context('fork').Pool(4) as p: A=np.stack(p.map(callev,SG,1))
    print('levels',round(time.time()-t0),'s',flush=True); np.savez(out+'.lev.npz',A=A)
    with mp.get_context('fork').Pool(4,init,(K,Z)) as p:
        o=[]
        for x in p.imap(pick,((i,im,A[:,i-fr[0]],psi[i-fr[0]],pos[i-fr[0]]) for i,im in frames(K,range(fr[0],fr[-1]+1))),4):
            o.append(x)
            if len(o)%200==0: print(len(o),round((time.time()-t0)/60,1),'min',flush=True)
        L=np.array([x[1] for x in o]).astype(float); best=np.array([x[2] for x in o]); raw=np.array([x[3] for x in o])
        S_=minimum_filter1d(median_filter(L,(5,1)),3,axis=0); S_=np.clip(gaussian_filter1d(S_,2.,axis=0),0,len(SG)-1); F=np.array([mixq(A[:,n],S_[n],C_) for n in range(len(fr))]); Fw=toworld(F,psi,pos)
        fc=dict(p.imap(final,((i,im,Fw[i-fr[0]]) for i,im in frames(K,range(fr[0],fr[-1]+1))),4)); cc=np.array([fc[i] for i in fr])
    np.savez(out,fr=fr,G=F,Q=Fw,c=cc,c0=r['c'][m],lev=S_); print('cost single frames %.3f  best levels %.3f  final %.3f (p90 %.3f -> %.3f)'%(np.median(raw),np.median(best),np.median(cc.sum(1)),np.percentile(raw,90),np.percentile(cc.sum(1),90)),'mean level per group',S_.mean(0).round(1),round((time.time()-t0)/60,1),'min')
