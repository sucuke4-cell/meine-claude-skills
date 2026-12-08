#!/bin/bash
# Restart-proof full render: bash shared/render_resume.sh <episode> [chunks=16] [jobs=4]   (run from video-studio/rook2d)
# ep4 (2026-12-08): the cloud container restarted twice during a 35-min render_par.sh run and everything was lost.
# Here the video is cut into small chunks (~1 min each); a finished chunk gets a .done marker and is SKIPPED when the
# script is started again after a restart. When all chunks are done they are joined losslessly into <episode>/video_only.mp4.
EP=$1; N=${2:-16}; J=${3:-4}; set -e
D="$EP/chunks"; mkdir -p "$D"
python3 "$(dirname "$0")/rook_gate.py" "$EP"
todo=(); for ((k=0;k<N;k++)); do [ -f "$D/$k.done" ] || todo+=($k); done
echo "chunks to render: ${#todo[@]} of $N"
run(){ k=$1; SKIP_GATE=1 OUTDIR="$D" node "$(dirname "$0")/render.cjs" "$EP" full $k $N > "$D/$k.log" 2>&1 \
  && [ -s "$EP/video_part_$k.mp4" ] && grep -q "PAGE ERRORS" "$D/$k.log" && mv "$EP/video_part_$k.mp4" "$D/$k.mp4" && touch "$D/$k.done" && echo "chunk $k done"; }
i=0; for k in "${todo[@]}"; do run $k & i=$((i+1)); if (( i % J == 0 )); then wait; fi; done; wait
for ((k=0;k<N;k++)); do [ -f "$D/$k.done" ] || { echo "CHUNK $k FAILED - see $D/$k.log (run the script again)"; exit 1; }; done
grep -h "PAGE ERRORS\|QA warnings" "$D"/*.log | sort | uniq -c
: > "$D/list.txt"; for ((k=0;k<N;k++)); do echo "file '$k.mp4'" >> "$D/list.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$D/list.txt" -c copy "$EP/video_only.mp4"
echo DONE "$EP/video_only.mp4"
