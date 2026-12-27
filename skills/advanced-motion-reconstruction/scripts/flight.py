"""lying flight pose, seen end-on by the small camera: its place is held by a strong prior, and the poses of the OTHER rig (limbs nearly straight there) are added to the library. python flight.py a b out"""
import mv_lib,sys,os; from mv_lib import *; from mvplot import load
kind='R15'; a,b=int(sys.argv[1]),int(sys.argv[2])
def from6(q6,F):
    s=FT6.rig.idx; r=F.rig.idx; o=np.zeros(F.nr+3*(F.rig.n-1)); o[:6]=q6[:6]; g=lambda n:q6[3+3*s[n]:6+3*s[n]]
    for l in('Left','Right'): o[3+3*r[l+'UpperArm']:][:3]=g(l+' Arm'); o[3+3*r[l+'UpperLeg']:][:3]=g(l+' Leg')
    o[3+3*r['Head']:][:3]=g('Head'); return o
FT6=Solver('R6'); O=mv_lib.libD
def lib(kind_,F,cmax,ranges):
    L=O(kind_,F,cmax,ranges) if ranges!=[(0,0)] else np.zeros((0,F.nr+3*(F.rig.n-1))); D6=load('R6'); X=[from6(D6[i][1:-4],F) for i in range(a,b+1,4) if D6[i][-1]<90]; print('R6 poses',len(X)); L=[x[:X[0].shape[0]] for x in L]+X; return np.array(L)
mv_lib.libD=lib; I=Solver.__init__
def init(s,k): I(s,k); s.offp=np.array([.12,.0,-1.]); s.offw=float(os.environ.get('OFFW',6)); s.off=s.offp.copy()
Solver.__init__=init; mv_lib.Solver=Solver
run(kind,a,b,sys.argv[3],95.,[(5088,5118),(5226,5240)],True)
