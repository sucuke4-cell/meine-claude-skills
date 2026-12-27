"""which limbs / body still jump. python limbjumps.py KIND poses.npz [min]"""
import sys; JP=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *
k,src=JP[1:3]; r=np.load(src); F=r['fr'].astype(int); Q=r['Q']; S0=MP(k,loadz(k)); c=r['c'].sum(1); mn=float(JP[3]) if len(JP)>3 else (24 if k=='R6' else 30); print(k,src,'cost median %.3f p90 %.3f over 2.2: %d'%(np.median(c),np.percentile(c,90),(c>2.2).sum()))
for g,names in enumerate(LIMB[k]):
    P=Q[:,slots(S0,k,names)]; d=np.array([dist(P[j],P[j+1],k) for j in range(len(P)-1)]); m=median_filter(d,25); b=np.nonzero(d>np.maximum(mn,2.2*m))[0]; print(names[0],len(b),[(int(F[j]),int(d[j])) for j in b])
w=R.from_rotvec(Q[:,3:6]); d=np.degrees((w[:-1].inv()*w[1:]).magnitude()); b=np.nonzero(d>np.maximum(9,3*median_filter(d,25)))[0]; print('body',len(b),[(int(F[j]),int(d[j])) for j in b])
