#!/bin/bash
# idea pictures: tools/preview/ideas.sh <shot> <folder with .body.json> <texture folder> <out.jpg> [w] [h] [more .js]   (shots: bodies_ideas.py) ; star_a needs bear_ideas.py <folder>/bear.json
H=$(cd "$(dirname "$0")" && pwd); D=$2; F=$D/$1.scene.js
{ cat "$H/figure.js" "$H"/directors/ideas_*.js; echo "const BODY = $(cat "$D/$1.body.json"), MORE = $(cat "$D/thread_b.body.json"), BEAR = $(cat "$D/bear.json" 2>/dev/null || echo null); export default { dur: 1, draw(K, t) { SHOT['$1'](K, 0, BODY); } };"; } > "$F"
CELL=${5:-960} node "$H/../cine/render.mjs" "$F" "$3" "$4.tmp.jpg" 0 "${5:-960}" "${6:-540}" && convert "$4.tmp.jpg" -crop "${5:-960}x${6:-540}+3+3" +repage -quality 94 "$4" && rm "$4.tmp.jpg"
