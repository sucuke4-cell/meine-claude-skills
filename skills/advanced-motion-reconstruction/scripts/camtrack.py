"""camera path of the kick video, every frame, both views: world offset (x,y,z) against frame 153 from the floor grid (3 stud cells -> z is searched near a hand-read travel curve)"""
import os; os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
from shake4 import *
TX=[(0,4.47),(2,4.4),(20,3.77),(28,3.46),(34,3.24),(40,3.07),(48,2.95),(55,2.85),(75,2.57),(90,2.1),(102,1.66),(106,1.46),(112,1.25),(125,.86),(140,.49),(152,.31),(153,.3),(175,.14),(200,.02),(243,0)]
def z0(i): a,b=np.array(TX).T; return .3-np.interp(i,a,b)      # camera advance (+z) relative to frame 153
def sc(P,A,B,v,o):
    n,m,_=P.shape; c=(P.reshape(-1,3)-v.C-o)@v.R.T; u=v.f*c[:,0]/c[:,2]+v.cx; w=v.f*c[:,1]/c[:,2]+v.cy
    b=cv2.remap(B,u.reshape(n,m).astype(np.float32),w.reshape(n,m).astype(np.float32),1,borderMode=cv2.BORDER_CONSTANT); b=b-b.mean(1,keepdims=True); s=b.std(1)+1.; c=(b*A).mean(1)/s; c=np.sort(np.maximum(c,0)**2); return c[-int(n*.45):].mean()
_T={}
def go(a):
    i,j,z=a; v=V[j]
    if j not in _T:
        P,A=tiles(j,153); k=P[:,:,1].max(1)<.01; k&=np.linalg.norm(P.mean(1)-v.C,axis=1)<60; _T[j]=(P[k],A[k])
    P,A=_T[j]; B=hp(gray(i,j),1.2); w=3*np.round(z/3); x=np.array([0,0,z-w]); rng=np.random.default_rng(i*2+j); sel=rng.permutation(len(P))[:220]; Ps,As=P[sel],A[sel]
    best=[(sc(Ps,As,B,v,x),x)]
    for k in range(700): y=x+v.R.T@(rng.uniform(-1,1,3)*[.42,.42,.3 if j==0 else .42]); best.append((sc(Ps,As,B,v,y),y))
    best.sort(key=lambda t:-t[0]); out=(-1,None)
    for s0,y0 in best[:5]:
        y,b=y0,sc(Ps,As,B,v,y0)
        for k in range(160):
            q=y+rng.normal(0,1,3)*(.05 if k<80 else .015); c=sc(Ps,As,B,v,q)
            if c>b: y,b=q,c
        b=sc(P,A,B,v,y)
        if b>out[0]: out=(b,y)
    b,y=out
    for k in range(160):
        q=y+rng.normal(0,1,3)*(.01 if k<80 else .003); c=sc(P,A,B,v,q)
        if c>b: y,b=q,c
    return i,j,np.r_[y+[0,0,w],b]
if __name__=='__main__':
    fr=eval(sys.argv[1]) if len(sys.argv)>1 else range(244); f='fit/camtrack.npy'; S=np.load(f) if os.path.exists(f) else np.zeros((244,2,4))
    with mp.Pool(4) as p:
        for k,(i,j,x) in enumerate(p.imap_unordered(go,[(i,j,z0(i)) for i in fr for j in(0,1)],1)): S[i,j]=x; (k%20==0 or len(fr)<20) and (np.save(f,S),print(i,j,x.round(3).tolist(),'start z',round(z0(i),2),flush=True))
    np.save(f,S)
