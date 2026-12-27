"""Kick Kick Slam: one leg measured again, film frame by film frame, with the finished body around it (7 values: thigh 3, knee 1, foot 3). python kleg.py Right 27 46"""
import sys; KL=sys.argv[:]; sys.argv=['x']
from jointtime4 import *
KT=np.load('fit/Ktime.npy'); QQ=np.load('fit/Klock.npy')
import jointtime4 as JTm; JTm.QQ=QQ
def ids(s): o=[3+3*F.rig.idx[s+x] for x in('UpperLeg','LowerLeg','Foot')]; return np.r_[o[0]:o[0]+3,o[1],o[2]:o[2]+3]
def leg(a):
    s,i,j=a; t=i+KT[i,j]; q,_,_=at(QQ,t); ix=ids(s); im=cv2.imread(f'frames/k/{i+244*j:04d}.png'); v=VW(i,j); b=ubox(q,v,im,45); ig=ignore(q,v,b,im); O={g:F.obs(im,v,b,.5,g,ig) for g in(1.2,.6)}
    def f(x,g): z=q.copy(); z[ix]=x; return F.cost(z,[(v,b)],[O[g]],.5,g,(),CH)
    x0=q[ix].copy(); rng=np.random.default_rng(i*2+j); res=[]; c0=f(x0,.6)
    for tr in range(5):
        mu=x0+(rng.normal(size=7)*[.35,.5,.35,.3,.3,.4,.3] if tr else 0); s_=np.array([.25,.3,.25,.25,.2,.3,.2]); C_=np.eye(7); st=1.; best=(9e9,mu)
        for it in range(26):
            g=1.2 if it<8 else .6
            if it==8: best=(f(best[1],.6),best[1])
            L=np.linalg.cholesky(C_+1e-5*np.eye(7)); X=mu+(rng.normal(size=(14,7))@L.T)*s_*st; X[:,3]=np.clip(X[:,3],-2.6,.05); e=np.array([f(x,g) for x in X]); o=np.argsort(e)[:5]
            if e[o[0]]<best[0]: best=(e[o[0]],X[o[0]]); st*=1.05
            else: st*=.8
            w=np.array([.4,.25,.17,.11,.07]); Y=(X[o]-mu)/(s_*st); mu=.6*(w@X[o])+.4*best[1]; C_=.75*C_+.25*(Y.T*w)@Y; C_*=7/np.trace(C_)
        res.append(best)
    res.sort(key=lambda r:r[0]); return i,j,t,c0,x0,res[0][0],res[0][1],res[1][0],res[1][1]
def show(s,q):
    W,T=F.fk(q); k=F.rig.idx[s+'Foot']; y=lambda M:float(np.degrees(np.arctan2(-M[0,2],-M[2,2]))); c=(rd.C.reshape(-1,3)*F.rig.size[k])@W[k].T+T[k]; return [round(y(W[F.rig.idx[s+x]])) for x in('UpperLeg','LowerLeg','Foot')],np.round(T[k],2),round(float(c[:,1].min()),2)
if __name__=='__main__':
    s,a,b=KL[1],int(KL[2]),int(KL[3]); ix=ids(s)
    with mp.get_context('fork').Pool(3) as p: Rr=p.map(leg,[(s,i,j) for i in range(a,b+1) for j in(0,1)],chunksize=1)
    np.save(f'fit/kleg_{s}_{a}.npy',np.array([np.r_[r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]] for r in Rr]))
    for i,j,t,c0,x0,c1,x1,c2,x2 in Rr:
        q=at(QQ,t)[0]; z=q.copy(); z[ix]=x1; z2=q.copy(); z2[ix]=x2; print(i,'side ' if j==0 else 'front',round(t,2),f'cost {c0:.1f} -> {c1:.1f} ({c2:.1f})','ours',*show(s,q),'| film',*show(s,z),'|2nd',show(s,z2)[0])
