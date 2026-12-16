#!/usr/bin/env bash
# baddays1 sound effects from earshot (user rule: earshot for all SFX). shopbell/birds/steps/run/cloth/sigh/dooropen/boing copied from dog1/memes1.
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p sfx; E=${EARSHOT:-$HOME/earshot-venv/bin/earshot}
$E make "a person falling into a stone fountain, big water splash" -o sfx/splash.wav
$E make "a fountain trickling water" --dur 5 -o sfx/fountain.wav
$E make "light rain falling on a small area, gentle drizzle" --dur 5 -o sfx/drizzle.wav
$E make "a soft magical poof appearing" -o sfx/poof.wav
$E make "someone sniffing deeply, a long sniff" -o sfx/sniff.wav
$E make "a whoosh being sucked into a glass jar, cork pop" -o sfx/suck.wav
$E make "a few metal coins clinking on a wooden counter" -o sfx/coins.wav
$E make "a lid closing on a glass jar" -o sfx/jarlid.wav
$E make "pancakes sizzling in a frying pan" --dur 4 -o sfx/sizzle.wav
$E make "a person stepping on a small plastic toy, short pained yelp" -o sfx/lego.wav
$E make "a cash register cha-ching" -o sfx/cashreg.wav
$E make "a paper envelope being opened" -o sfx/envelope.wav
$E make "distant thunder rumble, soft" -o sfx/thunder.wav
$E make "a ceramic piggy bank smashing, coins scattering on the floor" -o sfx/piggy.wav
$E make "many coins slammed on a wooden counter" -o sfx/coinslam.wav
$E make "a dusty glass jar sliding on a wooden shelf" -o sfx/jarslide.wav
$E make "a deep low reveal tone, cinematic" -o sfx/reveal.wav
$E make "a glass jar cork popping open" -o sfx/pop.wav
$E make "a kitchen clock ticking" --dur 4 -o sfx/tick.wav
$E make "a party blower toot, deflated and sad" -o sfx/sadhorn.wav
