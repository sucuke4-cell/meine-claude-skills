#!/bin/bash
# wide search on every 6th frame, then the frames between: polall3.sh KIND base.npz out.npz [first last]
cd "${MOTION_DIR:-.}"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; P=ve/bin/python; k=$1; cur=$2; L=${5:-5686}; t=fit/w_$k$6
for a in $(seq ${4:-0} 600 $L); do b=$((a+599)); [ $b -gt $L ] && b=$L; s=$(( (a+5)/6*6 ))
 $P chjump.py $k $cur ${t}_key.npz "range($s,$b+1,6)" || { sleep 20; $P chjump.py $k $cur ${t}_key.npz "range($s,$b+1,6)" || exit 1; }
 $P mergeq.py $cur ${t}_key.npz $3; cur=$3
 $P chpolish.py $k $cur ${t}_part.npz $a $b -6 || { sleep 20; $P chpolish.py $k $cur ${t}_part.npz $a $b -6 || exit 1; }
 $P mergeq.py $cur ${t}_part.npz $3; done; echo WIDE DONE $k
