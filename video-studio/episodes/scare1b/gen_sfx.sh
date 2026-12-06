#!/usr/bin/env bash
# scare1b sound effects from earshot (user 2026-12-06: "earshot überall"; MIT, designs learned from CC0/public-domain recordings).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "wind in the trees" --sound wind/trees --dur 95 -o sfx/wind.wav
$E make "crickets at night" --sound night/crickets --dur 95 -o sfx/crickets.wav
$E make "a wooden floor creak" --sound floor/creak -o sfx/creak.wav
$E make "a door creaking on its hinges" --sound door/creak -o sfx/door.wav
$E make "a footstep on a grass lawn" --sound step/lawn --events 8 -o sfx/steps.wav
$E make "a mechanical clock ticking" --sound clock/mechanical --events 4 -o sfx/tick.wav
$E make "a fingertip tapping a glass" --sound glass/tap -o sfx/tap1.wav
$E make "a fingertip tapping a glass" --sound glass/tap -o sfx/tap2.wav
$E make "a fingertip tapping a glass" --sound glass/tap -o sfx/tap3.wav
$E make "a small dry wooden tick" --sound tick/wood -o sfx/tapwatch.wav
$E make "a knife slicing through something" --sound knife/slice -o sfx/whittle.wav
$E make "clothing rustling as someone moves" --sound cloth/rustle -o sfx/cloth.wav
$E make "an arrow flying into a straw target" --sound arrow/hit -o sfx/straw.wav
$E make "an oak floor creaking underfoot" --sound floor/creak -o sfx/bed.wav
$E make "a person sighing, a long breath out" --sound sigh/person -o sfx/sigh.wav
$E make "a sharp gasp of surprise" --sound gasp/breath -o sfx/gasp.wav
$E make "a crow cawing" --sound crow/caw -o sfx/crow.wav
$E make "an owl hooting" --sound owl/hoot -o sfx/owl.wav
$E make "a match struck and lit" --sound match/light -o sfx/match.wav
$E make "a short hard blow of breath" --sound blow/puff -o sfx/puff.wav
$E make "a wide breathy whoosh of air" --sound whoosh/airy -o sfx/whoosh.wav
$E make "a dark drone" --sound drone/dark --dur 30 -o sfx/drone.wav
