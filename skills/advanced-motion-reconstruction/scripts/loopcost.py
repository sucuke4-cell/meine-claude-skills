"""lays a finished loop back over the frames it comes from (both cameras) and measures the picture distance, next to the full take. python loopcost.py KIND [GAIT..]
also used by mvloop2.py to choose between loop versions: the one that looks most like the film wins, not the calmest one"""
import sys; LCA=sys.argv[:]; sys.argv=['x']; import refit; from refit import *; import refitall as RA, mvcam, fastch, pickle; from mvloops import feats,FT,TL; from mvfull import toworld; sys.argv=LCA; _C={}
def ctx(k):
    if k not in _C: fastch.install(); mvcam.worldcam(k,float(np.load(f'fit/fy0_{k}.npy'))); Z=loadz(k); z=dict(np.load(f'mv/full_{k}.npz')); G=z['G'].copy(); G[:,1]+=float(z.get('f0',0)); _C[k]=(MV(k,Z),Z,G,feats(k,G),{})
    return _C[k]
def rolled(Q,t):
    """loop pose at a fractional frame"""
    N=len(Q); a=int(np.floor(t))%N; b=(a+1)%N; u=t-np.floor(t); O=Q[a]*(1-u)+Q[b]*u; n=(Q.shape[1]//3-1) if Q.shape[1]==48 else (Q.shape[1]-3)//3
    return Q[a] if u<.5 else Q[b]
def cost(c,step=3,skip=6,detail=False):
    k=c['kind']; S,Z,G,F,IM=ctx(k); f0=int(Z['fr'][0]); a,b=c['src']; T=c['rep'].get('period',len(c['Q'])); Q=c['Q']; N=len(Q); I=np.arange(a+skip,b-1); fl=feats(k,Q); ph=lambda s:np.round(((I-a)*N/T+s))%N
    e=[np.median(np.linalg.norm(fl[ph(s).astype(int)]-F[I-f0],axis=1)) for s in range(N)]; s=int(np.argmin(e)); P=Q[ph(s).astype(int)].copy(); P[:,:3]+=np.median(G[I-f0,:3]-P[:,:3],0); R1=toworld(P,Z['psi'][I-f0],Z['pos'][I-f0]); R0=toworld(G[I-f0],Z['psi'][I-f0],Z['pos'][I-f0]); o=[]
    J=I[::step]; need=[int(i) for i in J if int(i) not in IM]
    if need: IM.update({i:im for i,im in frames(k,need)})
    for i in J: S.at(IM[int(i)],int(i),RA.u_(k,int(i))); o.append((sum(S.ch(R1[i-I[0]])),sum(S.ch(R0[i-I[0]]))))
    o=np.array(o); return (float(np.mean(o[:,0])),float(np.mean(o[:,1])),float(min(e))) if detail else float(np.mean(o[:,0]))
if __name__=='__main__':
    k=LCA[1]; t=[]
    for g in LCA[2:] or('Walk','Run','Sprint','Crouch'):
        for c in pickle.load(open(f'mv/loops_{k}_{g}.pkl','rb')): x=cost(c,2,detail=True); t.append(x); print(f"{k} {c['name']:12} src {c['src']} {c['rep'].get('method','mix')[:9]:9} loop {x[0]:.2f} take {x[1]:.2f} pose distance {x[2]:.2f}",c['rep'].get('mirror_pool',''),flush=True)
    t=np.array(t); print(k,'mean loop %.3f take %.3f'%tuple(t[:,:2].mean(0)))
