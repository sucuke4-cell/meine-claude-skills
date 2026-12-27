"""head direction WITHOUT the head outline: the neck point comes from the (well fitted) body, yaw and pitch are turned until our nose lies on the nose of the film.
The outline search (nose.py) can slip on ground that has the colour of the head; the nose itself is found safely. python nosesolve.py KIND -> mv/nosesolve_KIND.npz (A = yaw pitch roll, ok, e = rest in px)"""
import sys; NSO=sys.argv[:]
if __name__=='__main__': sys.argv=['x',NSO[1]]
from nosepx import *; import headapply as HA
def pivot(k,z,W,T):
    h=FT[k].rig.idx['Head']; a=3+3*h; AA=[];BB=[]
    for ax,an in(('X',50),('Y',50),('Z',50)):
        g=z['G'].copy(); g[:,a:a+3]=(R.from_rotvec(g[:,a:a+3])*R.from_euler(ax,an,degrees=True)).as_rotvec(); W2,T2=world(k,g); AA.append((W[:,h]-np.array(W2)[:,h]).reshape(-1,3)); BB.append((T[:,h]-np.array(T2)[:,h]).reshape(-1))
    c=np.linalg.lstsq(np.concatenate(AA),np.concatenate(BB),rcond=None)[0]; return T[:,h]-W[:,h]@c,c,h
def shift(k,F):
    """what is left between our torso and the one of the film in the small view (qa_pic)"""
    r=np.load(f'mv/qapic_{k}.npy'); j=0 if k=='R6' else FT[k].rig.idx['UpperTorso']; r=r[(r[:,1]==1)&(r[:,2]==j)&~np.isnan(r[:,3])]; r=r[np.argsort(r[:,0])]; s=np.stack([HA.gaussian_filter1d(np.clip(HA.median_filter(r[:,c],7),-2,2),1.) for c in(6,7)],1);   # a torso that is hardly visible gives wrong shifts
    return np.stack([np.interp(F,r[:,0],s[:,c]) for c in(0,1)],1)
OFF={'R6':np.zeros(2),'R15':np.zeros(2)}
def off(k):
    """the whole head sits a little beside ours in the small view (outline and nose say the same): fixed shift in px, file fit/noseoff_KIND.npy"""
    p=f'fit/noseoff_{k}.npy'; return np.load(p) if __import__('os').path.exists(p) else np.zeros(2)
