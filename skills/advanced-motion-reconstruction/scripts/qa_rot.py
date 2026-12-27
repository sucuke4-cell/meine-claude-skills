"""is a body part TURNED in the picture? qa_mv.py only measures the shift, so a torso that leans 15 degrees too far keeps a small error. Here every visible part of our figure is turned (and shifted) in the picture until its colours agree best with the film.
python qa_rot.py KIND [step] [full.npz] [out.npy] -> rows frame, part, best turn (deg), agreement now, agreement best"""
import sys; QA=sys.argv[:]; sys.argv=['x']; from solver import *; from mvclean import *; import multiprocessing as mp, numba as nb; Rg=26
TH=np.radians(np.arange(-32,33,4.))
@nb.njit(cache=True,fastmath=True)
def best(p,y,x,l,cy,cx,TH):
    H,W=p.shape; n=len(y); B=np.zeros((len(TH),))
    for a in range(len(TH)):
        c,s=np.cos(TH[a]),np.sin(TH[a]); m=0.
        yy=np.empty(n,np.int64); xx=np.empty(n,np.int64)
        for i in range(n): yy[i]=int(round(cy+s*(x[i]-cx)+c*(y[i]-cy))); xx[i]=int(round(cx+c*(x[i]-cx)-s*(y[i]-cy)))
        for dy in range(-10,11,2):
            for dx in range(-10,11,2):
                t=0
                for i in range(n):
                    u=yy[i]+dy; v=xx[i]+dx
                    if 0<=u<H and 0<=v<W and p[u,v]==l[i]: t+=1
                g=t/n-.0008*np.sqrt(dx*dx+dy*dy)
                if g>m: m=g
        B[a]=m
    return B
def job(a):
    i,img,j=a; F=FT[K]; q=Z['G'][j].copy(); x0,z0,y0=Z['ref']; q[:3]+=[x0,y0,z0]; v=CAMV; W,T=F.fk(q); c=(np.array(T)-v.C)@v.R.T; u=v.f*c[:,0]/c[:,2]+v.cx; w_=v.f*c[:,1]/c[:,2]+v.cy
    X0=int(np.clip(u.min()-90,30,900))//8*8; Y0=int(np.clip(w_.min()-90,30,400))//8*8; w=int(min(1250-X0,u.max()-u.min()+180))//8*8; h=int(min(690-Y0,w_.max()-w_.min()+190))//8*8
    r=F.labels(q,v,(X0,Y0,w,h)); lb,ib=np.asarray(r[0]),np.asarray(r[1]); s=lb.shape[0]/h
    if s!=1: lb=lb[::int(s),::int(s)]; ib=ib[::int(s),::int(s)]
    p=np.asarray(classify2(img[Y0-Rg:Y0+h+Rg,X0-Rg:X0+w+Rg])).astype(np.int64); o=[]
    if p.shape!=(h+2*Rg,w+2*Rg): return o
    rn=np.random.default_rng(0)
    for k in range(F.rig.n):
        y,x=np.nonzero((ib==k)&(lb!=6))
        if len(y)<700: continue
        l=lb[y,x].astype(np.int64); cy,cx=y.mean()+Rg,x.mean()+Rg
        if len(y)>900: z=rn.choice(len(y),900,False); y,x,l=y[z],x[z],l[z]
        B=best(p,y+Rg,x+Rg,l,cy,cx,TH); b=int(B.argmax()); z0_=len(TH)//2; o.append((i,k,np.degrees(TH[b]),B[z0_],B[b]))
    return o
if __name__=='__main__':
    K=QA[1]; st=int(QA[2]) if len(QA)>2 else 2; Z=np.load(QA[3] if len(QA)>3 else f'mv/full_{K}.npz'); Z={n:Z[n] for n in Z.files}; f0=int(Z['fr'][0]); cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,f0)
    def gen():
        for i in range(f0,int(Z['fr'][-1])+1):
            cap.grab()
            if (i-f0)%st==0: yield i,half(cap.retrieve()[1],K).copy(),i-f0
    with mp.get_context('fork').Pool(4) as p: r=np.array([x for y in p.imap(job,gen(),4) for x in y])
    np.save(QA[4] if len(QA)>4 else f'mv/qarot_{K}.npy',r); N=FT[K].rig.names
    for k in range(FT[K].rig.n):
        e=r[r[:,1]==k]
        if len(e)<20: continue
        bad=(abs(e[:,2])>=8)&(e[:,4]-e[:,3]>.04); print(K,f'{N[k]:14s}',len(e),f'turned >=8 deg with clear gain: {bad.sum()} ({100*bad.mean():.1f}%)')
        # runs
        F=e[bad,0]; 
        if len(F):
            R_=[[F[0],F[0]]]
            for f in F[1:]:
                if f-R_[-1][1]<=3*st: R_[-1][1]=f
                else: R_.append([f,f])
            for a,b in R_:
                m=bad&(e[:,0]>=a)&(e[:,0]<=b)
                if m.sum()>=3: nm=[t[2] for t in TL[K] if t[0]<=a<=t[1]]; print('     ',int(a),int(b),(nm or ['?'])[0],f'n {m.sum()} turn {np.median(e[m,2]):.0f} gain {(e[m,4]-e[m,3]).mean():.2f}')
