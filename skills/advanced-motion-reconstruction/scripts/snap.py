"""gives fast hits their sharpness back after the smoothing: where the smoothed pose is clearly worse in the picture, each body part goes back towards its single-frame pose, softly in time (no one-frame pops).
python snap.py KIND raw.npz smooth.npz out.npz"""
import sys; SN=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *; from mvsmooth import cols,mixq; from mvfull import toworld; from scipy.ndimage import gaussian_filter1d
def groups(S,k,nq): return cols(k,S.rig,nq)
def mixg(a,b,w,CO):
    """a -> b by w per group"""
    o=a.copy()
    for (ro,pl),x in zip(CO,w):
        if x<=0: continue
        o[pl]=a[pl]*(1-x)+b[pl]*x
        for r in ro: p=R.from_rotvec(a[r:r+3]); o[r:r+3]=(p*R.from_rotvec(x*(p.inv()*R.from_rotvec(b[r:r+3])).as_rotvec())).as_rotvec()
    return o
def jobs_(a):
    k,i,im,qs,qr=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.half=False; CO=groups(S,k,len(qs)); f=lambda q:sum(S.begin(q,60).ch(q)); w=np.zeros(len(CO)); cs=f(qs); cr=f(qr); best=cs
    if cs-cr>.12:
        for _ in range(2):
            for g in range(len(CO)):
                for x in(.5,1.):
                    if x==w[g]: continue
                    v=w.copy(); v[g]=x; c=f(mixg(qs,qr,v,CO))
                    if c+.09*v.sum()<best+.09*w.sum(): best=c; w=v
    return i,w,cs,cr,best
def cst(a):
    k,i,im,q=a; global S_
    if 'S_' not in globals(): S_=MP(k,C.Z)
    S=S_; S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.half=False; return i,sum(S.begin(q,60).ch(q))
if __name__=='__main__':
    import fastch; fastch.install(); k,raw,smo,out=SN[1:5]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0)
    a=np.load(raw); b=dict(np.load(smo)); lev=np.load(smo+'.lev.npz')['A'][1];   # target = lightly smoothed level (window 1.3 frames), not the raw single frames: no shaking comes back
    f=b['fr'].astype(int); assert (a['fr'].astype(int)==f).all(); f0=f[0]; t=time.time(); Qs=b['Q']; N=len(f); Qr=toworld(lev,Z['psi'][:N],Z['pos'][:N]); W=None; cs=np.zeros(N); cr=np.zeros(N); be=np.zeros(N)
    ALL=f.tolist(); 
    with mp.get_context('fork').Pool(4) as p:
        for s in range(0,N,600):
            for i,w,x,y,z in p.imap(jobs_,((k,i,im,Qs[i-f0],Qr[i-f0]) for i,im in frames(k,ALL[s:s+600])),4):
                if W is None: W=np.zeros((N,len(w)))
                W[i-f0]=w; cs[i-f0]=x; cr[i-f0]=y; be[i-f0]=z
            print(s,round((time.time()-t)/60,1),'min',flush=True)
    V=np.clip(gaussian_filter1d(W,1.2,axis=0)*1.2,0,1); S0=MP(k,Z); CO=groups(S0,k,Qs.shape[1]); Qn=np.array([mixg(Qs[j],Qr[j],V[j],CO) for j in range(N)]); m=(V.max(1)>.02); cn=cs.copy()
    with mp.get_context('fork').Pool(4) as p:
        for s in range(0,N,600):
            for i,x in p.imap(cst,((k,i,im,Qn[i-f0]) for i,im in frames(k,[x for x in ALL[s:s+600] if m[x-f0]])) if m[s:s+600].any() else [],4): cn[i-f0]=x
    # a frame whose blend is worse than the smoothed one keeps the smoothed one (only if its neighbours do as well: no pops)
    bad=gaussian_filter1d((cn>cs+.05).astype(float),.9)*1.25; V=V*(1-np.clip(bad,0,1))[:,None]; Qn=np.array([mixg(Qs[j],Qr[j],V[j],CO) for j in range(N)])
    G=toworld(Qn,Z['psi'][:N] if len(Z['psi'])>=N else Z['psi'],Z['pos'][:N],-1); pr=lambda n,x:print(n,'median %.3f p90 %.3f p97 %.3f p99 %.3f'%tuple(np.percentile(x,[50,90,97,99]))); pr('single',cr); pr('smooth',cs); pr('greedy',be); pr('final ',cn); print('frames touched',int(m.sum()),'parts',(V>.05).sum(0))
    b.update(Q=Qn,G=G,w=V,cr=cr,cs=cs); b['c']=np.stack([cn,0*cn],1); np.savez(out,**b)
