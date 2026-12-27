"""single-frame joint snaps: spread the turn over neighbouring frames if both films agree. python kneesoft.py in.npy out.npy"""
import sys; KS=sys.argv[:]; sys.argv=['x']; import jointtime3 as jt; from jointtime3 import *
X=np.load(KS[1]); S=np.load(KS[1].replace('.npy','_time.npy')); 
def cost(Q,fr): return np.array([[F.cost(at(Q,i+S[i,j])[0],[(VW(i,j),obs(i,j,at(X,i+S[i,j])[0],.5,.8)[0])],[obs(i,j,at(X,i+S[i,j])[0],.5,.8)[1]],.5,.8,(),CH) for j in(0,1)] for i in fr])
def soft(X,js,a,b,w):
    Y=X.copy()
    for k in js:
        s=slice(3+3*k,6+3*k); G=R.from_rotvec(X[a:b+1,s]); st=[(G[m].inv()*G[m+1]).as_rotvec() for m in range(b-a)]; sp=np.array([np.linalg.norm(x) for x in st]); cum=np.r_[0,np.cumsum(sp)]; n=len(cum)
        # same path, new timing: speed smoothed
        q=np.convolve(np.pad(sp,8,mode='edge'),w,'same')[8:-8]; q*=sp.sum()/q.sum(); c2=np.r_[0,np.cumsum(q)]; c2=c2*cum[-1]/c2[-1]
        for m in range(1,n-1):
            u=np.searchsorted(cum,c2[m],'right')-1; u=min(max(u,0),n-2); f=(c2[m]-cum[u])/max(sp[u],1e-9); Y[a+m,s]=(G[u]*R.from_rotvec(st[u]*np.clip(f,0,1))).as_rotvec()
    return Y
if __name__=='__main__':
    Z=X.copy()
    for js,a,b in(((13,),40,49),((7,),62,73),((12,13),177,188)):
        fr=range(a,b+1); c0=cost(X,fr)
        for nm,w in(('0',[1]),('.25',[.25,.5,.25]),('1/3',[1/3]*3),('wide',[.12,.24,.28,.24,.12])):
            Y=soft(X,js,a,b,np.array(w,float)); c=cost(Y,fr); sp=[np.degrees(np.linalg.norm((R.from_rotvec(Y[m,3+3*js[-1]:6+3*js[-1]]).inv()*R.from_rotvec(Y[m+1,3+3*js[-1]:6+3*js[-1]])).as_rotvec())) for m in range(a,b)]
            print(js,a,nm,'cost',c.sum(0).round(0),'(old',c0.sum(0).round(0),') worst rise',(c-c0).max(0).round(0),'speeds',np.round(sp).astype(int))
    Z=soft(Z,(13,),40,49,np.array([.17,.66,.17])); Z=soft(Z,(7,),62,73,np.array([.3,.4,.3])); Z=soft(Z,(12,13),177,188,np.array([.25,.5,.25])); np.save(KS[2],Z)
    s=np.degrees(np.array([[np.linalg.norm((R.from_rotvec(Z[i,3+3*k:6+3*k]).inv()*R.from_rotvec(Z[i+1,3+3*k:6+3*k])).as_rotvec()) for k in range(15)] for i in range(243)])); print('max',s.max().round(1),[(tuple(int(v) for v in f),s[tuple(f)].round(0)) for f in np.argwhere(s>48)])
    TR_=np.load('fit/Ktravel.npy'); CR=np.unique(rd.C.reshape(-1,3).round(4),axis=0); r=F.rig; low=np.array([min(((CR*r.size[k])@W[k].T+T[k])[:,1].min() for k in(r.idx['LeftFoot'],r.idx['RightFoot'],r.idx['LeftLowerLeg'],r.idx['RightLowerLeg'])) for W,T in(F.fk(q) for q in Z)]); print('lowest',low.min(),low.argmin(),'frames below -.03',np.nonzero(low<-.03)[0])
