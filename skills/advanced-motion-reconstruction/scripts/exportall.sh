#!/bin/bash
# finished take -> clips -> Roblox files, zips, Blender files, checks
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; P=ve/bin/python; set -e
for k in R6 R15; do $P mvshots.py $k > out/shots_$k.log; done
$P export_moveset.py
(cd deliver/roblox; for k in R6 R15; do rm -f Moveset_${k}_einzeln.zip; zip -qr Moveset_${k}_einzeln.zip $k; done)
for k in R6 R15; do $P rbxcheck.py $k 3 | tail -1; done
./makeblend.sh
