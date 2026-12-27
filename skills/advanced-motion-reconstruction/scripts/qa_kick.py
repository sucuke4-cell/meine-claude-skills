"""Measured closeness to the original (no ground truth exists, so the image itself is the reference).
for every body part and frame/view: render the labels of our pose, take the part's visible pixels, search the 2D shift (+-R px) with the best colour agreement with the original.
shift = remaining projected position error of that part. Parts under effects / with too few visible pixels are not counted (coverage is reported)."""
from track import *; import multiprocessing as mp, json
import render as rd
Rg=16; SRC=sys.argv[1] if len(sys.argv)>1 else ''
def job(a):
    i,j=a; global Q
    if 'Q' not in globals(): Q=np.load(SRC)
    img=load(i)[j]; q=Q[i]; v=V[j]; b=bbox(q,v,40); x0,y0,w,h=b; W,T=F.fk(q)
    r=F.labels(q,v,b); lb,ib=r[0],r[1]; c=rd.classify(img); ig=ignore(q,v,b,img)[y0:y0+h,x0:x0+w]
    P=np.full((h+2*Rg,w+2*Rg),0,np.uint8); I=np.ones((h+2*Rg,w+2*Rg),np.float32)
    X0,Y0=x0-Rg,y0-Rg; xa,ya=max(X0,0),max(Y0,0); xb,yb=min(x0+w+Rg,1280),min(y0+h+Rg,720); P[ya-Y0:yb-Y0,xa-X0:xb-X0]=c[ya:yb,xa:xb]
    I[Rg:Rg+h,Rg:Rg+w]=ig; hgt=v.f*5/np.linalg.norm(T[0]-v.C); o=[]
    for k in range(F.rig.n):
        m=ib==k; m&=lb!=6 if False else True; n=int(m.sum())
        if n<250: continue
        y,x=np.nonzero(m); vis=1-I[y+Rg,x+Rg].clip(0,1); vis=vis>.5
        if vis.mean()<.5 or vis.sum()<200: continue
        y,x=y[vis],x[vis]; l=lb[y,x]; best=(-1,0,0); s0=0
        s0=(P[y+Rg,x+Rg]==l).mean()
        for dy in range(-Rg,Rg+1,1):
            for dx in range(-Rg,Rg+1,1):
                s=(P[y+Rg+dy,x+Rg+dx]==l).mean()-.0006*np.hypot(dx,dy)
                if s>best[0]: best=(s,dx,dy)
        o.append((i,j,k,np.hypot(best[1],best[2]),100*np.hypot(best[1],best[2])/hgt,s0,best[0]))
    return o
if __name__=='__main__':
    SRC=sys.argv[1]
    with mp.Pool(4) as p: r=[x for y in p.imap_unordered(job,[(i,j) for i in range(0,244 if len(sys.argv)<4 else 200,int(sys.argv[3]) if len(sys.argv)>3 else 1) for j in(0,1)],2) for x in y]
    r=np.array(r); np.save(sys.argv[2],r); fr=len(set(map(tuple,r[:,:2].astype(int))))
    def st(m): e=r[m]; return f'n={len(e)} px median {np.median(e[:,3]):.1f} p90 {np.percentile(e[:,3],90):.1f} | %bodyheight median {np.median(e[:,4]):.2f} p90 {np.percentile(e[:,4],90):.2f} | colour match {100*e[:,5].mean():.0f}%'
    print('all',st(r[:,3]>=0),'coverage',round(len(r)/(fr*F.rig.n),2)); 
    for n,k in F.rig.idx.items(): print(n,st(r[:,2]==k)) if (r[:,2]==k).any() else None
    for a,b in((0,10),(11,25),(26,49),(50,76),(77,98),(99,119),(120,144),(145,160),(161,191),(192,243)): m=(r[:,0]>=a)&(r[:,0]<=b); print(a,b,st(m)) if m.any() else None
