#!/bin/bash
# Type-check + compile every VfxKit file against the Roblox API types. Usage: tools/check.sh <dir with luau-lsp, luau-compile, luau, globalTypes.d.luau>
# Works on Linux and in Git Bash on Windows. A tool that is missing or blocked (e.g. by Windows Smart App Control) is
# reported as SKIPPED: that part was NOT checked, and the last line says INCOMPLETE. Exit 0 = everything ran and passed,
# 1 = problems found, 2 = no problems found, but parts were skipped.
L="${1:-$LUAU_TOOLS}"; cd "$(dirname "$0")/.." || exit 1
export PYTHONUTF8=1
bad=0; skipped=""
starts() { "$L/$1" --help >/dev/null 2>&1; local c=$?; [ $c -ne 126 ] && [ $c -ne 127 ]; }
python3 tools/make_sourcemap.py >/dev/null || bad=1
files=$(find src demos tools -name "*.luau" 2>/dev/null)
if starts luau-lsp; then
	out=$("$L/luau-lsp" analyze --definitions=@roblox="$L/globalTypes.d.luau" --sourcemap=sourcemap.json $files 2>&1); code=$?
	echo "$out" | grep -v "^\[INFO\]\|^\[WARN\]"; [ $code -eq 0 ] || bad=1
else skipped="$skipped type-check(luau-lsp)"; fi
if starts luau-compile; then
	for f in $files; do "$L/luau-compile" --binary "$f" >/dev/null 2>&1 || { echo "COMPILE FAIL $f"; bad=1; }; done
else skipped="$skipped compile(luau-compile)"; fi
python3 tools/check_props.py "$L/globalTypes.d.luau" || bad=1
if starts luau; then
	python3 tools/smoke/build_smoke.py >/dev/null && "$L/luau" out/smoke.luau | tee /dev/stderr | tail -1 | grep -q "ALL PASS" || bad=1
else skipped="$skipped smoke-test(luau)"; fi
python3 tools/make_installer.py >/dev/null || bad=1
n=$(echo $files | wc -w)
if [ $bad -ne 0 ]; then echo "PROBLEMS found ($n files)${skipped:+, SKIPPED:$skipped}"; exit 1; fi
if [ -n "$skipped" ]; then echo "INCOMPLETE: no problems in the parts that ran ($n files), SKIPPED:$skipped"; exit 2; fi
echo "ALL CHECKS PASS ($n files)"
