"""rigid pose (pitch, y, z) of the training dummy per frame from its beige/white silhouette in both views"""
from fit import *
D=Fitter('R6')
def dq(p):   # rotate about the heel line (y0,z .5)
    th,y,z=p; M=R.from_euler('x',th); q=np.zeros(D.np); piv=np.array([0,0,.5]); q[:3]=M.apply(np.array([0,3,0])-piv)+piv+[0,y,z]; q[3:6]=M.as_rotvec(); return q
BX=[(300,60,980,656),(300,60,800,656)]
def obs(i):
    out=[]
