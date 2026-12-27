"""two solutions of one R6 limb side by side, in the frame of the torso. python legtwo.py a.npz b.npz 'Left Leg' '[(lo,hi),...]'"""
import sys; LT=sys.argv[:]; sys.argv=['x']
from penet import *
def tip(Q,j): W,T=world('R6',Q); W=np.array(W); T=np.array(T); g=lambda v:np.einsum('fji,fj->fi',W[:,0],v); return g(T[:,j]-T[:,0]),g(W[:,j,:,1]),g(-W[:,j,:,2])
if __name__=='__main__':
    a,b=np.load(LT[1]),np.load(LT[2]); j=FT['R6'].rig.idx[LT[3]]; f0=int(a['fr'][0]); A,B=tip(a['Q'],j),tip(b['Q'],j)
    for lo,hi in eval(LT[4]):
        for i in range(lo,hi+1): n=i-f0; print(i,*[' | '+' '.join(q+str(X[t][n].round(1).tolist()) for t,q in enumerate(('c','up','fr')))+' %.2f'%z['c'][n].sum() for X,z in((A,a),(B,b))])
        print()
