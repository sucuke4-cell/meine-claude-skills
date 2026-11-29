#!/bin/bash
# Detached render queue: renders every episode listed in episodes/QUEUE.txt (one per line) in order,
# skipping ones whose render.log already says "QUEUE DONE <ep>". Add lines any time; a line "END" stops it.
# Start: nohup setsid ./queue_runner.sh > queue_runner.log 2>&1 &
cd "$(dirname "$0")"
while true; do
  next=""; while read -r ep; do [ -z "$ep" ] && continue; [ "$ep" = "END" ] && { [ -z "$next" ] && exit 0; break; }
    grep -q "QUEUE DONE $ep" "episodes/$ep/render.log" 2>/dev/null && continue; next="$ep"; break; done < episodes/QUEUE.txt
  if [ -z "$next" ]; then sleep 60; continue; fi
  # never overlap with another queue process (old chained waits)
  while pgrep -f "render_queue.sh" > /dev/null; do sleep 30; done
  grep -q "QUEUE DONE $next" "episodes/$next/render.log" 2>/dev/null && continue
  echo "$(date) start $next"; ./render_queue.sh "$next"; echo "$(date) done $next"
done
