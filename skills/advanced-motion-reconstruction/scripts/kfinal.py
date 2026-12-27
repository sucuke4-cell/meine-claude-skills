"""planted feet of the new sharp track: exact on one spot of the world, soles on the floor. python kfinal.py in.npy out.npy"""
import sys; KA=sys.argv[:]; sys.argv=['x']
from final1 import *; from final1 import exact
import final1
TRV=np.load('fit/Ktravel.npy'); X=np.load(KA[1]); O=np.load('fit/Klock.npy')
def cen_of(X):
    c={}
    for n,(s,a,b,pv) in enumerate(final1.CT):
        k=r.idx[s+'Foot']; P=np.array([point(X[i],k,pivot(k,pv))[0]+[0,0,TRV[i]] for i in range(a,b+1)]); m=np.median(P,0); m[1]=0; c[n]=m
    return c
if __name__=='__main__':
    print('CT',final1.CT); c=cen_of(X); final1.dist(final1.CT,c,X,TRV); Y=exact(X,TRV,c); print('--- after'); final1.dist(final1.CT,c,Y,TRV)
    low=np.array([min(((CR*r.size[k])@W[k].T+T[k])[:,1].min() for k in(r.idx['LeftFoot'],r.idx['RightFoot'])) for W,T in(F.fk(q) for q in Y)]); print('lowest sole',low.min().round(4),low.argmin())
    def stp(Q): return np.degrees(np.array([[np.linalg.norm((R.from_rotvec(Q[i,3+3*k:6+3*k]).inv()*R.from_rotvec(Q[i+1,3+3*k:6+3*k])).as_rotvec()) for k in range(15)] for i in range(len(Q)-1)]))
    for nm,Q in(('old',O),('in',X),('out',Y)): s=stp(Q); print(nm,'max turn/frame',s.max().round(1),'at',np.unravel_index(s.argmax(),s.shape),'median',np.median(s.max(1)).round(1)); 
    d=stp(Y)-stp(X); print('largest extra turn by the lock',np.sort(d.ravel())[-6:].round(1)); np.save(KA[2],Y)