def eul(a): return HA.euler(np.atleast_2d(a)).as_matrix()
if __name__=='__main__':
    k=NSO[1]; z=loadz(k); f0=int(z['fr'][0]); W,T=world(k,z['G']); W=np.array(W); T=np.array(T); P,c,h=pivot(k,z,W,T); nc=np.asarray(FT[k].noseC); par=FT[k].rig.par[h]; O=np.load(f'mv/nose_{k}.npy'); F=O[:,0].astype(int); J=F-f0; print(k,'pivot->centre',c.round(3)); A0,ok0=HA.measured(k,z,W); s=shift(k,F)+off(k)
    seen=(O[:,9]>.3); X=HA.reg(W,par); B=HA.fit(X[J][ok0[J]],A0[J][ok0[J]]) if False else HA.fit(X,A0); pr=HA.limit(X@B); roll=np.where(np.isnan(A0[:,2]),pr[:,2],A0[:,2]); roll=HA.gaussian_filter1d(HA.median_filter(roll,9),2.); A=np.full((len(z['fr']),3),np.nan); e=np.full(len(A),np.nan); sens=e.copy(); cur=HA.gaussian_filter1d(HA.median_filter(np.where(np.isnan(A0),pr,A0),(9,1)),1.,axis=0)
    CP=np.load('fit/campath.npy')[0 if k=='R6' else 1]
    for n in np.nonzero(seen)[0]:
        j=J[n]; v=cam(k,int(F[n])); t=O[n,6:8]-s[n]
        if CP[F[n]]<-40:   # camera from the side: only the nodding can be seen, the turn stays straight (weak pull)
            ff=lambda a:proj(v,P[j]+eul(np.r_[a,roll[j]*0])[0]@(c+nc))[:2]; best=None; pw=np.array([1/6.,1/40.])
            for p0 in(-40.,-15.,10.,35.):
                a=np.array([0.,p0])
                for _ in range(14):
                    q=ff(a); Jc=np.stack([(ff(a+d)-q)/2. for d in(np.array([2.,0]),np.array([0,2.]))],1); g=np.linalg.solve(Jc.T@Jc+np.diag(pw**2),Jc.T@(t-q)-a*pw**2); a=np.clip(a+np.clip(g,-10,10),(-40,-65),(40,60))
                u=np.hypot(*(ff(a)-t))+.02*abs(a[1])+.05*abs(a[0])
                if best is None or u<best[0]: best=(u,a,np.hypot(*(ff(a)-t)),1.)
            A[j]=np.r_[best[1],0]; e[j]=best[2]; sens[j]=1. if best[2]<3 else 0; e[j]=min(e[j],1.4) if best[2]<3 else 9.; continue
        f=lambda a:proj(v,P[j]+eul(np.r_[a,roll[j]])[0]@(c+nc))[:2]; best=None
        for st in(cur[j,:2],pr[j,:2],np.zeros(2),np.array([0,-30.])):
            a=st.astype(float).copy()
            for _ in range(12):
                q=f(a); Jc=np.stack([(f(a+d)-q)/2. for d in(np.array([2.,0]),np.array([0,2.]))],1); g=np.linalg.solve(Jc.T@Jc+np.eye(2)*(1/25.)**2,Jc.T@(t-q)+(pr[j,:2]-a)*(1/25.)**2); a=np.clip(a+np.clip(g,-12,12),(-75,-75),(75,60))
            q=f(a); u=np.hypot(*(q-t))+.012*np.hypot(*(a-cur[j,:2])); 
            if best is None or u<best[0]: best=(u,a,np.hypot(*(q-t)),np.linalg.svd(Jc,compute_uv=False)[-1])
        if best[2]>.5 or best[3]<.12:   # looking up along the edge of what can be seen: the outline roll is unsafe there, try a straight head
            r0=roll[j]; roll[j]=0.; a=pr[j,:2]*np.array([0,1.])
            for _ in range(14):
                q=f(a); Jc=np.stack([(f(a+d)-q)/2. for d in(np.array([2.,0]),np.array([0,2.]))],1); g=np.linalg.solve(Jc.T@Jc+np.eye(2)*(1/25.)**2,Jc.T@(t-q)+(pr[j,:2]*np.array([0,1.])-a)*(1/25.)**2); a=np.clip(a+np.clip(g,-12,12),(-75,-75),(75,60))
            d_=np.hypot(*(f(a)-t))
            if d_<best[2]+.15: best=(0,a,d_,best[3]); r0=0.
            roll[j]=r0
        A[j]=np.r_[best[1],roll[j]]; e[j]=best[2]; sens[j]=best[3]
    ok=~np.isnan(e)&(((e<1.5)&(sens>.12))|((e<.8)&(sens>.055))); np.savez(f'mv/nosesolve_{k}.npz',fr=z['fr'],A=A,ok=ok,e=e,sens=sens,A0=A0,ok0=ok0); fr=z['fr'].astype(int); print('seen %.3f usable %.3f rest px median %.2f p90 %.2f'%(seen.mean(),ok.mean(),*np.nanpercentile(e,[50,90])),'step deg median new %.2f old %.2f'%(np.nanmedian(np.abs(np.diff(A[:,:2],axis=0)).max(1)),np.nanmedian(np.abs(np.diff(A0[:,:2],axis=0)).max(1))))
    if len(NSO)>2:
     for q in HA.MOV:
        m=ok&ok0&np.array([any(a<=i<=b for a,b,x,_ in TL[k] if x==q) for i in fr]); 
        if m.any(): d=A[m]-A0[m]; print('  %-6s n %4d  old y/p %s  new %s  new-old %s spread %s'%(q,m.sum(),np.median(A0[m][:,:2],0).round(0),np.median(A[m][:,:2],0).round(0),np.median(d[:,:2],0).round(1),d[:,:2].std(0).round(1)))
