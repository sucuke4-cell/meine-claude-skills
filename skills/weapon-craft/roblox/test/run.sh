#!/bin/sh
# Compares the Roblox script with the film and runs a whole life. sh run.sh LUAU_FOLDER NODE_FOLDER WEAPON.glb [WORK]
set -e; H=$(cd "$(dirname "$0")" && pwd); L=$(cd "$1" && pwd); N=$(cd "$2" && pwd); G=$3; W=${4:-/tmp/moonmoth_test}; mkdir -p "$W"; bad=0
for f in "$H"/../src/*.luau "$H"/../game/*.luau; do "$L/luau-compile" --binary "$f" >/dev/null || bad=1; done
[ -x "$L/luau-lsp" ] && { "$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" "$H"/../src/*.luau "$H"/../game/*.luau 2>&1 | grep -v "^\[" && bad=1; }
NODE_PATH="$N/node_modules" "$N/node_modules/.bin/esbuild" "$H/reference.mjs" --bundle --platform=node --format=cjs --outfile="$W/reference.cjs" --log-level=warning
python3 "$H/build.py" skeleton "$G" "$W"; node "$W/reference.cjs" "$W/skeleton.json" "$W/reference.json"; python3 "$H/build.py" test "$G" "$W"; "$L/luau" "$W/test_all.luau" | tee "$W/result.txt"
tail -1 "$W/result.txt" | grep -q "ALL PASS" && [ $bad = 0 ]
# picture of it (only with a fifth word): the script calculates every picture, a browser draws it.  sh run.sh LUAU NODE WEAPON.glb WORK FX.glb
if [ -n "$5" ]; then python3 "$H/build.py" test "$G" "$W" show.luau; "$L/luau" "$W/test_all.luau" > "$W/show.txt"; mkdir -p "$W/moth" "$W/fxm"; cp "$G" "$W/moth/Moonmoth.glb"; cp "$5" "$W/fxm/MoonmothFX.glb"
python3 -c "import json,sys; f=[json.loads(l[6:]) for l in open('$W/show.txt') if l.startswith('FRAME')]; json.dump({'names':json.load(open('$W/reference.json'))['names'],'frames':f},open('$W/show.json','w')); print(len(f),'pictures')"
NODE_PATH="$N/node_modules" "$N/node_modules/.bin/esbuild" "$H/show.js" --bundle --format=iife --outfile="$W/film.bundle.js" --log-level=warning
echo "now: node examples/moonmoth_live/render.mjs $W OUT 720 1280 times 1,3.9,4.1   (or part 0 1)"; fi
