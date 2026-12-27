"""opponent: one common hit reaction (tilt curve, push curve) placed on the real clock, sizes and times fitted to the measured silhouettes. writes fit/Dworld.npy (backup kept)"""
import numpy as np, shutil, os
from scipy.interpolate import PchipInterpolator as PC
from scipy.optimize import least_squares
A_=[-1,0,.7,1.3,2.6,3.4,3.9,5.2,5.7,6.8,8.1,9.4,10.1,12.1,13.8,14.7,15.8,17,40]; P_=[0,0,.9,2.0,5.4,6.8,7.6,8.9,9.0,8.6,7.2,6.1,5.6,3.7,1.9,1.1,.35,0,0]
cu=PC(A_,np.array(P_)/9.); st=PC([-1,0,1.3,2.6,3.9,5.2,6.8,8.1,9.4,12,14,16,18,60],[0,0,.07,.17,.33,.54,.70,.80,.87,.945,.98,1,1,1])
c_=lambda a:np.where((a<0)|(a>17),0,cu(np.clip(a,-1,40))); s_=lambda a:np.where(a<0,0,np.where(a>18,1,st(np.clip(a,-1,60))))
D=np.load('fit/dummy2.npy'); S=np.load('out/Kj4_time.npy')[:157]; W=np.load('fit/Dworld.npy' if not os.path.exists('fit/Dworld_v3.npy') else 'fit/Dworld_v3.npy'); TR=np.load('fit/Ktravel.npy')
t=np.arange(157)+S[:,0]; p=D[:157,0,0]-1.1; z=D[:157,0,1]+.11; v=D[:157,0,3]>.5; ok=np.isfinite(p)&v&(t<152)
H0=np.array([14.2,37.,60.6,84.5,104.5,114.2])
def model(x,t):
    h=x[:6];a=x[6:12];P=x[12:18]; b=np.interp(t,[0,20,33,150],[0,0,x[18],x[18]]); return b+sum(a[k]*c_(t-h[k]) for k in range(6)), x[19]+sum(P[k]*s_(t-h[k]) for k in range(6)), b
def res(x): m,q,_=model(x,t[ok]); return np.r_[(m-p[ok])/.6,(q-z[ok])/.05,(x[:6]-H0)/1.5,(x[6:12]-9)/2]
r=least_squares(res,np.r_[H0,np.full(6,9.),.9,.55,.2,.9,.4,.75,-1.5,0],loss='soft_l1'); x=r.x; m,q,b=model(x,t[ok]); print('hit times',x[:6].round(2),'tilt',x[6:12].round(1),'push',x[12:18].round(2),'measuring offset',x[18].round(2)); print('rest tilt deg',np.sqrt(np.mean((m-p[ok])**2)).round(2),'z',np.sqrt(np.mean((q-z[ok])**2)).round(3),'worst',np.abs(m-p[ok]).max().round(1),np.abs(q-z[ok]).max().round(2))
T=np.arange(244.); m,q,b=model(x,T); pit=m-b; zz=q-x[19]; N=W.copy(); w=np.clip((T-146)/5,0,1); w=w*w*(3-2*w); N[:,0]=np.radians(pit)*(1-w)+W[:,0]*w
zw=zz*(1-w)+(W[:,2]+TR)*w; print('z at 146: new',zz[146].round(2),'old',(W[146,2]+TR[146]).round(2)); N[:,2]=zw-TR; 
if __name__=='__main__':
    if not os.path.exists('fit/Dworld_v3.npy'): shutil.copy('fit/Dworld.npy','fit/Dworld_v3.npy')
    np.save('fit/Dworld.npy',N); np.save('fit/Dhits.npy',x)
