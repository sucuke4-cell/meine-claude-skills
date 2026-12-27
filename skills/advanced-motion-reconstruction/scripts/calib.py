import numpy as np, cv2, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
# dummy frame: x = its right, y up, -z = its facing direction, floor y=0
v1=[((-2,3.95,-.5),(711,331)),((-2,3.95,.5),(791,334)),((-2,2.0,-.5),(708,468)),((-2,2.0,.5),(780,475)),((-1,0,-.5),(719,566)),((-1,0,.5),(784,574)),((-1,4,-.5),(725,304)),((-1,4,.5),(797,310))]
v2=[((-2,3.95,-.5),(782,287)),((-2,3.95,.5),(791,270)),((-2,2,-.5),(776,388)),((-2,2,.5),(785,362)),((-1,2,-.5),(724,381)),((-1,4,-.5),(721,279)),((-1,0,-.5),(715,480)),((-1,0,.5),(729,454)),((1,4,-.5),(622,267)),((-1,2.4,-.5),(720,360))]
def proj(p,X):
    Rm=R.from_rotvec(p[:3]).as_matrix(); C=(np.asarray(X,float)@Rm.T)+p[3:6]; f=p[6]
    return np.c_[640+f*C[:,0]/C[:,2],360+f*C[:,1]/C[:,2]]   # cv convention: y down, z forward
def fit(c,f=None):
    X=np.array([a for a,_ in c],float);x=np.array([b for _,b in c],float); best=None
    for f0 in ([f] if f else [514,700,1000]):
        K=np.array([[f0,0,640],[0,f0,360],[0,0,1]],float); ok,rv,tv=cv2.solvePnP(X,x,K,None,flags=cv2.SOLVEPNP_SQPNP)
        p0=np.r_[rv.ravel(),tv.ravel(),f0]
        fun=(lambda q:(proj(np.r_[q,f],X)-x).ravel()) if f else (lambda q:(proj(q,X)-x).ravel())
        r=least_squares(fun,p0[:6] if f else p0,loss='soft_l1'); 
        if best is None or r.cost<best.cost: best=r
    return (np.r_[best.x,f] if f else best.x),best
for n,c in(('v1',v1),('v2',v2)):
    p,r=fit(c); e=proj(p,[a for a,_ in c])-np.array([b for _,b in c]); C=-R.from_rotvec(p[:3]).as_matrix().T@p[3:6]
    print(n,'f',p[6].round(1),'vfov',np.degrees(2*np.arctan(360/p[6])).round(1),'rms',np.sqrt((e**2).sum(1).mean()).round(2),'cam',C.round(2)); print(e.round(1).tolist())
