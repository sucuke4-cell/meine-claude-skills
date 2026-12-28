#!/bin/bash
# Everything that can be checked without Roblox Studio: tools/check.sh <folder with luau, luau-lsp, luau-compile, globalTypes.d.luau>
# 1 types against the Roblox list  2 every file compiles  3 every scene: mistakes, played to the end, skipped, stopped  4 no advertising
L="${1:-$LUAU_TOOLS}"; cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1 LUAU="$L/luau"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export WORK="$T"; bad=0
python3 - "$T/map.json" <<'P'
import json, os, sys
R = os.getcwd(); mod = lambda n, p, k=None, c="ModuleScript": {"name": n, "className": c, "filePaths": [os.path.join(R, p)], **({"children": k} if k else {})}
fold = lambda n, k, c="Folder": {"name": n, "className": c, "children": k}; kit = lambda n, d: mod(n, d + "/init.luau", [mod(f[:-5], d + "/" + f) for f in sorted(os.listdir(d)) if f.endswith(".luau") and f != "init.luau"])
json.dump({"name": "Game", "className": "DataModel", "children": [fold("ReplicatedStorage", [kit("CutsceneStudio", "src/CutsceneStudio"), kit("SceneKit", "../scene-kit/src/SceneKit"), kit("MoveKit", "../move-kit/src/MoveKit")], "ReplicatedStorage"),
  fold("ServerScriptService", [mod("CutsceneServer", "src/Server/CutsceneServer.luau"), mod("Demo", "src/Server/Demo.server.luau", [mod("Set", "../move-kit/src/Place/Square.luau")], "Script")], "ServerScriptService")]}, open(sys.argv[1], "w"))
P
"$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" --sourcemap="$T/map.json" $(find src scenes -name "*.luau") > "$T/types" 2>&1 || bad=1
grep -v "^\[INFO\]\|^\[WARN\]" "$T/types"
for f in $(find src scenes -name "*.luau"); do "$L/luau-compile" --binary "$f" > /dev/null 2>&1 || { echo "DOES NOT COMPILE $f"; bad=1; }; done
for s in scenes/*.luau; do n=$(basename "$s" .luau); ( python3 tools/studio.py check "$n"; echo "code $?"; python3 tools/studio.py test "$n"; echo "code $?" ) > "$T/$n.txt" 2>&1 & done; wait
for s in scenes/*.luau; do n=$(basename "$s" .luau); grep -v "^code 0" "$T/$n.txt"; grep -q "^code 1" "$T/$n.txt" && bad=1; done
[ $bad = 0 ] && echo "ALL CHECKS PASS (imitation of Roblox; Studio stays the judge)" || { echo "PROBLEMS"; exit 1; }
