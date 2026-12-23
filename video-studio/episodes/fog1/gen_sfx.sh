#!/usr/bin/env bash
# fog1 sounds, all from earshot (user rule)
set -uo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
g(){ $E make "$1" ${3:+--dur $3} -o "sfx/$2.wav" >"sfx/$2.log" 2>&1 || echo "FAIL $2"; }
g "a soft low wind breathing slowly" fogair 6 & g "a large slow deep whoosh, air pressure rolling in" roll 4 & g "crickets at night, calm" crickets 6 & g "a light switch click" click & wait
g "a tin can tapped with a fingernail" tin & g "a thin string pulled tight, twang" twang & g "footsteps on cobblestone, single step" step & g "a deep low cinematic boom hit" boom 3 & wait
g "morning birds singing softly" birds 5 & g "a wooden creak, old tree" creak 2 & g "cloth rustle, blanket" cloth & g "a soft magical sparkle chime" sparkle & g "footsteps on grass" grass 2 & wait
g "paper letter rustle, thin envelope" paper & g "a deep fast whoosh burst of air" burst 2 & g "a magical bright shimmer rising" shimmer 3 & wait
