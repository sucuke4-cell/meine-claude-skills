#!/bin/sh
# From nothing to the film: sh build.sh WORK_FOLDER NODE_FOLDER [python with bpy]. Sound: video-studio/shared/sfx_recipes/koi_film.json
set -e; L=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; W=$(cd "$1" && pwd); N=$(cd "$2" && pwd); PY=${3:-python3}; cd "$W"; mkdir -p koi
[ -f koi/KoiBlaster.glb ] || $PY -B "$L/../koi_blaster.py" koi
NODE_PATH="$N/node_modules" "$N/node_modules/.bin/esbuild" "$L/film.js" --bundle --minify-whitespace --format=iife --outfile=film.bundle.js --log-level=warning
node "$L/check.mjs" "$W"
for i in 0 1 2; do node "$L/../moonmoth_live/render.mjs" "$W" pictures 1080 1920 part $i 3 & done; wait
ffmpeg -v error -y -framerate 30 -i pictures/f_%04d.jpg -c:v libx264 -crf 19 -pix_fmt yuv420p film.mp4
