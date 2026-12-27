"""python mergeq.py base.npz new.npz out.npz : frames of new replace those of base"""
import sys,numpy as np; n=dict(np.load(sys.argv[1])); r=np.load(sys.argv[2]); m={int(x):i for i,x in enumerate(n['fr'])}
for i,x in enumerate(r['fr'].astype(int)): n['Q'][m[x]]=r['Q'][i]; n['c'][m[x]]=r['c'][i]
np.savez(sys.argv[3],**n); print(sys.argv[3],len(r['fr']),'frames, cost median %.2f p90 %.2f'%tuple(np.percentile(n['c'].sum(1),[50,90])))
