#!/usr/bin/env bash
# phone1 sounds, all from earshot (user rule)
set -uo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
g(){ $E make "$1" ${3:+--dur $3} -o "sfx/$2.wav" >"sfx/$2.log" 2>&1 || echo "FAIL $2"; }
g "an old rotary telephone bell ringing" ring 2 & g "steady rain on a cobblestone street" rain 6 & g "a telephone handset picked up from its cradle, click" pickup & g "a telephone handset hung up, click" hangup & wait
g "running footsteps on wet stone, splashing" run 2 & g "a splash in a puddle" splash & g "a quick fabric grab, cloth jerk" cloth & g "a river rushing strongly" river 7 & wait
g "a bicycle bell rung with the thumb" bell & g "an angle grinder cutting metal" grind 6 & g "a metal hook clank on a steel wire" clank & g "fast air whoosh passing by" whoosh & g "a rope creaking under heavy load" creak 2 & g "a deep low cinematic boom hit" boom 3 & g "a heavy whoosh with a low thump underneath" jump & g "a metal latch snapped shut" latch & g "a paper page turned" paper & wait
g "a heavy wooden sign crashing onto stone, wood breaking" crash & g "a wooden drawer sliding" cart & g "a wooden plank snapping, loud crack" crack & g "wooden planks falling into water, big splash" bigsplash & wait
g "a ghostly shimmering glitch flicker" flick & g "a whip swung through the air" snap & g "a body landing hard on stone" land & g "a clock tick" tick & wait
g "a soft magical sparkle chime" sparkle & g "crickets at night, calm" crickets 6 & g "running footsteps on wood" woodrun 2 & g "someone landing a jump on grass" grass & wait
