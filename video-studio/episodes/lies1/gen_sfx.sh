#!/usr/bin/env bash
# lies1 sound effects from earshot (user rule: earshot for all SFX). steps/birds/reveal/run/cloth/dooropen/sigh copied from baddays1.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "a magical shimmering glow chime, sparkle" -o sfx/glow.wav
$E make "a single footstep on stone with a soft magic hum" -o sfx/glowstep.wav
$E make "a large bronze church bell ringing once, long ring out" --dur 4 -o sfx/bell.wav
$E make "a bronze bell rung softly in a small wooden room" --dur 3 -o sfx/bellsoft.wav
$E make "pencil scribbling on paper in a notebook" -o sfx/scribble.wav
$E make "a notebook snapping shut" -o sfx/snap.wav
$E make "footsteps going up creaky wooden stairs" --dur 3 -o sfx/stairs.wav
$E make "a quiet electric hum of a metal machine box" --dur 3 -o sfx/hum.wav
$E make "an old wooden shed door creaking open slowly" -o sfx/creak.wav
$E make "small flakes of rust crumbling between fingers" -o sfx/rust.wav
$E make "a soft cloth polishing metal" --dur 3 -o sfx/polish.wav
$E make "a metal badge clinking in a hand" -o sfx/badge.wav
$E make "a low tense cinematic drone" --dur 6 -o sfx/drone.wav
$E make "a camera flash whoosh, quick memory flashback" -o sfx/flash.wav
$E make "a quiet evening with crickets" --dur 5 -o sfx/crickets.wav
$E make "a small town square murmur, a few people talking" --dur 5 -o sfx/murmur.wav
