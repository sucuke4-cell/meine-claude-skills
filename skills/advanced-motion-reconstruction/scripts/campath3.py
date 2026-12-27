"""the small camera follows a rule: it turns towards one of three angles with rate r per second (walk 0, tunnel / low moves +a, wall -b). switch times fitted to camscan. -> fit/campath.npy"""
import numpy as np; from scipy.optimize import minimize
EV={'R15':[(421,1),(434,0),(753,1),(782,0),(3193,1),(3511,2),(3692,0),(3710,1),(3728,0),(3743,2),(4508,0)],'R6':[(756,1),(782,0),(3222,1),(3563,2),(3691,0),(3710,1),(3724,0),(3739,2),(4507,0)]}
def path(ev,ts,A,r):
    y=0.; o=np.zeros(5687); j=0; tgt=0.; n=0
    for i in range(5687):
        t=i; cur=t-1.
        while n<len(ts) and ts[n]<=t: d=max(0.,ts[n]-cur); y=A[tgt_]+(y-A[tgt_])*np.exp(-r*d/60) if d>0 else y; cur=max(cur,ts[n]); tgt_=ev[n][1]; n+=1
        if i==0: tgt_=0
        y=A[tgt_]+(y-A[tgt_])*np.exp(-r*(t-cur)/60); o[i]=y
    return o
C=np.load('fit/campath_old.npy').copy()
for m,k in enumerate(('R6','R15')):
    d=np.concatenate([np.load(f'fit/camscan_{k}{q}.npz')['d'] for q in('_ramps','')]); f=d[:,0].astype(int); ok=(d[:,2]>.6)&(f<4548)&~((f>=764)&(f<=786)&(d[:,1]<14)|(f>=794)&(f<=800)); ev=EV[k]; S=np.r_[np.full(len(ev),1.),1.,1.,.2]; x0=np.r_[[e[0] for e in ev],24.76,-77.3,4.]
    def cost(x): p=path(ev,x[:len(ev)],[0.,x[-3],x[-2]],x[-1]); e=np.abs(p[f[ok]]-d[ok,1]); return np.minimum(e,4.).mean()
    x=x0
    for _ in range(4): q=minimize(lambda z:cost(x0+z*S),(x-x0)/S,method='Nelder-Mead',options=dict(maxfev=700,initial_simplex=(x-x0)/S+np.vstack([np.zeros(len(x0)),np.eye(len(x0))]))); x=x0+q.x*S
    p=path(ev,x[:len(ev)],[0.,x[-3],x[-2]],x[-1]); e=np.abs(p[f[ok]]-d[ok,1]); EE=p[f]-d[:,1]; print(k,[(int(a),round(float(b),1),round(float(c),1)) for a,b,c in zip(f,d[:,1],p[f]) if a<900][::2]); print(k,'switch',x[:len(ev)].round(1),'tunnel %.2f wall %.2f rate %.2f'%tuple(x[-3:]),'error median %.2f p90 %.2f'%(np.median(e),np.percentile(e,90))); C[m]=p
np.save('fit/campath.npy',C)
# final: switch times refined with the flag poles (flagyaw.py), angles as measured
TS={'R6':([(428.1,1),(429.,0),(757.1,1),(785.2,0),(3222.4,1),(3559.6,2),(3691.,0),(3709.8,1),(3723.5,0),(3739.,2),(4507.,0)],24.9,-77.3,3.99),'R15':([(420.9,1),(430.1,0),(753.,1),(785.,0),(3193.3,1),(3510.6,2),(3692.,0),(3710.8,1),(3728.2,0),(3743.,2),(4508.,0)],25.,-77.5,3.99)}
for m,k in enumerate(('R6','R15')): ev,a,b,r=TS[k]; C[m]=path(ev,[e[0] for e in ev],[0.,a,b],r)
np.save('fit/campath.npy',C)
