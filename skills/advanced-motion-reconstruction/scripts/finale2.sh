#!/bin/bash
# films of the finished motion from two separately rendered halves (R6, R15): full comparison, slow places, all clips from three sides
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JQ=97; P=ve/bin/python; set -e
while pgrep -f "fullvid.py R6 0 5686" >/dev/null; do sleep 5; done; echo "R6 HALF $(ls out/half_R6 | wc -l) $(date)"
$P fullvid.py R15 0 3799 out/half_R15 1 3; while pgrep -f "fullvid.py R15 3800" >/dev/null; do sleep 5; done; echo "R15 HALF $(ls out/half_R15 | wc -l) $(date)"
rm -rf out/full; $P joinhalves.py out/half_R6 out/half_R15 out/full 0 5686
sed -n '/^ffmpeg.*new_full/,$p' finale.sh > out/finale_rest.sh; . out/finale_rest.sh; echo "FINALE2 READY $(date)"
