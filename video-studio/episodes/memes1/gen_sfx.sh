#!/usr/bin/env bash
# memes1 sound effects from earshot (user rule: earshot for all SFX). fries3 set copied into sfx/ first; these are new.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
[ -f sfx/cheer.wav ] || cp ../fries3/sfx/*.wav sfx/
$E make "fire crackling in a small cafe" --dur 4 -o sfx/fire.wav
$E make "a fire extinguisher spraying foam, short burst" -o sfx/extinguisher.wav
$E make "a head bonking into a metal lamp post" -o sfx/bonk.wav
$E make "a deep cinematic bass boom hit" -o sfx/boom.wav
$E make "a sad trombone wah wah wah" -o sfx/trombone.wav
$E make "phone camera shutter clicks, several phones" -o sfx/shutter.wav
$E make "a party horn blow" -o sfx/horn.wav
$E make "a toaster popping" -o sfx/toaster.wav
$E make "a cardboard sign flopping down" -o sfx/flop.wav
$E make "a slow motion deep whoosh" -o sfx/slowmo.wav
$E make "a magical rising chime sparkle" -o sfx/chime.wav
$E make "a parade marching band drum, distant" --dur 4 -o sfx/parade.wav
