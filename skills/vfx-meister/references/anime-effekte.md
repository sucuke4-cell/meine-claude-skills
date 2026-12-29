# Anime effects: how the studios draw, light and time them (2026-12-29)
Condensed from four research reports (about 250 pages read, many Japanese). Frames are at 24 fps (1 f = 42 ms). **(S)** = a practitioner, a measured cut or read plugin code says it; **(E)** = our own start value, check by eye. Full reports with all links: private vault `Wissen/Anime-Recherche/`. Not tried in Studio.

## The ten rules
1. **An effect is a mask, not a bright thing (S).** One clean drawing; light is made from copies of it: grown 10 / 3 / 1 px, then blurred 47 / 13 / 3 px, laid on with screen at 70 / 80 / 100 %. Grow BEFORE blur, otherwise thin lines go weak.
2. **The coloured rim is laid on normally, not additive (S).** So it keeps its colour on a bright background. White is only the sharp core, no blurred layer is white. The core replaces the paint.
3. **Accent, then settle (S).** Contact on 1s, skip the way, settle on 3s to 4s. Take in-betweens out of the flight and put them into the anticipation. Even speed has no weight.
4. **Layers do not change together (S).** Shift each layer by 1 f; outline on 3s, inner shadows on 2s, sparks on 1s. Cheapest way to look alive. Not in explosions: there fire, smoke and stones change together (measured, `anime-explosionen.md`).
5. **2 to 3 flat tones, 4 colours at most (S).** Light to shadow 7:3 or 3:7, never half and half. The shadow shapes carry the movement; they are dents, not a second line beside the outline.
6. **It ends by being torn, eaten or leaving (S).** Patch by patch, remnants stay longest. Never everything at once, hardly ever by fading.
7. **Impact flashes have a beat (S).** One white frame, real pictures, 5 to 8 f of quiet, then the next. "DON ... do-DON". Never steady, never random. The picture on the flash frame is the next pose of the movement, not a card.
8. **Shake goes along the strike (S):** first push with the blow, then it flips to the opposite side every frame on ONE axis, gone after 8 to 12 f (E). A far, giant blast has no shake at all. Random wobble is a hand camera, not a hit. Shake last: it hides weak work.
9. **Light belongs to the scene (S).** Same curve on the figure and the floor (bounce light), background darker for 6 to 10 f, half of the effect behind the figure, half in front, never over the eyes.
10. **Leave out.** One leading effect per moment, sub effects only support, garnish last (S).
**Eyes first:** real anime cuts reach 4 to 6 whites in a second. We stay at 3 at most: first flash and the one after the beat full screen, the others only at the hit point.

## Timing sheets
**Big hit (E, built from four measured cuts):** 1-4 hold | 5 white | 6 dark, pose one step on | 7 real picture | 8 light only at the hit point | 9-14 quiet, drawings on 3s, sparks go on | 15 white | 16-18 burst on 1s | then 2s, 3s.
**Slash (E):** 1-6 wind-up on 3s | 7 smear over 70 to 100 % of the arc, thin tail, thick front | 8 full crescent | 9-10 inner edge eaten | 11-12 torn lengthwise in 2 to 3 strands, tail gone | 13-15 only the front third | 16-18 splinters.
**Explosion: read `anime-explosionen.md`, it is newer and measured.** Older 4x4 sheet (E): 1 white shape 1 f | 2 black twin 1 f | 3-5 swell, unequal lobes, 1 f each | 6-7 best form 2 f | 8-9 second burst out of the middle 2 f | 10-11 rolls inward, first dark patches 3 f | 12-13 half dark, fire in the gaps 3 f | 14 eaten from behind 4 f | 15 thin rims and balls 4 f | 16 crumbs 4 f. Together 1.6 s. Between two swelling circles sits a squashed triangle (S).
**Lightning (S):** charge blob that points at the target 1-2 f, ground in 2-4 f, then **4 to 5 shapes held an uneven 2 to 6 f** (our old "new shape 12 to 20 times a second" looks like a machine). Two big forks early, fine twigs at the tip; hard tears instead of half transparency; thin copy ends 4 f later; branch pieces stay last.
**Fire (S):** 4 to 8 drawings, 2 tones, round AND pointed forms, erased at the top. Now and then swap the order or show a foreign drawing for 1 f. On bright ground put dark ink splatter between.
**Smoke (S):** at least 3 different drawings (6 mirrored); swells with a slow-down, small lobes roll inward. Endings: small balls / eaten from behind / curls like a comma / S-shaped strands / grows and thins.
**Debris (S):** on 2s without in-betweens, fast then slow, one spin direction per piece, very different sizes, fine soil as ONE silhouette that breaks up.
**Aura (E):** outline hardly changes, 5 drawings held 5, 4, 6, 4, 5 f; inner shadows 6 drawings; 2 torn tips per loop; a second layer that moves down gives suction (S).
**Beam (E):** light sucked in on 2s | quiet, smallest point | white + cross light | full length AT ONCE | body changes between 3 drawings, torn rings round it | thins from the source end.

## In the game
- Hit-stop: action games 0-30 / 50-80 / 100-150 ms for light / heavy / critical (S); classic duel games 150 to 217 ms (S). Several players: use the short ones. Sparks and sound run on. Victim shakes sideways on the ground, up and down in the air, fading out.
- Slash and beam = mesh with a moving picture; steps at 12 pictures a second read as drawn (S). Budget = how many run at the same time.
- Roblox (docs, Dec 2026): 100 pieces a second per emitter on phones; flipbooks may be switched off when memory is low, so the first cell must look finished; `TimeScale` of an emitter for hit-stop; changing emitter values every frame is slow.
- Sound: three short files, way in / hit / tail. Hit 0 to 30 ms after the picture (E), noticed from 41 ms early or 45 ms late (S). Regions of a long file may start late (from a staff statement, untested): use own files for hits. Exact start: `AudioPlayer:Play(atTime)` with `SoundService:GetMixerTime()`. Never judge sync in Studio or with Bluetooth.

## Mistakes to look for
Everything changes on the same frame · glow made by one blur · white blur · shadow line beside the outline · same dust at every hit · fire only of points · lightning deleted in one frame · texture that does not move with the drawing · full shake on every hit · effect tried only on a black background.
