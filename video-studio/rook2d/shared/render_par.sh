#!/bin/bash
# Parallel full render: bash shared/render_par.sh <episode> [n=4]  (run from video-studio/rook2d, server on :8770)
# Splits the frames into n ranges (one Chromium each), then joins them losslessly into <episode>/video_only.mp4.
EP=$1; N=${2:-4}; set -e
python3 "$(dirname "$0")/rook_gate.py" "$EP"
for ((k=0;k<N;k++)); do SKIP_GATE=1 node "$(dirname "$0")/render.cjs" "$EP" full $k $N > "$EP/render_$k.log" 2>&1 & done
wait
grep -h "PAGE ERRORS\|QA" "$EP"/render_[0-9]*.log   # part logs only (a render_par.log beside them broke set -e, ep.3)
for ((k=0;k<N;k++)); do if [ ! -s "$EP/video_part_$k.mp4" ] || ! grep -q "PAGE ERRORS" "$EP/render_$k.log"; then echo "PART $k FAILED - see $EP/render_$k.log (parts kept, nothing joined)"; exit 1; fi; done
: > "$EP/.parts.txt"; for ((k=0;k<N;k++)); do echo "file 'video_part_$k.mp4'" >> "$EP/.parts.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$EP/.parts.txt" -c copy "$EP/video_only.mp4" && rm -f "$EP"/video_part_*.mp4 "$EP/.parts.txt"
echo DONE "$EP/video_only.mp4"
