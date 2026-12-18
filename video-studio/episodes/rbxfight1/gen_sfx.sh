#!/usr/bin/env bash
# rbxfight1 sound effects from earshot (user rule: earshot for all SFX; ambience only when its source is in the picture → torches).
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
m() { [ -f "sfx/$1.wav" ] || $E make "$2" ${3:-} -o "sfx/$1.wav"; }
m dash "a fast sneaker step dash on a stone floor, quick scuff" "--dur 1"
m whoosh "a fast punch swinging through the air, short whoosh" "--dur 1"
m whoosh_big "a heavy martial arts kick swinging through the air, deep whoosh" "--dur 1"
m block "a punch blocked by forearms, dull thud with cloth slap" "--dur 1"
m punch "a hard punch hitting a body, cinematic impact" "--dur 1"
m kick_hit "a powerful kick hitting a body, heavy cinematic hit" "--dur 1"
m body_land "a body falling and sliding on a stone floor" "--dur 2"
m uppercut "a huge uppercut punch impact with a bass boom" "--dur 2"
m jump "a strong jump off a stone floor with cloth flutter" "--dur 1"
m slam "a body slammed into a stone floor, huge ground impact with rumble and debris" "--dur 3"
m land "a light landing on a stone floor, feet touching down" "--dur 1"
m fire "torches burning at night, crackling fire, steady" "--dur 16"
