"""which build step turns a leg? python stagediff.py '[(3040,3052,"Left"),..]'"""
import sys,os; SD=sys.argv[:]; sys.argv=['x']; os.environ['MVSRC']='fit/snG_%s.npz'; os.environ['OUTF']='out/stage_%s.npz'; import mvbuild2 as B, numpy as np, contactfix
from penet import world; from mvclean import FT; ix=FT['R15'].rig.idx; L=[]
def tap(nm,f):
    def g(*a,**k): o=f(*a,**k); L.append((nm,np.array(a[1]).copy(),np.array(o).copy())); return o
    return g
B.repair=tap('repair',B.repair); B.kneeup=tap('kneeup',B.kneeup); contactfix.fix=tap('contactfix',contactfix.fix); B.go('R15'); F=np.load('fit/snG_R15.npz')['fr'].astype(int)
for nm,a,b in L:
    A,At=[np.array(x) for x in world('R15',a)]; O,Ot=[np.array(x) for x in world('R15',b)]; d=np.degrees(np.arccos(np.clip((np.einsum('fnij,fnij->fn',A,O)-1)/2,-1,1)))
    for lo,hi,s in eval(SD[1]):
        x=slice(lo-F[0],hi-F[0]+1); j=[ix[s+p] for p in('UpperLeg','LowerLeg','Foot')]; print(f'{nm:11} {s:5} {lo}-{hi} thigh {d[x,j[0]].max():.0f} shin {d[x,j[1]].max():.0f} foot {d[x,j[2]].max():.0f}  foot place',(Ot-At)[x,j[2]][np.abs((Ot-At)[x,j[2]]).sum(1).argmax()].round(3))
