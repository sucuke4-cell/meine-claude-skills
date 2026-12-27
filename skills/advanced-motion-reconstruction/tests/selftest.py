"""checks the maths of the skill without any video: python tests/selftest.py"""
import os,sys; H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scripts'); sys.path.insert(0,H)
import numpy as np; from scipy.spatial.transform import Rotation as R; import tempfile
from rig import Rig; ok=True
def t(n,c,i=''):
    global ok; ok&=bool(c); print('OK  ' if c else 'FAIL',n,i)
for k in('R6','R15'):   # joints stay together for random poses
    r=Rig(k); Rj=R.random(r.n,random_state=1).as_matrix(); W,T=r.fk((1,2,3),Rj); e=max(np.abs(T[r.par[i]]+W[r.par[i]]@r.c0[i]-T[i]-W[i]@r.c1[i]).max() for i in range(1,r.n)); t(f'{k} joints closed',e<1e-9,e)
import export_rbx as E
for k in('R6','R15'):   # export -> read back
    r=Rig(k); WT=[r.fk((.1*i,3,0),(R.from_rotvec(np.random.default_rng(i).normal(0,.5,(r.n,3)))).as_matrix()) for i in range(4)]; c=dict(kind=k,name='t',W=np.array([a for a,b in WT]),T=np.array([b for a,b in WT]),fps=60,root=(0,0,0)); e=E.check(c); t(f'{k} Roblox round trip',e<1e-9,e); x=E.rbxmx(c); import xml.dom.minidom as m; m.parseString(x); t(f'{k} rbxmx is valid XML',True)
import footlock as F   # IK holds the sole where it should be
q=np.zeros(3+45); q[1]=2.6; W,T=F.fk(q); k=F.r.idx['LeftFoot']; so=T[k]-W[k]@[0,.15,0]+np.array([.05,.35,-.4]); q2=F.solve_leg(q,'Left',so,np.eye(3)); W,T=F.fk(q2); e=np.linalg.norm(T[k]-W[k]@[0,.15,0]-so); t('two-bone IK hits the target',e<.02,e)
import types   # a leg pushed into the body is found and turned out; a sliding foot is found and held
try:
    from hidden import repair; from penet import penet; from mvclean import world; from contactfix import fix; from slidecheck import touch
    r=Rig('R6'); Q=np.zeros((40,3+3*r.n+3*(r.n-1))); Q[:,1]=3.; j=3+3*r.idx['Left Leg']; Q[15:25,j]=np.radians(170); m=lambda q:max(float(v.max()) for v in penet('R6',*world('R6',q)).values()); a=m(Q); b=m(repair('R6',Q,verbose=False)); t('hidden leg turned out of the body',a>.3 and b<=.15,(round(a,2),round(b,2)))
    Q=np.zeros((40,3+3*r.n+3*(r.n-1))); Q[:,1]=3.; Q[:,0]=np.linspace(0,.6,40); s=lambda q:max([x[3] for x in touch('R6',*map(np.array,world('R6',q)),np.zeros(2),False)] or [0]); a=s(Q); b=s(fix('R6',Q)); t('sliding foot held on the floor',a>1 and b<.05,(a,b))
except FileNotFoundError as e: print('SKIP contact tests (need a work folder with fit/ and timeline):',e)
print('ALL GOOD' if ok else 'PROBLEMS'); sys.exit(not ok)
