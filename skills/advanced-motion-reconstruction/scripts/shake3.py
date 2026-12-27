"""camera shake, illumination independent: normalised correlation per 48 px tile of the floor, camera shift (right, down)"""
from shake import *
REFS={0:(153,5),1:(153,5)}
def tiles(j,ref):
    v=V[j]; A=hp(gray(ref,j),1.2); T=[]
    for y0 in range(12,700,24):
        for x0 in range(12,1250,24):
            y,x=np.mgrid[y0-22:y0+23:3,x0-22:x0+23:3]; y=y.ravel();x=x.ravel()
            if y.min()<4 or y.max()>715 or x.min()<4 or x.max()>1275 or abs(x0-560)<190 and y0>70: continue
            a=A[y,x]; 
            if a.std()<2.5: continue
            d=np.stack([(x-v.cx)/v.f,(y-v.cy)/v.f,np.ones(len(x))],1)@v.R; t=np.where(d[:,1]<-.012,-v.C[1]/np.minimum(d[:,1],-1e-3),400.); t=np.minimum(t,400.); T.append((v.C+d*t[:,None],(a-a.mean())/a.std()))
    return np.array([p for p,_ in T]),np.array([a for _,a in T])
def score(P,A,B,v,r_,d):
    n,m,_=P.shape; x=np.r_[0,0,0,v.R.T@np.array([r_,d,0])]; u,w=pr(v,x,P.reshape(-1,3)); b=map_coordinates(B,[w,u],order=1,mode='nearest').reshape(n,m); b=b-b.mean(1,keepdims=True); s=b.std(1)+1.; c=(b*A).mean(1)/s; c=np.sort(np.maximum(c,0)**2); return c[-int(n*.5):].mean()
def job3(a):
    i,j=a; v=V[j]; P,A=tiles(j,153 if i>30 else 5); B=hp(gray(i,j),1.2); sel=np.random.default_rng(0).permutation(len(P))[:260]; g=np.arange(-.42,.4201,.03); M=np.array([[score(P[sel],A[sel],B,v,r_,d) for d in g] for r_ in g]); k=np.unravel_index(M.argmax(),M.shape); b=(M.max(),g[k[0]],g[k[1]]); M2=M.copy(); M2[max(0,k[0]-3):k[0]+4,max(0,k[1]-3):k[1]+4]=0
    for st in(.01,.003):
        c=b
        for r_ in np.arange(-3,4)*st+c[1]:
            for d in np.arange(-3,4)*st+c[2]:
                s=score(P,A,B,v,r_,d); b=(s,r_,d) if s>b[0] or b is c else b
    return i,j,b[1],b[2],b[0],M2.max()/M.max()
if __name__=='__main__':
    fr=[37,38,39,40,41,42,43,44,45,46,47]+list(range(60,74))+list(range(105,124))+list(range(154,180))
    with mp.Pool(4) as p: o=p.map(job3,[(i,j) for i in fr for j in(0,1)],1)
    S=np.zeros((244,2,4)); D={}
    for i,j,*r in o: S[i,j]=r; D[i,j]=r
    np.save('fit/shake3.npy',S)
    for i in fr: print(i,*[f'v{j} right {D[i,j][0]:+.3f} down {D[i,j][1]:+.3f} score {D[i,j][2]:.2f} 2nd {D[i,j][3]:.2f} |' for j in(0,1)])
