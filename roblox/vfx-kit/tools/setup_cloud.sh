#!/bin/bash
# Gets everything a fresh cloud session needs to build effects. Usage: bash tools/setup_cloud.sh <work folder>   (about 30 s, safe to run again)
# Result: <work>/luau (checker, compiler, runner, Roblox types), <work>/bvh (recordings of people), <work>/tex (all pictures for the preview), <work>/b (moves, written by bodies*.py)
W="${1:?work folder missing}"; cd "$(dirname "$0")/.." || exit 1; mkdir -p "$W/luau" "$W/bvh" "$W/tex" "$W/b"; ok=0
get() { [ -s "$2" ] || curl -sfL -m 90 --retry 3 -o "$2" "$1" || { rm -f "$2"; echo "MISSING $1"; return 1; }; }
{ get https://github.com/JohnnyMorganz/luau-lsp/releases/latest/download/luau-lsp-linux-x86_64.zip "$W/luau/lsp.zip" && unzip -oq "$W/luau/lsp.zip" -d "$W/luau"; } &
{ get https://github.com/luau-lang/luau/releases/latest/download/luau-ubuntu.zip "$W/luau/luau.zip" && unzip -oq "$W/luau/luau.zip" -d "$W/luau"; } &
get https://luau-lsp.pages.dev/type-definitions/globalTypes.None.d.luau "$W/luau/globalTypes.d.luau" &
for r in ${BVH:-09_01}; do s=$(printf %03d $((10#${r%_*}))); get "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$s/$r.bvh" "$W/bvh/$r.bvh" & done
{ cp -u textures/*.png "$W/tex/"; python3 tools/cine/cine_textures.py "$W/tex" >/dev/null 2>&1; python3 tools/preview/cards_ideas.py "$W/tex" >/dev/null 2>&1; } &
wait; chmod +x "$W"/luau/luau* 2>/dev/null
for f in luau/luau luau/luau-compile luau/luau-lsp luau/globalTypes.d.luau; do [ -s "$W/$f" ] || { echo "MISSING $f"; ok=1; }; done
echo "$(ls "$W/tex" | wc -l) pictures, $(ls "$W/bvh" | wc -l) recordings, luau tools: $([ $ok = 0 ] && echo ready || echo NOT COMPLETE)"; exit $ok
