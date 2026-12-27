"""the measured change becomes calmer where the body is nearly still. python kpelcalm.py x.npy out.npy"""
import sys; KM=sys.argv[:]; sys.argv=['x','fit/Klock_v4_beforepelvis.npy','x','0','215','0']
from kpelvis import *; from edgesmooth import jitter; from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d
X=np.load(KM[1]); J=np.degrees(np.linalg.norm(jitter(QQ[:216,3:]),axis=2)); e=np.r_[J[:1].mean(1),J.mean(1),J[-1:].mean(1)]; e=gf(maximum_filter1d(e,5),1.5); w=np.clip((3.2-e)/1.6,0,1)[:len(X),None]; Y=(1-w)*X+w*gf(X,3.,axis=0); print('calm frames',np.nonzero(w[:,0]>.5)[0].tolist())
O=QQ.copy()
for m in range(216): O[m]=app(m,Y[m]*min(1,(216-m)/6))
np.save(KM[2],O)
