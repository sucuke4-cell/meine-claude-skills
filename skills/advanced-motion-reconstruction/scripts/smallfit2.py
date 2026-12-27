"""common constants of the small camera: two shot presets (open ground / tunnel), one look-at point, one distance, one lens"""
import sys; sys.argv=['x']; from smallworld import *; from scipy.optimize import minimize
def par(y,h,TY,D,FO,dx=0.): a=np.radians(y); r=np.sqrt(D*D-(h-TY)**2); return np.array([a,np.arctan2(h-TY,r),r*np.sin(a),h,r*np.cos(a),FO])
O={}
for k in('R6','R15'):
    Z=loadz3(k); K=float(np.load(f'fit/path_{k}.npz')['K']); FA=[i for i in list(range(180,420,30))+list(range(1210,1440,30))+list(range(2100,2830,60)) if not Z['air'][i]]; O[k]=(data(k,FA,Z),data(k,[i for i in range(3290,3545,10)],Z),K)
def cost(p,k,T=2.):
    yA,hA,yB,hB,TY,D,FO=p; A,B,K=O[k]; a=[np.minimum(np.abs(res(o[1],o[2],par(yA,hA,TY,D,FO),*o[3:],K)),T).mean() for o in A]; b=[np.minimum(np.abs(res(o[1],o[2],par(yB,hB,TY,D,FO),*o[3:],K)),T).mean() for o in B]; return np.mean(a)+np.median(b)
for k in('R6','R15'):
    p=np.array([155.35,4.85,180.2,4.36,3.16,12.5,376.2])
    for it in range(3): r=minimize(cost,p,args=(k,),method='Nelder-Mead',options=dict(initial_simplex=np.vstack([p]+[p+e for e in np.diag([.3,.05,.3,.05,.1,.15,3.])]),maxiter=260,xatol=1e-3,fatol=1e-5)); p=r.x
    print(k,'yA %.2f hA %.3f yB %.2f hB %.3f look at %.3f distance %.3f f %.1f'%tuple(p),'cost',round(r.fun,3),flush=True); np.save(f'fit/smallfix_{k}.npy',p)
