"""climb tracking with a pose library: whenever the picture stops fitting, all good poses of the other climbing frames (and their mirror images) are tried.
python mv_lib.py KIND a b out   (small camera yaw 76 deg fixed)"""
import glob; from solver import *
def mirror(kind,q,F):
    r=F.rig; o=q.copy(); m=np.array([1,-1,-1.]); sw=lambda n:n.replace('Left','#').replace('Right','Left').replace('#','Right')
    for k,n in enumerate(r.names):
        j=r.idx[sw(n)]; o[3+3*j:6+3*j]=q[3+3*k:6+3*k]*m
        if k: o[F.nr+3*(j-1):F.nr+3*j]=q[F.nr+3*(k-1):F.nr+3*k]*[-1,1,1]
    return o
def library(kind,F,cmax):
    L=[]
    for f in glob.glob(f'mv/cl_{kind}_*.npy')+glob.glob(f'mv/lib_{kind}_*.npy')+glob.glob(f'mv/seed_{kind}_*.npy'):
        X=np.load(f); X=X[None] if X.ndim==1 else X
        for r in X[::3] if len(X)>1 else X:
            if r[-2]<cmax*(1.6 if len(X)==1 else 1): L.append(r[1:-5]); L.append(mirror(kind,r[1:-5],F))
    return np.array(L)
def run(kind,a,b,out,cmax=115,ranges=None,ins=True):
    S=Solver(kind)
    if ranges is None: CLIMB[0]=True; IYAW[0]=np.radians(76); S.offp=np.array([.7,.45,.1]) if kind=='R6' else np.array([.9,.95,.05]); S.offw=8.; S.off=S.offp.copy()
    if os.environ.get('OFFP'): S.offp=np.array(eval(os.environ['OFFP'])); S.offw=8.; S.off=S.offp.copy()
    cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a); res=[]; q=pv=None; hist=[]; t=time.time(); LB=library(kind,S,cmax) if ranges is None else libD(kind,S,cmax,ranges); print('library',len(LB),flush=True)
    for i in range(a,b+1):
        S.setframe(half(cap.read()[1],kind)); c=1e9; n=None
        if q is not None:
            cand=[q]+([S.retract(q,.8*S.diff(q,pv))] if pv is not None else []); cand.append(S.rescale(cand[-1])); n,c=S.fit(cand,insetOn=ins,levels=((.25,1.6,4),(.5,.9,4)))
        m=np.median(hist[-12:]) if len(hist)>3 else 90.; m=min(m,110.)
        if c>1.2*m or (i-a)%6==0:
            o=S.off.copy(); S.off=S.offp.copy(); Q=LB.copy(); ref=n if n is not None else S.rescale(LB[0]); Q[:,:3]=S.rescale(ref)[:3] if n is None else n[:3]; vs=S.views(ref,ins); O=S.data(vs,.25,2.); k=np.argsort(S.bcost(Q,vs,O,.25,2.)); pk=[]
            for j in k:
                if all(np.linalg.norm(S.diff(Q[j],x)[3:S.nr])>.5 for x in pk): pk.append(Q[j])
                if len(pk)>=5: break
            best=(c,n,o)
            for x in pk[:5 if c>1.5*m else 2]:
                S.off=S.offp.copy(); z=S.rescale(x); n2,c2=S.fit([z],insetOn=ins,levels=((.25,2.,5),(.5,.9,3)))
                if c2<1.6*m and c2>.8*m: o1=S.off.copy(); n3,c3=S.fit([S.limbs(n2,50,i,ins)],insetOn=ins,levels=((.25,1.2,4),(.5,.9,4))); n2,c2=(n3,c3) if c3<c2 else (n2,c2)
                if c2<best[0]*.96: best=(c2,n2,S.off.copy())
            if best[1] is not n: pv=None; q=None
            c,n,S.off=best
        pv,q=q,n; hist.append(c); res.append(np.r_[i,q,S.off,c,IYAW[0]] if ranges is None else np.r_[i,q,S.off,c])
        if len(res)%10==0: print(kind,i,round(c),S.off.round(2),round((time.time()-t)/len(res),2),flush=True); np.save(out,np.array(res))
    np.save(out,np.array(res))
def libD(kind,F,cmax,ranges):
    from mvplot import load; D=load(kind); return np.array([p for a,b in ranges for i in range(a,b+1,2) if i in D and D[i][-1]<cmax for p in(D[i][1:-4],mirror(kind,D[i][1:-4],F))])
if __name__=='__main__':
    if len(sys.argv)>6: run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],float(sys.argv[5]),[tuple(map(int,x.split('-'))) for x in sys.argv[6].split(',')],len(sys.argv)<8)
    else: run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],*(float(x) for x in sys.argv[5:]))
