#!/usr/bin/env bash
# practice1 sounds, all from earshot (user rule)
set -uo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
g(){ $E make "$1" ${3:+--dur $3} -o "sfx/$2.wav" >"sfx/$2.log" 2>&1 || echo "FAIL $2"; }
g "a boot stomping on cobblestone, heavy" stomp & g "a fast sharp whoosh of a swinging arm" swing 1 & g "a deep slow whoosh, air pressure" slow 2 & wait
g "a heavy punch hit, body impact" punch 1 & g "a deep low cinematic boom hit" boom 3 & g "wooden crates smashing, wood breaking apart" crash 3 & wait
g "small wooden pieces falling on stone" bits 2 & g "cloth rustle, jacket" cloth 1 & g "a soft magical sparkle chime" sparkle 2 & wait
g "a small wood oven fire crackling quietly" oven 6; g "a big flame bursting up, fire whoosh" fire 2; g "a deep rising rumble, power building up" rise 3; g "a kitchen spoon stirring in a ceramic bowl" stir 2
