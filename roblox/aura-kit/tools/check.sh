#!/bin/bash
# Everything that can be checked without Roblox Studio, about half a minute:   tools/check.sh <folder with luau, luau-lsp, luau-compile, globalTypes.d.luau>
# 1 the files are built  2 types  3 compiles  4 the rules (tools/tests.luau, 80 checks)  5 four plays run without a warning and stay in the budget  6 every picture is in the list for uploading
L="${1:-$LUAU_TOOLS}"; cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 LUAU="$L/luau"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; bad=0
python3 tools/build.py --map "$T/map.json" || exit 1
src=$(find src -name "*.luau")
( "$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" --sourcemap="$T/map.json" $src 2>&1 | grep -v "^\[" > "$T/types" ) &
( "$L/luau-compile" --binary $src 2>&1 > /dev/null | head > "$T/compile" ) &
( python3 tools/aura.py test > "$T/rules" 2>&1 ) &
for p in film run day detail; do ( WORK="$T/$p" python3 tools/aura.py load $p > "$T/load_$p" 2>&1 ) & done
wait
[ -s "$T/types" ] && { cat "$T/types"; bad=1; }; [ -s "$T/compile" ] && { cat "$T/compile"; bad=1; }
tail -1 "$T/rules"; grep -q "^ALL RULES HOLD" "$T/rules" || { cat "$T/rules"; bad=1; }
for p in film run day detail; do echo "$p: $(tail -1 "$T/load_$p" | cut -d'|' -f1)"; grep -q "^most at once" "$T/load_$p" && [ "$(wc -l < "$T/load_$p")" = 1 ] || { cat "$T/load_$p"; bad=1; }; done
for n in $(grep -ohE '"(sim|band|glow|spark|glint|crack|flip|ring|star)_[a-z0-9_]+"' src/AuraKit/*.luau | tr -d '"' | sort -u); do grep -q "[\"']$n[\"']" ../move-kit/tools/sounds.py && continue; grep -q "	$n = " ../move-kit/src/MoveKit/PictureIds.luau || { echo "PICTURE NOT IN THE LIST: $n"; bad=1; }; done
[ $bad = 0 ] && echo "ALL CHECKS PASS (imitation of Roblox; Studio stays the judge)" || { echo "PROBLEMS"; exit 1; }
