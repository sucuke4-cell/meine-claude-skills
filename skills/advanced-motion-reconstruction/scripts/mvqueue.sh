#!/bin/sh
# waits for a/b, then the other parts; at most 4 workers
while pgrep -f "mv_track.py" >/dev/null; do sleep 10; done
for p in "c 2817 3700" "d 3765 4660"; do set -- $p; for k in R6 R15; do ve/bin/python mv_track.py $k $2 $3 - mv/${k}_$1.npy > mv/${k}_$1.log 2>&1 & done; done; wait
for p in "e 4600 5250" "f 5236 5686"; do set -- $p; for k in R6 R15; do ve/bin/python mv_track.py $k $2 $3 - mv/${k}_$1.npy > mv/${k}_$1.log 2>&1 & done; done; wait; echo done > mv/ALL
