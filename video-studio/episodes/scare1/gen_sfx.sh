#!/usr/bin/env bash
# scare1 sound effects from earshot (user 2026-12-06: "earshot überall"). earshot (MIT) renders new takes of designs learned from
# public-domain/CC0 recordings — free for TikTok/YouTube. Install: pip install "earshot @ git+https://github.com/Leonxlnx/earshot"
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "a crow cawing" --sound crow/caw -o sfx/crow1.wav
$E make "a crow cawing" --sound crow/caw -o sfx/crow2.wav
$E make "wind in the trees" --sound wind/trees --dur 60 -o sfx/wind.wav
$E make "crickets at night" --sound night/crickets --dur 60 -o sfx/crickets.wav
$E make "a heartbeat" --sound heart/beat --dur 10 -o sfx/heart.wav
$E make "a clock ticking" --sound clock/mechanical --events 6 -o sfx/clock.wav
$E make "footsteps running in dry leaves" --sound step/leaves --events 10 -o sfx/run.wav
$E make "a slow walk in dry grass" --sound step/grass --events 6 -o sfx/walk.wav
$E make "a wooden floor creak" --sound floor/creak -o sfx/creak.wav
$E make "an owl hooting" --sound owl/hoot -o sfx/owl.wav
$E make "heavy breathing" --sound breath/pant -o sfx/breath.wav
$E make "a dark drone" --sound drone/dark --dur 30 -o sfx/drone.wav
$E make "a deep rumble hit" --sound cut_hit/rumble -o sfx/boom.wav
$E make "a door falling shut" --sound door/shut -o sfx/door.wav
$E make "a flashlight switch click" -o sfx/click.wav
$E make "wings flapping, a bird flying off" -o sfx/wings.wav
