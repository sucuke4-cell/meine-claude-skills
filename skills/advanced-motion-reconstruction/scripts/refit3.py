"""third solve: starts from the second one (refit2) and adds the shadow on the floor as a third view. python refit3.py KIND r2.npz out.npz [a b] ; continues when out exists
a frame only takes the new pose where pictures + shadow together get better (cost = behind + small view + 3 x shadow error)"""
import sys; AA=sys.argv; import shfit as SF; from shfit import *; sys.argv=AA; import time
LAM=3.
def mix(S,a,b,u): return S.retract(a,u*S.diff(b,a))
def job(a):
    k,i,im,q0,use=a; global SS
    if 'SS' not in globals(): SS=MS(k,Z)
    S=SS; S.at(im,i,RA.u_(k,i),True,0.); c0=S.ch(q0); u=use and S.useS; s0=S.sh(q0) if u else (0.,[0,0]); f=lambda c,s:c[0]+c[1]+LAM*s[0]+3*max(0.,-min(s[1])-.03)
    if not u: return i,q0,c0,np.nan,np.nan
    best=(f(c0,s0),q0,c0,s0); q,_=S.fit([q0],levels=LV); C=[(q,1.)]+[(mix(S,q0,q,x),x) for x in(.35,.7)]
    for x,_u in C:
        c=S.ch(x); s=S.sh(x); e=f(c,s)
        if e<best[0]: best=(e,x,c,s)
    return i,best[1],best[2],s0[0],best[3][0]
if __name__=='__main__':
    K,src,out=AA[1:4]; Z=loadz(K); H.ZZ={K:Z}; r=np.load(src); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); a,b=(int(AA[4]),int(AA[5])) if len(AA)>5 else (min(D),max(D)); f0=int(Z['fr'][0]); O={}; t=time.time()
    if os.path.exists(f'fit/fy0_{K}.npy'): SF.FY0=float(np.load(f'fit/fy0_{K}.npy'))
    if os.path.exists(f'fit/smallw_{K}.npy'): import mvcam; mvcam.worldcam(K,SF.FY0); print('world camera',mvcam.SWC)
    if os.path.exists(out): z=np.load(out); O={int(i):(q,c,s) for i,q,c,s in zip(z['fr'],z['Q'],z['c'],z['s'])}; print('continue with',len(O))
    air,cl=Z['air'],Z['climb']; ok=lambda i:not air[i-f0] and not cl[i-f0]; FR=[i for i in range(a,b+1) if i in D and i not in O]
    def save(): f=sorted(O); np.savez(out,fr=np.array(f),Q=np.array([O[i][0] for i in f]),c=np.array([O[i][1] for i in f]),s=np.array([O[i][2] for i in f]))
    n=0
    if FR:
        with mp.get_context('fork').Pool(4) as p:
            for i,q,c,s0,s1 in p.imap(job,((K,i,im,D[i],ok(i)) for i,im in frames(K,FR)),4):
                O[i]=(q,c,(s0,s1)); n+=1
                if n%200==0: save(); x=np.array([O[j][2] for j in sorted(O)[-200:]]); y=np.array([O[j][1] for j in sorted(O)[-200:]]); print(K,i,'pictures %.2f+%.2f'%tuple(y.mean(0)),'shadow %.3f -> %.3f'%tuple(np.nanmean(x,0)) if np.isfinite(x).any() else '',round((time.time()-t)/60,1),'min',flush=True)
    save(); print('done')
