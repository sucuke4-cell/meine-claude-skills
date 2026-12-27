"""Roblox rigs as boxes + FK. Units studs, axes x right, y up, z back (forward -z)."""
import numpy as np
I=np.eye(3)
def _r15():
    P={}  # name:(size,parent,C0,C1)
    P['LowerTorso']=((2,.4,1),None,(0,0,0),(0,-.0,0))
    P['UpperTorso']=((2,1.6,1),'LowerTorso',(0,.2,0),(0,-.8,0))
    P['Head']=((1.2,1.2,1.2),'UpperTorso',(0,.8,0),(0,-.6,0))
    for s,n in((1,'Right'),(-1,'Left')):
        P[n+'UpperArm']=((1,1.169,1),'UpperTorso',(s*1,.563,0),(-s*.5,.394,0))
        P[n+'LowerArm']=((1,1.052,1),n+'UpperArm',(0,-.334,0),(0,.259,0))
        P[n+'Hand']=((1,.3,1),n+'LowerArm',(0,-.501,0),(0,.125,0))
        P[n+'UpperLeg']=((1,1.217,1),'LowerTorso',(s*.5,-.2,0),(0,.421,0))
        P[n+'LowerLeg']=((1,1.193,1),n+'UpperLeg',(0,-.401,0),(0,.379,0))
        P[n+'Foot']=((1,.3,1),n+'LowerLeg',(0,-.547,0),(0,.102,0))
    return P
def _r6():
    P={}
    P['Torso']=((2,2,1),None,(0,0,0),(0,0,0))
    P['Head']=((1.2,1.2,1.2),'Torso',(0,1,0),(0,-.6,0))
    for s,n in((1,'Right'),(-1,'Left')):
        P[n+' Arm']=((1,2,1),'Torso',(s*1,.5,0),(-s*.5,.5,0))
        P[n+' Leg']=((1,2,1),'Torso',(s*1,-1,0),(s*.5,1,0))
    return P
RIGS={'R15':_r15(),'R6':_r6()}
import numba as nb
@nb.njit(cache=True)
def _fk(root,Rj,par,c0,c1):
    n=len(par); W=np.empty((n,3,3)); T=np.empty((n,3)); W[0]=Rj[0]; T[0]=root
    for i in range(1,n):
        p=par[i]
        for a in range(3):
            for b in range(3): W[i,a,b]=W[p,a,0]*Rj[i,0,b]+W[p,a,1]*Rj[i,1,b]+W[p,a,2]*Rj[i,2,b]
        for a in range(3): T[i,a]=T[p,a]+W[p,a,0]*c0[i,0]+W[p,a,1]*c0[i,1]+W[p,a,2]*c0[i,2]-W[i,a,0]*c1[i,0]-W[i,a,1]*c1[i,1]-W[i,a,2]*c1[i,2]
    return W,T
class Rig:
    def __init__(s,kind):
        s.kind=kind; s.P=RIGS[kind]; s.names=list(s.P); s.idx={n:i for i,n in enumerate(s.names)}; s.n=len(s.names)
        s.size=np.array([s.P[n][0] for n in s.names],float); s.par=np.array([-1 if s.P[n][1] is None else s.idx[s.P[n][1]] for n in s.names])
        dep=[0]*s.n
        for i in range(1,s.n): dep[i]=dep[s.par[i]]+1
        s.size=s.size*(1-.008*np.array(dep))[:,None]
        s.c0=np.array([s.P[n][2] for n in s.names],float); s.c1=np.array([s.P[n][3] for n in s.names],float)
    def fk(s,root,Rj):
        """root xyz of base part, Rj (n,3,3) joint rotations (joint 0 = world rotation of base part)"""
        return _fk(np.asarray(root,float),np.asarray(Rj,float),s.par,s.c0,s.c1)
def over(r,up=('UpperTorso',),e=.008):
    """measured in the kick film (layer.py): where two faces share one plane, chest lies over hips; everywhere else the inner part lies on top. Changes the sizes by under 2 %, only for the picture"""
    f=np.ones(r.n)
    for c in range(1,r.n): f[c]=f[r.par[c]]*(1+e if r.names[c] in up else 1-e)
    r.size[:]=np.array([r.P[n][0] for n in r.names],float)*f[:,None]; return r
