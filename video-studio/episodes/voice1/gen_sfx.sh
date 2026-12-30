#!/usr/bin/env bash
# voice1 sound effects from earshot (free, offline)
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
g() { [ -s "sfx/$1.wav" ] || "$E" make "$2" --sound "$3" ${4:-} ${5:-} -o "sfx/$1.wav" >/dev/null; }
g handle "a door handle and latch rattled" lock/latch; g knock "a knuckle knocking on a light door" door/knock; g knock2 "a knuckle knocking on hollow wood" knock/hollow
g opening "a door opening, its handle and latch" door/opening; g shut "an apartment door closing" door/shut; g creak "a door creaking on its hinges" door/creak; g cupboard "a wooden cupboard door closing" cupboard/shut
g key "a key turned in a door lock" lock/key; g chain "a metal chain rattled" chain/rattle; g cloth "clothing rustling as someone moves" cloth/rustle; g floor "an oak floor creaking underfoot" floor/creak
g clock "a mechanical clock ticking, tick tock (loop)" clock/ticktock; g buzz "a phone vibrating on a table" phone/vibrate; g car "a vehicle driving past" pass/car; g slam "a car door slammed shut" car_door/slam; g wet "a hard shoe stepping on concrete" step/concrete; g gasp "a sharp gasp of surprise" gasp/breath; g thunder "distant thunder rumbling" thunder/distant; g drone "a dark drone" drone/dark --dur 12
[ -s sfx/rain.wav ] || python3 ../../shared/rain_synth.py sfx/rain.wav --len 20 --intensity .8 --window .25 --puddle .7 --drips .4 --seed 13
