"""measured closeness of the cleaned moveset motion to the original picture (big camera). Same idea as qa_kick.py: every visible part is shifted over the original until colours agree best; the shift is the remaining error.
python qa_mv.py KIND [step]"""
import sys; from solver import *; from mvclean import *; import multiprocessing as mp; Rg=14
def job(a):
    i,img,j=a; F=FT[K]; G=Z['G'][j]; x0,z0,y0=Z['ref']; q=G.copy(); q[:3]+=[x0,y0,z0]; v=CAMV; W,T=F.fk(q); P=np.array(T)@v.R.T-0; c=(np.array(T)-v.C)@v.R.T; u=v.f*c[:,0]/c[:,2]+v.cx; w_=v.f*c[:,1]/c[:,2]+v.cy; X0=int(np.clip(u.min()-90,20,900))//8*8; Y0=int(np.clip(w_.min()-90,20,400))//8*8; w=int(min(1250-X0,u.max()-u.min()+180))//8*8; h=int(min(700-Y0,w_.max()-w_.min()+190))//8*8; b=(X0,Y0,w,h)
    r=F.labels(q,v,b,1.) if 'CLS' in globals() else F.labels(q,v,b); lb,ib=np.asarray(r[0]),np.asarray(r[1]); s=lb.shape[0]/h; 
    if s!=1: lb=lb[::int(s),::int(s)]; ib=ib[::int(s),::int(s)]
    p=classify2(img[Y0-Rg:Y0+h+Rg,X0-Rg:X0+w+Rg]); hgt=v.f*5/np.linalg.norm(T[0]-v.C); o=[]
    if p.shape!=(h+2*Rg,w+2*Rg): return o
    for k in range(F.rig.n):
        m=(ib==k)&(lb!=6); y,x=np.nonzero(m)
        if len(y)<160: continue
        l=lb[y,x]; s0=(p[y+Rg,x+Rg]==l).mean(); best=(-1,0,0)
        if len(y)>1500: z=np.random.default_rng(0).choice(len(y),1500,False); y,x,l=y[z],x[z],l[z]
        for dy in range(-Rg,Rg+1):
            for dx in range(-Rg,Rg+1):
                t=(p[y+Rg+dy,x+Rg+dx]==l).mean()-.0006*np.hypot(dx,dy)
                if t>best[0]: best=(t,dx,dy)
        if best[0]<.35: o.append((i,k,np.nan,np.nan,s0,best[0])); continue
        d=np.hypot(best[1],best[2]); o.append((i,k,d,100*d/hgt,s0,best[0]))
    return o
if __name__=='__main__':
    K=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 6; Z=np.load(f'mv/full_{K}.npz'); Z={n:Z[n] for n in Z.files}; f0=int(Z['fr'][0]); cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,f0)
    def gen():
        for i in range(f0,int(Z['fr'][-1])+1):
            cap.grab()
            if (i-f0)%st==0: yield i,half(cap.retrieve()[1],K).copy(),i-f0
    with mp.get_context('fork').Pool(3) as p: r=np.array([x for y in p.imap(job,gen(),2) for x in y])
    np.save(f'mv/qa_{K}.npy',r)
    def s(m): e=r[m]; g=e[~np.isnan(e[:,2])]; return f'parts {len(e)} matched {100*len(g)/max(1,len(e)):.0f}% | px median {np.median(g[:,2]):.1f} p90 {np.percentile(g[:,2],90):.1f} | %body height median {np.median(g[:,3]):.2f} p90 {np.percentile(g[:,3],90):.2f} | colour match {100*e[:,4].mean():.0f}%'
    print(K,'all',s(r[:,0]>=0)); nm=sorted({t[2] for t in TL[K]})
    for n in nm:
        m=np.zeros(len(r),bool)
        for t in TL[K]:
            if t[2]==n: m|=(r[:,0]>=t[0])&(r[:,0]<=t[1])
        if m.any(): print(K,n,s(m))
    for n,k in FT[K].rig.idx.items():
        if (r[:,1]==k).any(): print(K,n,s(r[:,1]==k))
