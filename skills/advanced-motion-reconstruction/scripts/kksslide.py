"""slide of every stance at its real contact point (whole sole or toe), in % of body height (5 studs). python kksslide.py track.npy"""
import sys; SA=sys.argv[:]; sys.argv=['x',SA[1]]
from kfinal import *
X=np.load(SA[1]); out=[]
for s,a,b,pv in final1.CT:
    k=r.idx[s+'Foot']; P=np.array([point(X[i],k,pivot(k,pv))[0]+[0,0,TRV[i]] for i in range(a,b+1)]); d=np.linalg.norm(P[:,[0,2]]-np.median(P[:,[0,2]],0),axis=1); out.append(round(100*2*d.max()/5,2)); print(s,a,b,{'C':'whole sole','T':'toe'}.get(pv,pv),'slide %',out[-1],'path %',round(100*np.linalg.norm(np.diff(P[:,[0,2]],axis=0),axis=1).sum()/5,2),'height',P[:,1].min().round(3),P[:,1].max().round(3))
print('stances',len(out),'max',max(out),'under 1 %:',sum(o<1 for o in out))
