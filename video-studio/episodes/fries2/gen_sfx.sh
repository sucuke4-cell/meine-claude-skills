#!/usr/bin/env bash
# fries2 sound effects from earshot (user rule: earshot for all SFX). The fries1 set is copied into sfx/ first; these are the new ones.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
[ -f sfx/cheer.wav ] || cp ../fries1/sfx/*.wav sfx/
$E make "sheets of paper flying and fluttering" -o sfx/papers.wav
$E make "a pencil scratching on paper" -o sfx/pencil.wav
$E make "a desk chair scraping on the floor" -o sfx/chair.wav
$E make "an ice cream truck bell jingle" -o sfx/truckbell.wav
$E make "a dentist drill whining" -o sfx/drill.wav
$E make "a small metal ring clinking" -o sfx/clink.wav
$E make "hot oil sizzling and bubbling" --dur 3 -o sfx/sizzle.wav
$E make "a splash into liquid" -o sfx/plop.wav
$E make "a crowd gasping" -o sfx/crowdgasp.wav
$E make "a wooden sign hammered into the ground" -o sfx/hammer.wav
$E make "a plastic button click" -o sfx/click.wav
$E make "old radio static" --dur 2 -o sfx/static.wav
$E make "crickets chirping at night" --dur 10 -o sfx/crickets.wav
$E make "a church bell ringing" -o sfx/bell.wav
$E make "a phone vibrating on a table" -o sfx/buzz.wav
