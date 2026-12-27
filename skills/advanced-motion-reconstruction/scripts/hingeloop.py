"""the same as hingeout.py for a seamless loop: smallest extra elbow bend (hinge only) that keeps the forearm out of the body, smooth round the cycle. python hingeloop.py KIND Group Clip Left [limit]"""
import sys,pickle; HL=sys.argv[:]; sys.argv=['x']; from penet import *; import numpy as np; from scipy.ndimage import gaussian_filter1d
k,g,cn,side=HL[1:5]; lim=float(HL[5]) if len(HL)>5 else .10; p=f'mv/loops_{k}_{g}.pkl'; L=pickle.load(open(p,'rb')); c=[x for x in L if x['name']==cn][0]; Q=np.array(c['Q']); r=FT[k].rig; j=3+3*r.idx[side+'LowerArm']
def pen(q): W,T=world(k,q); o=penet(k,np.array(W),np.array(T)); return np.max([o[n] for n in(side+'LowerArm',side+'Hand') if n in o],0)
closed=np.abs(Q[0]-Q[-1]).max()<1e-6; n=len(Q)-closed; q=Q[:n].copy(); p0=pen(q); need=np.zeros(n)
for i in np.nonzero(p0>lim)[0]:
    d=np.radians(np.arange(0,125,2.5)); t=np.repeat(q[i][None],len(d),0); t[:,j]=np.minimum(t[:,j]+d,np.radians(112)); v=pen(t); ok=np.nonzero(v<=lim*.9)[0]; need[i]=d[ok[0]] if len(ok) else d[v.argmin()]
for sg in(5,4,3,2):
    for t in np.arange(1,4,.1):
        x=gaussian_filter1d(need,sg,mode='wrap')*t; w=q.copy(); w[:,j]=np.minimum(w[:,j]+x,np.radians(114)); v=pen(w)
        if v.max()<=lim: break
    if v.max()<=lim: break
bnd=np.degrees(w[:,j]); print(cn,side,'in body %.2f -> %.2f'%(p0.max(),v.max()),'bend',bnd.min().round(),bnd.max().round(),'largest bend change per frame %.1f (before %.1f)'%(np.abs(np.diff(np.r_[bnd,bnd[0]])).max(),np.abs(np.diff(np.degrees(np.r_[q[:,j],q[0,j]]))).max()),'smooth',sg)
Q[:n]=w
if closed: Q[-1]=Q[0]
c['Q']=Q
if v.max()<=lim+.02: pickle.dump(L,open(p,'wb')); print('saved')
