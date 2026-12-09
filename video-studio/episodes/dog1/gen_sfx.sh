#!/usr/bin/env bash
# dog1 sound effects from earshot (user 2026-12-06: "earshot überall"). Beds only where their source is on screen (ambience_check).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
# the school bell = tubular bells in make_audio.py (earshot made a bicycle bell)
$E make "a small group of people laughing together" --sound laugh/crowd -o sfx/kids.wav
$E make "a mechanical clock ticking" --sound clock/mechanical --events 6 -o sfx/tick.wav
$E make "knuckles knocking on hollow wood" --sound knock/hollow -o sfx/tap.wav
$E make "knuckles knocking on a wooden table" --sound knock/table -o sfx/tap2.wav
$E make "a duck quacking" --sound duck/quack -o sfx/duck.wav
$E make "birds singing in a forest" --sound forest/morning --dur 20 -o sfx/birds.wav
# dog panting = runpant pitched up + shortened in make_audio.py (earshot "dog panting" was a bark)
$E make "someone panting out of breath after running" --sound breath/pant -o sfx/runpant.wav
$E make "a footstep on a grass lawn" --sound step/lawn --events 8 -o sfx/steps.wav
$E make "hard shoes stepping on concrete, running" --sound step/concrete --events 10 -o sfx/run.wav
$E make "a paper bag crinkling" --dur 1.5 -o sfx/bag.wav
$E make "a crunchy bite into bread crust" --sound apple/bite -o sfx/crunch.wav
$E make "sticky tape pulled off a roll" --sound tape/roll -o sfx/tape.wav
$E make "a phone vibrating on a wooden floor" --sound phone/vibrate -o sfx/buzz.wav
$E make "a metal latch snapped shut" --sound lock/latch -o sfx/clip.wav
$E make "a car door slammed shut" --sound car_door/slam -o sfx/cardoor.wav
$E make "a door opening, its handle and latch" --sound door/opening -o sfx/dooropen.wav
$E make "a footstep in dry fallen leaves" --sound step/leaves --events 4 -o sfx/leafstep.wav
$E make "wind in the trees" --sound wind/trees --dur 12 -o sfx/wind.wav
$E make "a small shop door bell jingling" --sound bell/shop -o sfx/shopbell.wav
$E make "a person sighing" --sound sigh/person -o sfx/sigh.wav
$E make "clothing rustling as someone moves" --sound cloth/rustle -o sfx/cloth.wav
