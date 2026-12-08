#!/usr/bin/env bash
# lights1 sound effects from earshot (user 2026-12-06: "earshot überall"). Beds only where their source is on screen (ambience_check).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "crickets at night" --sound night/crickets --dur 20 -o sfx/crickets.wav
$E make "a light switch on a wall flipped" --sound switch/wall -o sfx/switch.wav
$E make "a light switch on a wall flipped" --sound switch/wall -o sfx/switch2.wav
$E make "a screwdriver turning a screw into wood, squeaks and turns" --sound screwdriver/screw -o sfx/screw.wav
$E make "a glass light bulb bursting" --sound bulb/burst -o sfx/bulbburst.wav
$E make "sticky tape pulled off a roll" --sound tape/roll -o sfx/tape.wav
$E make "water poured into a mug" --sound drink/pour -o sfx/pour.wav
$E make "a footstep on an old wooden floor" --sound step/floorboard --events 8 -o sfx/stairs.wav
$E make "a footstep on a grass lawn" --sound step/lawn --events 10 -o sfx/lawn.wav
$E make "hard shoes stepping on concrete" --sound step/concrete --events 6 -o sfx/walk.wav
$E make "a door opening, its handle and latch" --sound door/opening -o sfx/dooropen.wav
$E make "an apartment door closing" --sound door/shut -o sfx/doorshut.wav
$E make "an oak floor creaking underfoot" --sound floor/creak -o sfx/creak.wav
$E make "clothing rustling as someone moves" --sound cloth/rustle -o sfx/cloth.wav
$E make "a sharp gasp of surprise" --sound gasp/breath -o sfx/gasp.wav
$E make "an owl hooting at night" --sound owl/hoot -o sfx/owl.wav
$E make "a dog barking far away" --sound dog/bark -o sfx/dog.wav
$E make "a heart beating up close" --sound heart/beat -o sfx/heart.wav
$E make "a dark drone" --sound drone/dark --dur 12 -o sfx/drone.wav
$E make "a wide breathy whoosh of air" --sound whoosh/airy -o sfx/whoosh.wav
python3 ../../shared/rain_synth.py sfx/rain.wav --len 14 --intensity 0.8 --window 0.2 --puddle 0.8 --drips 0.4 --seed 13
