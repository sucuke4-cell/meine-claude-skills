#!/bin/sh
# Whole way from nothing to film and page: sh build.sh WORK_FOLDER NODE_FOLDER [python with bpy]. NODE_FOLDER has three and esbuild. Sound afterwards: video-studio/shared/sfx_designer.py with sfx_recipes/moonmoth.json
set -e; L=$(cd "$(dirname "$0")" && pwd); E=$L/..; mkdir -p "$1"; W=$(cd "$1" && pwd); N=$(cd "$2" && pwd); PY=${3:-python3}; cd "$W"; mkdir -p moth stage fxart pictures
[ -f moth/Moonmoth.glb ] || $PY -B "$E/moonmoth.py" moth
[ -f stage/stage.glb ] || $PY -B "$E/moonmoth_scene.py" moth stage --stage
$PY -B "$E/moonmoth_fxart.py" fxart
NODE_PATH="$N/node_modules" "$N/node_modules/.bin/esbuild" "$L/film.js" --bundle --minify-whitespace --format=iife --outfile=film.bundle.js --log-level=warning
$PY -B "$E/../kit/turntable.py" moth/Moonmoth.glb Moonmoth_3D.html "Moonmoth" "Mit dem Finger drehen. Tippe auf Hieb." "$N" 2048 --page "$L" --picture wave=fxart/wave.png --picture wavelit=fxart/wave_lit.png --picture dial=fxart/dial.png --picture smallmoth=stage/smallmoth.png
for i in 0 1 2 3; do node "$L/render.mjs" "$W" pictures 1080 1920 part $i 4 & done; wait
ffmpeg -v error -y -framerate 30 -i pictures/f_%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p film.mp4
