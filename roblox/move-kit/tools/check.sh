#!/bin/bash
# Checks everything that can be checked without Roblox Studio, in parallel, about half a minute:
#   tools/check.sh <folder with luau, luau-lsp, luau-compile, globalTypes.d.luau>
# 1 types against the Roblox list  2 every file compiles  3 every move and every piece runs from the click to the end, nothing stays behind
# 4 the server's rules (cooldown, range, nonsense, held people, death, walls, healing)  5 every shape can be built  6 docs table is fresh  7 no shape is inside out (needs numpy)
L="${1:-$LUAU_TOOLS}"; cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
python3 tools/build_place.py > "$T/build" || { cat "$T/build"; exit 1; }
python3 tools/sourcemap.py "$T/map.json"
files=$(find src tools/film/tests.luau -name "*.luau" -not -path "*/Shapes/*")
( "$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" --sourcemap="$T/map.json" $(echo $files | tr ' ' '\n' | grep "^src") > "$T/types" 2>&1; echo $? > "$T/types.code" ) &
( "$L/luau-compile" --binary $files src/Shapes/*.luau 2>&1 > /dev/null | head -20 > "$T/compile" ) & # all files in one go: 0.5 s instead of 40
( python3 tools/film.py "$L/luau" "$T/film" all --dry > "$T/run" 2>&1 ) &
( python3 tools/film.py "$L/luau" - judge > "$T/judge" 2>&1 ) &
( python3 tools/film.py "$L/luau" - shapes > "$T/shapes" 2>&1 ) &
( python3 -c 'import numpy' 2> /dev/null && python3 tools/facing.py > "$T/facing" 2>&1 || { [ -s "$T/facing" ] || echo 'NOT CHECKED: which way the shapes face (pip install numpy)' > "$T/facing"; } ) &
( python3 tools/docs.py --check > "$T/docs" 2>&1 ) &
wait
bad=0
grep -v "^\[INFO\]\|^\[WARN\]" "$T/types"; [ "$(cat "$T/types.code")" = 0 ] || { echo "TYPES: problems"; bad=1; }
[ -s "$T/compile" ] && { cat "$T/compile"; bad=1; }
moves=$(grep "frames," "$T/run" | grep -vc "^stage"); wrong=$(grep -E "PROBLEM|WARN|left [1-9]|: 0 frames" "$T/run"); [ -n "$wrong" ] && { echo "$wrong"; bad=1; }
[ "$moves" -gt 60 ] || { echo "MOVES: only $moves ran"; tail -5 "$T/run"; bad=1; }
grep -q "^ALL RULES HOLD" "$T/judge" || { cat "$T/judge"; bad=1; }
grep -q "^SHAPES LOAD" "$T/shapes" || { cat "$T/shapes"; bad=1; }
grep -q "^fresh" "$T/docs" || { cat "$T/docs"; bad=1; }
grep -q "wrong way" "$T/facing" && bad=1; cat "$T/facing"
cat "$T/build"; tail -1 "$T/shapes"; tail -1 "$T/judge"; echo "$moves moves ran to the end"; grep -oE "^[A-Za-z]+: [0-9]+ frames, parts [0-9]+ beams [0-9]+" "$T/run" | awk '{print $7, $1, "beams"; print $5, $1, "parts"}' | sort -rn | head -6 | tr '\n' ' '; echo
[ $bad = 0 ] && echo "ALL CHECKS PASS (imitation of Roblox; Studio stays the judge)" || { echo "PROBLEMS"; exit 1; }
