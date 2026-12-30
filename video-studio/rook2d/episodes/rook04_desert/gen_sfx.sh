#!/usr/bin/env bash
# Rook 04 (desert ghost town) sound effects from earshot (MIT; designs learned from CC0/public-domain recordings).
# sfx/ is gitignored and rebuilt from this script. Run: bash gen_sfx.sh
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "dry desert wind over open ground" --sound wind/open --dur 60 -o sfx/wind.wav
$E make "a howling sand storm gale" --sound wind/gale --dur 40 -o sfx/gale.wav
$E make "crickets at night" --sound night/crickets --dur 60 -o sfx/crickets.wav
$E make "a small crackling camp fire" --sound fire/camp --dur 30 -o sfx/fire.wav
$E make "footsteps on gravel" --sound step/gravel --events 8 -o sfx/steps.wav
$E make "a rattlesnake rattling" --sound snake/rattle --dur 3 -o sfx/rattle.wav
$E make "a single church bell" --sound note/church_bell -o sfx/bell.wav
$E make "a cat meowing" --sound cat/meow -o sfx/meow.wav
$E make "a cat meowing" --sound cat/meow -o sfx/meow2.wav
$E make "a cat hissing" --sound cat/hiss -o sfx/hiss.wav
$E make "a cat purring" --sound cat/purr --dur 8 -o sfx/purr.wav
$E make "an old car engine trying to start" --sound car_engine/start -o sfx/engine.wav
$E make "a helicopter rotor" --sound helicopter/rotor --dur 20 -o sfx/heli.wav
$E make "a small plane flying past" --sound pass/flyby -o sfx/plane.wav
$E make "water poured into a metal cup" --sound water/pour -o sfx/pour.wav
$E make "a stone dropping into deep water" --sound water/plop -o sfx/plop.wav
$E make "a pot of water boiling" --sound pot/boil --dur 8 -o sfx/boil.wav
$E make "a match struck and lit" --sound match/strike -o sfx/match.wav
$E make "a knife cutting" --sound knife/slice -o sfx/knife.wav
$E make "dry twigs snapping" --sound twigs/snap -o sfx/twigs.wav
$E make "a rope and chain rattling in a well" --sound chain/rattle -o sfx/chain.wav
$E make "an old wooden door creaking" --sound door/creak -o sfx/door.wav
$E make "clothing rustling as someone moves" --sound cloth/rustle -o sfx/cloth.wav
$E make "tired heavy breathing" --sound breath/pant -o sfx/pant.wav
$E make "a person sighing" --sound sigh/person -o sfx/sigh.wav
$E make "a paper page turning" --sound paper/page -o sfx/page.wav
$E make "a pencil writing" --sound pencil/write -o sfx/pencil.wav
$E make "a deep rumble of the ground" --sound rumble/quake --dur 6 -o sfx/rumble.wav
$E make "a crow cawing" --sound crow/caw -o sfx/crow.wav
$E make "an owl hooting" --sound owl/hoot -o sfx/owl.wav
$E make "a wide breathy whoosh of air" --sound whoosh/airy -o sfx/whoosh.wav
$E make "a dark drone" --sound drone/dark --dur 30 -o sfx/drone.wav
