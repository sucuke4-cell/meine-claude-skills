#!/bin/bash
# films of the finished motion: full comparison, slow places, all clips from three sides
cd "${MOTION_DIR:-.}"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; P=ve/bin/python; set -e
rm -rf out/full out/full_whole out/sh; mkdir -p out/full
echo "FULL $(date)"; $P fullvid.py R6,R15 0 5686 out/full 1 4; ls out/full | wc -l
ffmpeg -v error -y -framerate 60 -i out/full/%05d.jpg -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart out/new_full.mp4; echo "FULL READY $(date)"
$P - <<'Q'
S=[(319,396),(1080,1110),(1114,1206),(1606,1653),(1776,1800),(1872,1906),(1931,1963),(3300,3390),(3772,3875),(4430,4507),(4600,4700),(5052,5237),(5264,5312)]; Q=(1,2,3,4,5,6,9,12); L=[]
for sp,ix in((2,range(len(S))),(4,Q)):
    for n in ix:
        for i in range(S[n][0],S[n][1]+1): L.append(f"file 'full/{i:05d}.jpg'\nduration {sp/60:.6f}")
open('out/slow.txt','w').write('\n'.join(L)+'\n'+L[-1].split('\n')[0]+'\n')
Q
ffmpeg -v error -y -f concat -safe 0 -i out/slow.txt -vf fps=60 -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -movflags +faststart out/new_slow.mp4; echo "SLOW READY $(date)"
$P sheetvid.py out/sh; ffmpeg -v error -y -framerate 60 -i out/sh/%05d.jpg -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -movflags +faststart out/new_sheet.mp4; echo "SHEET READY $(date)"
