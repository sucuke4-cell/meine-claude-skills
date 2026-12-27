"""the plain test for the head: how far is OUR nose from the nose in the film (small view, pixels)? python nosepx.py KIND [full.npz pattern]"""
import sys,os; NPX=sys.argv[:]
if len(NPX)>2 and __name__=='__main__': os.environ['FULL']=NPX[2]
sys.argv=['x']
from headdir import *
def geo(k,z,W=None,T=None):
    """pivot of the head and offsets, per frame, in the root frame"""
    if W is None: W,T=world(k,z['G']); W=np.array(W); T=np.array(T)
    h=FT[k].rig.idx['Head']; g=z['G'].copy(); a=3+3*h; g[:,a:a+3]=(R.from_rotvec(g[:,a:a+3])*R.from_euler('XZ',[60,40],degrees=True)).as_rotvec(); W2,T2=world(k,g); W2=np.array(W2)[:,h]; T2=np.array(T2)[:,h]
    # T = P + W c  and T2 = P + W2 c -> c
    A=(W[:,h]-W2); c=np.linalg.lstsq(A.reshape(-1,3),(T[:,h]-T2).reshape(-1),rcond=None)[0]; return W,T,T[:,h]-W[:,h]@c,c,h
def proj(v,p): q=v.R@(p-v.C); return np.array([v.cx+v.f*q[0]/q[2]-868,v.cy+v.f*q[1]/q[2]-18,v.f/q[2]])
if __name__=='__main__':
    k=NPX[1]; z=loadz(k); O=np.load(f'mv/nose_{k}.npy'); f0=int(z['fr'][0]); W,T,P,c,h=geo(k,z); nc=np.asarray(FT[k].noseC); print(k,'pivot->centre',c.round(3),'nose',nc.round(3)); m=(O[:,9]>.3)&(O[:,0]>318); E=np.full((len(O),3),np.nan)
    for n in np.nonzero(m)[0]: i=int(O[n,0]); E[n]=proj(cam(k,i),T[i-f0,h]+W[i-f0,h]@nc)
    d=E[:,:2]-O[:,6:8]; e=np.hypot(*d.T); np.save(f'mv/nosepx_{k}.npy',np.c_[O[:,0],d,E[:,2]]); print('nose seen in %.3f of the frames, error px median %.1f p90 %.1f p99 %.1f, mean direction'%(m[O[:,0]>318].mean(),*np.nanpercentile(e,[50,90,99])),np.nanmedian(d,0).round(1),'= %% of height median %.2f p90 %.2f'%tuple(np.nanpercentile(100*e/E[:,2]/5,[50,90])))
    for q in('Idle','Turn','Walk','Run','Sprint','Jump','Land','Stop','Dash','Crouch','Climb','Fall','Fly'):
        s=m&np.array([any(a<=f<=b for a,b,x,_ in TL[k] if x==q) for f in O[:,0]]); print('  %s n %d px %.1f p90 %.1f dir %s'%(q,s.sum(),*np.percentile(e[s],[50,90]),np.median(d[s],0).round(1)),end='')
    print()
