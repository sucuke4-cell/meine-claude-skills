"""where did the build (foot lock, push out of the body, head) turn a part away from the smoothed solve? python builddiff.py KIND full.npz sm.npz [min degrees]"""
import sys; BD=sys.argv[:]; sys.argv=['x']; import numpy as np; from penet import world; from mvclean import FT,TL
k,f,s=BD[1:4]; mn=float(BD[4]) if len(BD)>4 else 15; z=np.load(f); m=np.load(s); F=z['fr'].astype(int); a=np.array(world(k,z['G'])[0]); b=np.array(world(k,m['G'][:len(F)])[0]); t=np.einsum('fnij,fnij->fn',a,b); d=np.degrees(np.arccos(np.clip((t-1)/2,-1,1))); ix=FT[k].rig.idx
for n,j in ix.items():
    if n=='Head': continue
    v=d[:,j]; R_=[]
    for i in np.nonzero(v>mn)[0]:
        if R_ and F[i]-R_[-1][1]<=4: R_[-1][1]=int(F[i]); R_[-1][2]=max(R_[-1][2],round(float(v[i])))
        else: R_.append([int(F[i]),int(F[i]),round(float(v[i]))])
    print(f'{k} {n:14} median {np.median(v):.1f} p99 {np.percentile(v,99):.1f} max {v.max():.1f} frames>{mn:.0f}: {(v>mn).sum()}',[tuple(r) for r in sorted(R_,key=lambda r:-r[2])[:14]])
np.save(f'mv/builddiff_{k}.npy',d)
