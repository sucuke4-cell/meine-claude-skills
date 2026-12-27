"""fit one flat circle in space to a light arc that is seen in both recordings (points picked in the comparison crop: +200,+60 = film pixels)"""
import numpy as np
from vfxvid3 import cam as cam_,TS,SHK
def cam(j,n): n=int(n); return cam_(j,n+TS[n,j],SHK[n,j])      # real time and shake of that film picture
from scipy.optimize import least_squares
def proj(v,X): c=(X-v.C)@v.R.T; z=c[:,2]; return np.c_[v.f*c[:,0]/z+v.cx,v.f*c[:,1]/z+v.cy]
def circle(p,n=361):
    c=p[:3]; nr=np.array([np.sin(p[3])*np.cos(p[4]),np.cos(p[3]),np.sin(p[3])*np.sin(p[4])]); a=np.cross(nr,[.1,0,1.]); a/=np.linalg.norm(a); b=np.cross(nr,a); t=np.linspace(0,2*np.pi,n)
    return c+abs(p[5])*(np.outer(np.cos(t),a)+np.outer(np.sin(t),b)),t
def fit(obs,x0):      # obs = [(frame, view 0 side / 1 behind, points)]
    ob=[(cam(j,float(n)),np.array(o,float)+[200,60]) for n,j,o in obs]
    def res(p):
        X,_=circle(p); r=[]
        for v,o in ob:
            q=proj(v,X); d=o[:,None]-q[None]; k=(d**2).sum(-1).argmin(1); s=q[(k+1)%360]-q[k-1]; s/=np.linalg.norm(s,axis=1)[:,None]+1e-9; e=o-q[k]; en=np.linalg.norm(e,axis=1); r.append(np.where(en>12,en,e[:,0]*s[:,1]-e[:,1]*s[:,0]))
        return np.r_[np.concatenate(r),.6*(abs(p[5])-2.8)]
    best=min((least_squares(res,np.array(x)) for x in x0),key=lambda s:s.cost); X,t=circle(best.x); r=res(best.x)[:-1]
    print('params',best.x.round(3).tolist(),'rms px',np.sqrt((r**2).mean()).round(2),'max',abs(r).max().round(2))
    for (v,o),(n,j,_) in zip(ob,obs): q=proj(v,X); print(' ',n,'side' if j==0 else 'behind',[int(np.degrees(t[((a-q)**2).sum(1).argmin()])) for a in o])
    return best.x
if __name__=='__main__':
    x0=lambda y:[(cx,y,cz,th,ph,r) for cx in(-.5,.7) for cz in(-2,-.7) for th in(.25,.6) for ph in(0,1.6,3.1,4.7) for r in(2.6,)]
    print('hit 4'); fit([(92,0,[(177,361),(210,361),(270,351),(405,297),(420,288),(440,275),(460,260),(473,246),(481,232),(479,226),(472,221),(460,217),(447,216)]),(92,1,[(391,252),(430,257),(480,287),(515,330),(527,370),(520,400),(502,428),(232,277),(255,270)])],x0(2.6))
    print('hit 3'); fit([(67,0,[(270,505),(300,511),(340,509),(370,502),(420,485),(465,457),(490,430),(502,405)]),(67,1,[(212,472),(230,445),(255,425),(285,412),(545,442),(556,465),(559,492),(555,520)])],x0(1.))
    print('hit 2'); fit([(47,1,[(497,252),(539,263),(581,287),(613,318),(631,350),(642,376),(289,384),(283,413)]),(41,0,[(383,405),(399,374)]),(43,0,[(410,322),(435,302)])],x0(2.6))
