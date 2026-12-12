#!/usr/bin/env bash
# fries1 sound effects from earshot (user rule: earshot for all SFX). Beds only where their source is on screen.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "a crowd of people cheering and clapping outdoors" --sound crowd/cheer -o sfx/cheer.wav
$E make "a small group of people laughing together" --sound laugh/crowd -o sfx/crowdlaugh.wav
$E make "a crowd gasping in surprise" -o sfx/gasp.wav
$E make "a drum roll" --sound roll/drum -o sfx/drumroll.wav
$E make "a refrigerator door opening" -o sfx/fridgeopen.wav
$E make "a refrigerator door closing shut" -o sfx/fridgeclose.wav
$E make "a refrigerator humming" --dur 8 -o sfx/fridgehum.wav
$E make "a body landing with a thud" -o sfx/thud.wav
$E make "a soft pop made with the lips" --sound pop/mouth -o sfx/coo.wav
$E make "bird wings flapping" -o sfx/flap.wav
$E make "a boomerang spinning past" --sound whoosh/spin -o sfx/unroll.wav
$E make "a fast whoosh" -o sfx/whoosh.wav
$E make "a fast swish" --sound swish/fast -o sfx/spin.wav
$E make "a short wet smack" --sound kiss/lips -o sfx/splat.wav
$E make "a person snoring" -o sfx/snore.wav
$E make "a crunchy bite into a french fry" --sound apple/bite -o sfx/crunch.wav
$E make "a cork pulled out of a bottle" --sound cork/bottle -o sfx/pop.wav
$E make "a block of ice cracking" --sound ice/crack -o sfx/frost.wav
$E make "clothing rustling as someone moves" --sound cloth/rustle -o sfx/cloth.wav
$E make "a footstep on stone pavement" --events 6 -o sfx/steps.wav
$E make "birds singing in a park" --sound forest/morning --dur 14 -o sfx/birds.wav
$E make "a dog barking happily" -o sfx/bark.wav
$E make "a vinyl record scratch" -o sfx/scratch.wav
$E make "a deep cartoon boing" -o sfx/boing.wav
$E make "a tired person sighing" --sound sigh/person -o sfx/sigh.wav
