#!/usr/bin/env bash
# Render several episodes one after another (after the current build finishes). Usage: ./render_queue.sh ep1 ep2 ...
cd "$(dirname "$0")"
while pgrep -f "render.mjs" > /dev/null; do sleep 20; done
for ep in "$@"; do
  WORKERS=4 ./build.sh "episodes/$ep" > "episodes/$ep/render.log" 2>&1
  python3 shared/pace_check.py "episodes/$ep" >> "episodes/$ep/render.log" 2>&1
  python3 shared/bright_check.py "out/$ep.mp4" | tail -2 >> "episodes/$ep/render.log" 2>&1
  echo "QUEUE DONE $ep" >> "episodes/$ep/render.log"
done
