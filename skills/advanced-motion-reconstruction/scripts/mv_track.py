from solver import *
def run(kind,a,b,q0,out,step=1,srch=8,log=True,off0=None):
    cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES,a); S=Solver(kind); res=[]; q=pv=None; hist=[]; t=time.time(); lastrec=-99
    if off0 is not None: S.off=np.array(off0)
    for i in range(a,b+1):
        ok,fr=cap.read()
        if not ok: break
        if (i-a)%step: continue
        S.setframe(half(fr,kind))
        if q is None:
            if q0 is None: q,c=S.scratch()
            else: q,c=S.fit([q0]); 
        else:
            cand=[q]
            if pv is not None: cand.append(S.retract(q,.8*S.diff(q,pv)))
            cand+=[S.rescale(x) for x in cand[-1:]]
            n,c=S.fit(cand,levels=((.25,1.6,4),(.5,.9,4)))
            if len(hist)>3 and c>1.25*np.median(hist[-8:]) or len(res)%srch==0:
                o=S.off.copy(); n2,c2=S.fit([S.limbs(n,60,i)],levels=((.25,1.2,4),(.5,.9,4)))
                if c2<.93*c: n,c=n2,c2; pv=None; q=n; hist.append(c); res.append(np.r_[i,q,S.off,c]); continue
                S.off=o
            ref=np.percentile([x[-1] for x in res],30) if len(res)>5 else 95.; ref=min(ref,95.)
            if c>2.1*ref and i-lastrec>12:   # lost: earlier good poses, then a search from nothing
                lastrec=i; o=S.off.copy(); good=[x for x in res if x[-1]<1.3*ref][::-1]; pick=[good[k] for k in np.unique(np.linspace(0,len(good)-1,7).astype(int))] if good else []; best=(c,n,o)
                for x in pick:
                    S.off=x[-4:-1].copy(); n2,c2=S.fit([S.rescale(x[1:-4].copy())])
                    if c2<best[0]: best=(c2,n2,S.off.copy())
                if best[0]>1.9*ref:
                    n2,c2=S.scratch()
                    if c2<best[0]: best=(c2,n2,S.off.copy())
                print(kind,i,'recover',round(c),'->',round(best[0]),flush=True); c,n,S.off=best; q=n
            pv,q=q,n
        hist.append(c); res.append(np.r_[i,q,S.off,c])
        if log and len(res)%20==0: print(kind,i,round(c,1),round((time.time()-t)/len(res),2),flush=True); np.save(out,np.array(res))
    np.save(out,np.array(res)); return res
def show(kind,npy,frames,out,cols=2):
    D={int(r[0]):r for r in np.load(npy)}; cap=cv2.VideoCapture('ref/moveset.mp4'); S=Solver(kind); S.B=IB; S.IBx=IB; im=[]
    for i in frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES,i); _,fr=cap.read(); S.img=half(fr,kind); r=D[i]; S.off=r[-4:-1]; o=overlayI(S,r[1:-4]); cv2.putText(o,f'{kind} {i} c{r[-1]:.0f}',(5,25),0,.8,(0,0,255),2); im.append(cv2.resize(o,None,fx=.6,fy=.6))
    while len(im)%cols: im.append(im[-1]*0)
    cv2.imwrite(out,np.vstack([np.hstack(im[k:k+cols]) for k in range(0,len(im),cols)]))
if __name__=='__main__':
    k,a,b,src,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]; q0=None
    if src!='-': r=np.load(src.split('@')[0]); j=int(src.split('@')[1]); q0=r[r[:,0]==j][0][1:-4]
    run(k,a,b,q0,out)
