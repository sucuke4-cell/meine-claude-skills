"""R15 pose -> R6 pose (own adaptation, not a copy): torso from hips+chest, each limb block follows the END of the limb (hand / sole)
so contacts stay where they are; the bend that R6 cannot show becomes a small slide of the block (max `slip`)."""
import numpy as np; from scipy.spatial.transform import Rotation as R, Slerp
from rig import Rig
A=Rig('R15'); B=Rig('R6')
def basis(down,front):
    y=-down/np.linalg.norm(down); z=-front; z=z-y*(z@y); z/=np.linalg.norm(z); return np.stack([np.cross(y,z),y,z],1)
def convert(W,T,slip=.55,mix=(.45,.35),pin=None):
    pin=pin or {}
    """W,T of R15 parts -> W,T of R6 parts"""
    i=A.idx; w=np.empty((B.n,3,3)); t=np.empty((B.n,3)); U,L=i['UpperTorso'],i['LowerTorso']
    r=Slerp([0,1],R.from_matrix([W[L],W[U]]))(.7).as_matrix(); 
    sh=T[U]+W[U]@[0,.563,0]; hp=T[L]+W[L]@[0,-.2,0]; mid=.5*((sh+r@[0,-.5,0])+(hp+r@[0,1.,0])); w[0]=r; t[0]=mid
    k=B.idx['Head']; w[k]=W[i['Head']]; t[k]=t[0]+r@[0,1,0]+w[k]@[0,.6,0]
    for sd,s in(('Right',1),('Left',-1)):
        for limb,(u,l,e) in(('Arm',('UpperArm','LowerArm','Hand')),('Leg',('UpperLeg','LowerLeg','Foot'))):
            u,l,e=[i[sd+x] for x in(u,l,e)]; end=T[e]+W[e]@[0,-.15,0]; m=mix[limb=='Leg']
            root=t[0]+r@([s*1.5,.5,0] if limb=='Arm' else [s*.5,-1,0]); elb=T[l]+W[l]@[0,.26 if limb=='Arm' else .38,0]
            piv=root if limb=='Leg' else root; d=end-((1-m)*piv+m*elb); L=np.linalg.norm(end-root)
            fr=-(W[l][:,2]*.6+W[u][:,2]*.4); k=B.idx[f'{sd} {limb}']; w[k]=basis(d,fr); full=1.5 if limb=='Arm' else 2.
            ctr=end+w[k][:,1]*1.; top=ctr+w[k]@([0,.5,0] if limb=='Arm' else [0,1,0]); off=top-root; n=np.linalg.norm(off)
            if n>slip: ctr-=off*(1-(slip+(n-slip)*.35)/n)*(1-pin.get(f'{sd} {limb}',0))
            t[k]=ctr
    return w,t
def joints(w,t):
    """Motor6D.Transform (rotation, position) per R6 joint relative to the default joint frame"""
    out={}
    for n in B.names[1:]:
        k=B.idx[n]; Rj=w[0].T@w[k]; p=w[0].T@(t[k]-t[0])-B.c0[k]+Rj@B.c1[k]; out[n]=(Rj,p)
    return out
