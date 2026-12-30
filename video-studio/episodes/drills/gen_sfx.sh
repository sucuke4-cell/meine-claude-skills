#!/usr/bin/env bash
# sounds for the places (market, harbour, snow), all from earshot. They go next to the practice sounds
set -uo pipefail; cd "$(dirname "$0")/../practice1"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
g(){ $E make "$1" ${3:+--dur $3} -o "sfx/$2.wav" >"sfx/$2.log" 2>&1 || echo "FAIL $2: $(tail -1 sfx/$2.log)"; }
g "busy outdoor crowd murmur, many people talking" crowd 6 & g "calm sea waves at a wooden pier" waves 6 & g "seagulls calling" gull 3 & wait
g "a crowd cheering happily" cheer 3 & g step/snow snowstep & wait
g step/powder powder & g wind/open wind & g splash/big splash & wait
