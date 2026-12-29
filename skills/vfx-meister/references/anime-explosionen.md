# Explosions: how anime builds them, picture and sound on top of each other (2026-12-29)
From five reports: 13 Fire Force explosions and 14 clips of other anime measured frame by frame, 110 explosion sounds measured, Roblox limits. Full reports with every link: private vault `Wissen/Anime-Recherche/Explosionen/`. 24 pictures a second, 1 f = 42 ms, %H = share of the picture height. **(M)** measured, **(P)** said by a professional, **(E)** our start value. Built from it: `roblox/vfx-kit/src/VfxKit/Blast.luau` (small, fire, giant), pictures `tools/blast3d.py`, sounds `video-studio/shared/sfx_lib/blasts.py`. Not tried in Studio, not on a phone.

## Which look (user, 2026-12-29: "das mit unseren eigenen vfx ... realismus passt nicht ins game, nur bei bestimmten games")
**Default for explosions = our own style** (`BlastOwn.luau`), but it is not a template for other effects (user, 2026-12-29: any effect may be a reference, master every kind). The photo-like version (`ctx.look = "real"`) only when the game itself looks realistic. Everything below (clock, layers, sounds, silence, dust, dark twin) holds for both looks; only the drawing changes.
- **Form from the simulation, look redrawn.** `nova_textures.py` takes the simulated sheets, irons out small detail (median, blur), pulls the rim into bent pointed tongues and cuts it into three clear tones. Drawn from nothing it looked like torn paper and plastic balls. The movement stays real, the look is ours.
- **Three sheets of the same pictures:** ink (whole cloud, dark, normal blending) < body (where it burns, the colour) < core (hot heart, nearly white). Same Size, Rotation, Lifetime, emitted in the same step, only ZOffset differs. One set of white pictures gives every element.
- **Colour must come early:** body is the main colour after 7 % of its life, core leaves white after 10 %, otherwise the big one is one white blob for 0.3 s.
- **Tones need soft steps** (width about .17 to .19 for ink and smoke, .07 for the fire). Hard steps look like a flat comic.
- **Around it:** spiky hit star with dark twin, ring of teeth, thin spiked shell ring, floor ring, glowing cracks that cool, slabs that tip up (every third one big, the others small, turned and uneven; a regular circle looks like a flower pot), stones made of two blocks turned inside each other.
- **No glass dome** in front of the fire: it hid the fire completely.

## Eight rules
1. **It starts big (M).** The first coloured drawing already has 30 to 67 % of the final size, the width is ready after 2 to 3 f, only the height creeps on. Growing evenly from a dot is the most common mistake.
2. **The bright part is the clock (M).** Bright area inside the blast: 80 % > under 30 %. Close and small in 10 f, robot size in 22 f, castle size in 95 f. How fast it falls tells the viewer how big it is. Weak explosions stay at 91 % for 30 f.
3. **Fire dies inside its own smoke (M).** Yellow goes straight to brown: the outside turns to soot first, fire stays in the folds. Never fade a glowing picture out.
4. **A second burst from another place (M)** at f+8 to f+20. Without it, it is a puff. Chains: gaps get shorter (15, 9, 8 f), the last one is the biggest.
5. **Dark makes bright.** Dark smoke behind the fire from the start and larger than it, dark stones in front of the brightest spot, figure in front stays dark and clean.
6. **Size = many small lobes and slowness, not a bigger picture (M).** Lobe against width: small 30 % (3 to 5 lobes), castle 13 to 24 %, giant 7 to 8 %. Length = 1.6 s x root(size / 8 m) (E, checked roughly on two clips). Flash, black frame and number of tones do NOT grow with it.
7. **Silence before the big one (M).** 12 to 24 f of nothing, or light that shrinks (60 > 38 > 16 %H in 3 f) while the scene goes dark. Picture and sound are both empty.
8. **It belongs to the place (M).** The street changes colour for 5 to 24 f, the foot is hidden by dust or things in front, smoke takes the tint of the sky.

## What turned out NOT to be a rule
| We believed | Measured |
|---|---|
| there is always a white frame | only 5 of 13 Fire Force blasts; others start black, with a dust veil or a white dot. If white: 1 f, once 2 |
| white, then black twin | four modern clips: one black or dimmed frame BEFORE the coloured fire |
| big = shake | far and giant blasts have none. Near: up and down, new place every frame, halves every 4 to 10 f |
| shake ends after 8 to 12 f | the strong part, yes; a rest of .3 to 1 %H often runs to the cut |
| shift every layer by 1 f | not in explosions: fire, smoke and stones change on the same drawing. Drawings on 2s, only the shake on 1s |
| orange is the main colour | cream, yellow and brown lead; orange is the thin rim (4 to 12 %) |
| dust may glow | no tone of dust is brighter than 60 % grey, no glow at all |

