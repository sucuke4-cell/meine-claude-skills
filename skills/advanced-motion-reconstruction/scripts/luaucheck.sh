#!/bin/bash
# checks every .lua file with Roblox' own Luau tools (github.com/luau-lang/luau, luau-ubuntu.zip). luaucheck.sh folder_with_luau_tools files...
# syntax + types only, no Studio test. Unknown Roblox globals (game, Enum, ...) are expected and hidden.
L=$1; shift; r=0
for f in "$@"; do e=$( { "$L/luau-compile" --null "$f"; "$L/luau-analyze" "$f"; } 2>&1 | grep -v "^Compiled\|Unknown global\|Unknown type\|Unknown require" ); if [ -n "$e" ]; then echo "PROBLEM $f"; echo "$e"; r=1; else echo "ok $f"; fi; done; exit $r
