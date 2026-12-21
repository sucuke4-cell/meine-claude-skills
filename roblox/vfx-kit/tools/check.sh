#!/bin/bash
# Type-check + compile every VfxKit file against the Roblox API types. Usage: tools/check.sh <dir with luau-lsp, luau-compile, globalTypes.d.luau>
L="${1:-$LUAU_TOOLS}"; cd "$(dirname "$0")/.." && python3 tools/make_sourcemap.py >/dev/null
files=$(find src demos tools -name "*.luau" 2>/dev/null)
"$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" --sourcemap=sourcemap.json $files 2>&1 | grep -v "^\[INFO\]\|^\[WARN\]"
bad=0; for f in $files; do "$L/luau-compile" --binary "$f" >/dev/null 2>&1 || { echo "COMPILE FAIL $f"; bad=1; }; done
python3 tools/check_props.py "$L/globalTypes.d.luau" || bad=1
python3 tools/smoke/build_smoke.py >/dev/null && "$L/luau" out/smoke.luau | tail -1 | tee /dev/stderr | grep -q "ALL PASS" || bad=1
python3 tools/make_installer.py >/dev/null
echo "checked $(echo $files | wc -w) files"; exit $bad