## Colours
Fire Force: core `#FEFFDF` (often missing), yellow `#F9D90A`, orange `#F28A0C`, red-orange `#C43608`, deep red `#6E150B`; glow orange-brown, never white. Soot two tones plus edge, tinted by the place. Dust `#756249 #695841 #524839 #3F3528`.

## The six steps, picture and sound on the same clock
| Step | Picture | Sound |
|---|---|---|
| 0 only giant | light shrinks to a point .42 s, dark, still .18 s | swell that is cut dead, real silence |
| 1 flash, 0 ms | soft glow + rays, 2 f, real light on the street | tick, 5 ms, QUIET (-13 to -16 dB) |
| 2 fire, 30 ms | one sheet, fire > soot, already half its size | dark noise (starts at 1.2 kHz, falls) + one tone 240 > 120 > 60 > 48 Hz, driven hard + flame that swells for .1 s |
| 3 next bursts, 240 / 460 ms | same picture family, other sheet, smaller, off centre | everything 4 to 5 dB down for 90 ms, then a darker blast from that side |
| 4 smoke, 60 ms | behind the fire, wider than it, stays longest | roll under 430 Hz, rough 13 times a second |
| 5 matter, 30 ms / 240 ms | stones, thrown earth, sparks: fast, speed halves every 6 f, then they hang | falling pieces 1 to 5 kHz, -15 dB |
| 6 pressure, 0 ms | thin floor ring, first picture already 35 %H; dust pushed out that slows down | ONE sub under 100 Hz + chest band 150 to 215 Hz (this one is what a phone plays) |

## Sizes in our kit
| | small (hit) | fire (about 8 m) | giant |
|---|---|---|---|
| life | 1.3 s | 3.6 s | 7 s, first .6 s is the wait |
| fires (half side, start) | 3.9 at .02 | 11.5 at .03, 8 at .24, 6.6 at .46 | 35 at .63, 22 at .82, 19 at 1.05, 21 at 1.42 |
| shake | .35 degrees, .2 s | 1.4, .4 s | 2.4, .9 s |
| sound stays within 10 dB for | .3 s | .7 s | 2 s and more |
Phones: no third and fourth fire, half the smoke, half the stones and sparks.

## Fire and soot in one picture (twin sheets)
`python3 tools/blast3d.py <folder> ball <seed> --n 128` simulates fuel in a 3D box: burning makes heat, soot and ROOM (volume grows e^3), thin places cool first. Two sheets from the same pictures: `body` (LightEmission 0) and `heat` (LightEmission 1, 512 px) on top. Both emitters: same place, fixed Lifetime, Size, Rotation, Speed 0, `Emit(1)` in the same step, otherwise they drift apart. The heat layer fades first (gone at 70 % of the life), that makes rule 2. If they drift in Studio: only the body with LightEmission .25. `puff` = the same without heat, pale, tinted in code (smoke, dust, snow).
Learnt while building: without "soot gets thinner when the volume grows" the box fills up; few large fuel balls look like petals, 34 small unequal ones like an explosion; the first quiet pictures look like popcorn with an outline, so take the sheet from step 13 on; light is baked from above left, so turn the smoke at most 14 degrees.

## Sound: what the measurements changed
- "Loud for under .1 s" is only right for SMALL ones. Giant references are 2 dB down after .5 s and 4 dB after 1 s. They have about 9 bursts in 3 s, ours had 1.
- The start was too bright. The low-pass must come AFTER the hard clip, because the clip makes new highs.
- Fire is a dark roar that swells .1 s. It does not start like a shot.
- Fire Force sound (Koyama Yasumasa, effects, all seasons): heavily driven bass that is almost a musical note. Measured on two events of fan videos: tick, 10 ms later the falling tone, 220 ms almost no treble, bass in mono.
- Far away: attack .1 to .15 s, no tick, nothing above 2.5 kHz, starts distance / 1225 studs per second later.
- Inside the range of the references (52 values): old big explosion 26, `blast_giant` 51; medium 37 > 49; small 41 > 45. That means "more alike", not "better": the ear decides.

## Look for these before sending
Foot of the smoke cut hard at the floor · smoke floats without a stem · all fires the same picture · popcorn edges · comic star as flash · soot paler than the sky behind it · second burst that nobody hears · sub twice (mud) · more than 3 flashes a second.
