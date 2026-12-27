"""a knee, shin or foot that dips into the floor (deep crouch) is lifted by the LEG only, the body stays where the film has it.
Per frame a small damped least squares step on hip, knee and ankle: nothing below the floor, foot stays where it is, joints change as little as possible; the correction is spread softly over time."""
import sys; KU=sys.argv[:]; import numpy as np; from mvloops import *; from mvclean import low
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
LEG=('UpperLeg','LowerLeg','Foot'); SG=np.array([[a,b,c] for a in(-1,1) for b in(-1,1) for c in(-1,1)],float)
def pts(k,G,js):
    W,T=world(k,G); W=np.array(W); T=np.array(T); s=FT[k].rig.size[js]/2; return np.einsum('fjab,jcb->fjca',W[:,js],SG[None]*s[:,None])+T[:,js][:,:,None]
def app(k,G,js,D):
    O=G.copy()
    for m,j in enumerate(js): O[:,3+3*j:6+3*j]=(R.from_rotvec(G[:,3+3*j:6+3*j])*R.from_rotvec(D[:,3*m:3*m+3])).as_rotvec()
    return O
import os; SHIN=float(os.environ.get('SHINTOL','.06'))   # how far the edge of a shin may dip into the floor (the film itself does it in deep crouches)
TL3=np.array([0.,-SHIN,0.])
WJ=np.array([.35,.5,.5,.30,3.,3.,.20,.6,.6])
def solve(k,G,js,near,tol=.0,it=7):
    """G only the frames with a problem -> joint changes (rad)"""
    P0=pts(k,G,js); F0=P0[:,2].copy(); F0[:,:,1]+=np.maximum(0,tol-F0[:,:,1].min(1))[:,None]; D=np.zeros((len(G),9)); wf=np.where(near,.9,.35)[:,None,None]
    def res(D): P=pts(k,app(k,G,js,D),js); return np.concatenate([(5*np.minimum(0,P[...,1]-tol-TL3[None,:,None])).reshape(len(G),-1),((P[:,2]-F0)*wf).reshape(len(G),-1),D*WJ],1)
    for _ in range(it):
        r=res(D); J=np.stack([(res(D+1e-4*u)-r)/1e-4 for u in np.eye(9)],2); H=np.einsum('fai,faj->fij',J,J)+np.eye(9)*1e-3; D=D-np.clip(np.linalg.solve(H,np.einsum('fai,fa->fi',J,r)[...,None])[...,0],-.25,.25)
    return D
def kneeup(k,G,on,tol=.0,passes=4,sig=1.6,say=True):
    """G in the world, on = frames on the floor"""
    if k!='R15': return G
    r=FT[k].rig; O=G.copy()
    for s in('Left','Right'):
        js=np.array([r.idx[s+x] for x in LEG]); a0=(pts(k,O,js)[...,1]-TL3[None,:,None]).min((1,2)); 
        for q in range(passes):
            y=pts(k,O,js)[...,1]-TL3[None,:,None]; m=y.min((1,2))*on; b=np.nonzero(m<tol-.004)[0]
            if not len(b): break
            D=np.zeros((len(O),9)); D[b]=solve(k,O[b],js,(y[b,2].min(1)<.12)); D=gaussian_filter1d(D,sig if q<passes-1 else 1.,axis=0)*(1.25 if q<passes-1 else 1); O=app(k,O,js,D)
        a1=(pts(k,O,js)[...,1]-TL3[None,:,None]).min((1,2)); c=np.linalg.norm(pts(k,O,js)-pts(k,G,js),axis=-1).max((1,2))
        if say: print(k,s,'leg below the floor: frames',int(((a0<-.02)&on).sum()),'deepest %.2f'%(a0*on).min(),'->',int(((a1<-.02)&on).sum()),'deepest %.2f'%(a1*on).min(),'| leg moved p99 %.2f max %.2f'%tuple(np.percentile(c[c>.002],[90,100])) if (c>.002).any() else '',flush=True)
    return O
if __name__=='__main__':
    import pickle
    for k in KU[1:]:
        for g in('Idle','Walk','Run','Sprint','Crouch'):
            p=f'mv/loops_{k}_{g}.pkl'; C=pickle.load(open(p,'rb'))
            for c in C:
                Q=c['Q']; N=len(Q); O=kneeup(k,np.concatenate([Q]*3),np.ones(3*N,bool),say=False)[N:2*N]; W,T=world(k,Q); a=low(k,W,T)[...,1].min(); W,T=world(k,O); b=low(k,W,T)[...,1].min()
                if a<-.02: print(k,c['name'],'deepest point below the floor %.2f -> %.2f'%(a,b))
                c['Q']=O
            pickle.dump(C,open(p,'wb'))
