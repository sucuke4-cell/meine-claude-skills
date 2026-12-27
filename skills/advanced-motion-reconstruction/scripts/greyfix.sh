#!/bin/bash
# frames whose pose does not fit the newly read arm and leg ends: wide search there, polish around, path through time
cd "${MOTION_DIR:-.}"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; P=ve/bin/python; set -e
for k in R15 R6; do
 $P - $k <<'Q'
import sys,numpy as np; k=sys.argv[1]; r=np.load(f'fit/g0_{k}.npz'); d=r['c'].sum(1)-r['c_old'].sum(1); f=r['fr'].astype(int); b=np.zeros(len(f),bool)
for j in np.nonzero(d>.04)[0]: b[max(0,j-2):j+3]=True
q=np.zeros(len(f),bool)
for j in np.nonzero((abs(d)>.04)|b)[0]: q[max(0,j-2):j+3]=True
open(f'fit/gl_{k}.txt','w').write(str(f[b].tolist())); open(f'fit/gp_{k}.txt','w').write(' '.join(map(str,f[q]))); print(k,'search',b.sum(),'polish',q.sum())
Q
 echo "SEARCH $k $(date)"; NT=2 $P chjump.py $k fit/g0_$k.npz fit/g1_part.npz "$(cat fit/gl_$k.txt)" | tail -2 | cut -c1-300; $P mergeq.py fit/g0_$k.npz fit/g1_part.npz fit/g1_$k.npz
 echo "POLISH $k $(date)"; $P chpolish.py $k fit/g1_$k.npz fit/g2_part.npz fit/gp_$k.txt - 0 | tail -2 | cut -c1-300; $P mergeq.py fit/g1_$k.npz fit/g2_part.npz fit/g2_$k.npz
 echo "PATH $k $(date)"; $P pathfix.py $k fit/g2_$k.npz fit/g5_$k.npz 2 | grep -v min
 echo "GREY $k READY $(date)"; done
