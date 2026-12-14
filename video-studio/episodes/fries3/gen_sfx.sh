#!/usr/bin/env bash
# fries3 sound effects from earshot (user rule: earshot for all SFX). The fries2 set is copied into sfx/ first; these are the new ones.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
[ -f sfx/cheer.wav ] || cp ../fries2/sfx/*.wav sfx/
$E make "a referee whistle blow" -o sfx/whistle.wav
$E make "a cash register ding" -o sfx/ding.wav
$E make "a metal trash can lid clanging" -o sfx/trashlid.wav
$E make "sneakers squeaking on a smooth floor" -o sfx/squeak.wav
$E make "a wooden sign cracking and ripping off" -o sfx/rip.wav
$E make "microphone feedback squeal, short" -o sfx/feedback.wav
$E make "a crowd applauding" --dur 4 -o sfx/applause.wav
$E make "children laughing" --dur 3 -o sfx/kidslaugh.wav
