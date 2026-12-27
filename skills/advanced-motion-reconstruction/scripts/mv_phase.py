"""repair pass for repeating movements: a badly fitting or jumping frame is tried again with good poses of the same movement (other cycles, other directions, mirror images) and its neighbours.
python mv_phase.py KIND GAIT[,GAIT] -> mv/KIND_p_GAIT.npy"""
import json; from solver import *; from mvplot import load; from mv_lib import mirror; from mvclean import feats
def run(kind,gs):
    TL=json.load(open('timeline_moveset.json'))[kind]; D=load(kind); S=Solver(kind); cap=cv2.VideoCapture('ref/moveset.mp4'); seg=[t for t in TL if t[2] in gs and t[0] in D and t[1] in D]; fr=[i for t in seg for i in range(t[0],t[1]+1) if i in D]; X={i:D[i].copy() for i in fr}; co=np.array([X[i][-1] for i in fr]); ref=np.percentile(co,30)
    f=dict(zip(fr,feats(kind,np.array([X[i][1:-4] for i in fr])))); st={i:max([np.linalg.norm(f[i]-f[j]) for j in(i-1,i+1) if j in f] or [0]) for i in fr}; ms=np.median(list(st.values())); bad=[i for i in fr if X[i][-1]>1.22*ref or st[i]>2.2*ms]; good=[i for i in fr if X[i][-1]<1.15*ref and st[i]<1.9*ms]
    L=np.array([p for i in good[::2] for p in(X[i][1:-4],mirror(kind,X[i][1:-4],S))]); print(kind,gs,'frames',len(fr),'bad',len(bad),'library',len(L),'ref cost',round(ref),flush=True); t=time.time(); last=None; ch=0; b0=[X[i][-1] for i in bad]
    for n_,i in enumerate(bad):
        if last is None or i!=last+1: cap.set(1,i)
        img=cap.read()[1]; last=i; S.setframe(half(img,kind)); r=X[i]; q=r[1:-4]; S.off=r[-4:-1].copy(); best=(r[-1] if st[i]<2.2*ms else r[-1]*1.12,q,S.off.copy()); Q=L.copy(); Q[:,:3]=S.rescale(q)[:3]; vs=S.views(q); O=S.data(vs,.25,2.); pk=[X[j][1:-4] for j in(i-1,i+1) if j in X and X[j][-1]<1.3*ref]; m=len(pk)+4
        for j in np.argsort(S.bcost(Q,vs,O,.25,2.)):
            if all(np.linalg.norm(S.diff(Q[j],x)[3:S.nr])>.45 for x in pk): pk.append(Q[j])
            if len(pk)>=m: break
        o=S.off.copy()
        for x in pk:
            S.off=o.copy(); n,c=S.fit([S.rescale(x)],levels=((.25,1.6,4),(.5,.9,4)))
            if c<best[0]: best=(c,n,S.off.copy())
        if best[0]<X[i][-1]: ch+=1; X[i]=np.r_[i,best[1],best[2],best[0]]
        if n_%40==39: print(kind,i,n_+1,'changed',ch,round((time.time()-t)/(n_+1),2),'median',round(np.median(b0[:n_+1])),'->',round(np.median([X[k][-1] for k in bad[:n_+1]])),flush=True); np.save(f'mv/{kind}_p_{"_".join(gs)}.npy',np.array([X[k] for k in fr]))
    np.save(f'mv/{kind}_p_{"_".join(gs)}.npy',np.array([X[k] for k in fr])); print('done',kind,gs,'median bad',round(np.median(b0)),'->',round(np.median([X[k][-1] for k in bad])),flush=True)
if __name__=='__main__': run(sys.argv[1],sys.argv[2].split(','))
