# Anime sounds: how the sound people build them, with numbers (2026-12-29)
From three research reports (Japanese interviews with sound staff, tutorials, 81 free reference sounds measured against 101 of ours). **(S)** = said by a professional or measured, **(E)** = our own start value. Reports with links: private vault `Wissen/Anime-Recherche/`. Code: `video-studio/shared/sfx_anime.py` (recipes) and `sfx_synth.py` (parts). The user found our first library "ehrlich nicht gut"; this file says why.

## Why the first library was weak
| | references | ours (old) |
|---|---|---|
| brightness at the loudest moment | 2250 Hz | 470 Hz |
| swells for | 99 ms | 25 ms |
| dies away for | 670 ms | 340 ms |
| length | 2.0 s | 0.8 s |
We cut the top off everything to avoid hiss, gave every sound the same loudness, had almost no synth and stacked five layers on one instant. "The checker recognises it" was our goal; that rewards ordinary sounds.

## Ten rules
1. **A tick first (S):** 2 to 5 ms, metal-like, 3 to 9 kHz, whatever is hit. "DOON" becomes "ka-DOON". Never low-pass anything shorter than 30 ms. Limit hiss by its LENGTH, not by a filter.
2. **Loud for under .1 s, then a big drop, then a long quiet tail (S).** Louder booms are only noise.
3. **At most two sounds are heard at once (S).** Give layers jobs in TIME: way in, tick, body, tail.
4. **Steps in loudness:** light < normal < heavy < last blow, 2 to 5 dB apart (E); quiet scenes about 20 dB under fights (S).
5. **Real silence before the big blow (S),** 60 to 120 ms (E). Mute after the room, otherwise the room fills the hole (measured: -81 dB).
6. **Recording = material, synth = what recordings cannot do:** tick, falling body, resonant sweep, steel and glass, pulse.
7. **Tone inside a hit stays in the shadow.** A clear falling sine sounds like a toy laser: noise leads, tone 8 to 15 dB under it.
8. **Pulse instead of glide** for charges (5 to 19 per second, ever faster): no siren.
9. **Only one layer under 120 Hz (measured):** two deep tones 6 to 8 ms apart cancel. Drive it, so a phone hears the harmonics (+19 dB behind a phone filter).
10. **Leave out:** the crowd is silent, of three quick shots only one is loud (S). Everything that glows is in one key (house rule: A minor pentatonic).

## What each sound looks like (measured in the references)
- **Slash:** a hit whose pitch dips and comes back within an octave in 80 to 150 ms (S), mostly hiss above 5 kHz, swells 35 to 75 ms. With a tick in front it is heard as a whip: no tick on an empty swing.
- **Big cut:** two bursts about 115 ms apart at 1.5 to 6 kHz. **Clash:** tick, 25 crooked partials, tone that jumps up ("chiin"), tail 1.5 s.
- **Draw:** scrape that gets brighter for .3 s, then 30 crooked partials above 4 kHz + hiss. Five clean partials = bicycle bell.
- **Punch:** tick, crack 45 ms, noise 1.5 to 5 kHz for .3 s, short body, gated room cut after .16 s.
- **Explosion, small:** quiet tick (-15 dB), dark blast from 1.1 kHz down, short body, licking flame. Loud for .3 s, then gone.
- **Explosion, big:** six steps on the clock of the picture, see `vfx-meister/references/anime-explosionen.md`; recipes `sfx_lib/blasts.py`. Several bursts (a 4 to 5 dB dip of 90 ms before each), loud for 2 s and more, low-pass AFTER the hard clip, chest band 150 to 215 Hz for phones, one sub only. "Loud for under .1 s" does not hold here.
- **Fire burst:** a dark roar that swells .1 s, almost nothing above 800 Hz. Not a shot.
- **Charge:** buzzing chord, pulse 5 > 19/s, falling noise sweep on every pulse, silence, release.
- **Aura:** ignition, then inner pulse 10/s with slow breath 1.25/s (heartbeat, "like a train", S), one flare, end. Only 5 to 10 % under 120 Hz.
- **Beam:** tone falls from 5 kHz to 300 Hz in half a second, then broad noise with a comb; the tone must leave, else it is a synth note.
- **Lightning:** tick, buzz whose filter jumps every 7 ms with random gaps, low angry hum (61 Hz saw, pulse 27/s), thunder last and quieter.
- **Flash step:** swell cut dead, hole 40 ms, zip, echo in four clear steps (each .42 of the one before).
- **Glint:** starts 16 % low for 18 ms only (more = "boing"), 12 shimmers a second, hiss above 7 kHz, quiet. **Menace:** 4 pushes a second, driven so 150 to 600 Hz carries it.
- **Magic circle:** quick upward chirps ever closer, climbing the scale, lock with a chord.

## Way of working
`sfx_library.py list | build <lib> <out> [names or groups] | luau` (177 sounds, `sfx_lib/`). Then: picture of old, new and reference side by side; share of values inside the range of the references (first round 105 > 149 of 169, 13 sounds); the listening model for wrong names. Old against new to the user **both equally loud**, because the louder one always wins.

## Faults found while rebuilding all 177, and the cure
| heard or seen | cause | cure |
|---|---|---|
| every hit feels the same | same falling body in every recipe | body and sub 3 to 5 dB down, the material leads |
| water = "music" | synthetic bubbles are small sine tones | bubbles 20 dB under the recording, recording near normal speed |
| freeze, stab, critical hit = "clang, ding" | steel partials lead | 7 to 9 dB down, crack leads |
| shield = "frog" | rising low recording + saw chord | take one of the two out |
| bow = "cow" | slowly rising tone with vibrato | creak from single noise grains, no tone |
| growl = "machine gun" | pulse 23 to 24 per second, too deep | 41 pulses per second, depth .2 |
| spit = "whip" | noise that jumps in at 7 kHz | start at 3.4 kHz, 10 ms attack |
| loop = "static" | white noise at 3.6 kHz leads | fire rumble leads, noise 10 dB down |
| fire = "rain" | crackle without a flame | flame rumble leads, few dark pops (still not named "fire" by the model) |
| sound starts again in the middle | shimmer tail was tiled | tail padded with silence |
| layer stops like cut with scissors | recording ends inside the layer | .25 s fade on every material |

**Two hits closer than .15 s:** search the steepest rise only within 60 ms around the expected second. A wider window finds the first hit and reports the second as "0.1 s early". This happened twice with the cube aura.

References of other sites are only measured: their licences forbid passing them on, so never into a repo or a game.
