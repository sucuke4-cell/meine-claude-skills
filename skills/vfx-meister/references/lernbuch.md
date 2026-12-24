# Lernbuch (newest round on top)

## Skill level (honest, 1-5)
| Kind | Level | Next step |
|---|---|---|
| Copy a file 1:1 | 4 | test one in Studio |
| Aura on the body | 4 | darker body for light characters |
| Ground rings | 4 | cracks and floating stones as meshes |
| Portal | 4 | another world visible inside (picture of a place) |
| Hit / burst | 4 | squash-and-stretch on rings and smoke; hit from the side; more elements (lightning, water, earth, wind) |
| Storm | 4 | from the side the ceiling is only a line; bolts that hit the ground |
| Black hole | 4 | start and collapse animation |
| Slashes | 3 | direction follows the sword (attach to the blade), own animation |
| Cinematic move (preview film) | 3 | turn one scene into real Roblox code and compare in Studio |
| Cinematic: black hole, orb, fog | 4 | torn dust clouds, denser hit rays, bake `mist` to a flipbook for Roblox |
| Cinematic: fire, silk, golden circle, planet | 4 | silk folds with real shading, giant sword with engraving |
| Cinematic: creatures, water | 3 | spray still looks a little like ice, dragon head smoother and with more scales |
| Character pose for an aura | 3 | R15 version, start pose that leads into the loop, more styles |

## Open weak points (top = practise next)
1. The 22 new pictures (+ the 16 of `cine`) are not uploaded to Roblox yet (laptop): without them the own effects are mostly empty in a game.
2. Player and Studio have never been compared side by side.
3. `combo` always faces the camera: needs flat cards or a sword attachment so the cut follows the blade.
4. `pose` is R6 only and starts abruptly; R15 needs its own joints.
5. Elements: only ice and fire so far. All ice clusters are the same shape (one picture).
6. Cine scenes are films only: a baker that writes Luau tracks from the scene is missing.
7. Cine: water spray reads a little like ice, dragon is simpler than the reference, sound is missing.
8. `storm`: 133 layers is a lot for phones, use `--mobile`.

## Rounds
- **2026-12-24, vfxmith pack read (user: "Gute Teile einbauen"):** kept: video compare, safety scan, 1188 data sheets (vault), lessons of a rated ice slam. Left out: Blender part, Discord vault. Not practised yet: our ice hit still lacks the break into stumps and shards.
- **2026-12-23, round 9 (user: "das gleiche jetzt mit den anderen"):** the 6 other scenes reworked next to the originals. What gained most: (1) BLOOM about halved and full-screen flashes cut to 1-2 frames: a half see-through white over a dark scene is only grey; (2) dark floor and dark sky, colour only near the effect; (3) the right piece of picture: round soft `flip_puff` for rolling fire, torn `flip_tongue` stretched along the flight for explosions, flames and spray, instead of one grainy cloud for everything; (4) `kink` in `K.bolt`: straight pieces with corners look like lightning, wavy lines look like string; (5) silk = 3 big layers with holes and folds of 3 sizes, seams hair-thin; (6) a sea needs a mesh with height (`K.sheet` + `sea_paint`), a flat floor never looks like water; (7) a planet with dark stripes and a thin crisp edge instead of a big glow. (8) a wave mesh lying on the floor flickers (two surfaces at the same depth): while the second floor is active, `cine.js` no longer writes the floor depth. A sheet of 9 pictures missed it, frames 0.05 s apart showed it. Still weaker: spray looks a little like ice, dragon head simple, golden circle and dragon gained least; the silk explosion lost the bright yellow core of the original (too orange, too even).
- **2026-12-23, round 8 (user: "Tricks übernehmen", from a renderer another AI wrote for the user, kept private in the vault):** its black hole beat our `star_hole`: every pixel is computed, the core is guarded from the glow, the trail goes behind AND in front. Ideas only, own code: `K.post({core})`, `K.mist` (cloud, whirl), `K.orbit`. `star_hole` rebuilt, `blue_hole` got the core guard and fog. The other 6 scenes checked: unchanged. Still weaker: gold dust looks like spirals instead of torn clouds, hit rays are too few and too pink.
- **2026-12-23, round 7 (8 reference videos: "versuch so gut du kannst es nach zu bauen"):** new tool `tools/cine` (whole scenes with hero, camera, world, impact frames; 16 new pictures) and 8 scenes. Learned the build of a move: see "Cinematic moves" in pro-effects.md. Closest to the reference: blue black hole, planet cut, golden circle, lightning sword. Weaker: silk (stiff), white hole over the pentagram (too tidy), sea (flat), giant sword (simple). Side by side with the originals showed what single pictures hid: planet, dragon and splash were far too small (1.4x bigger = most of the gain), the flash was grey instead of yellow, silk needed bright seams. Compare next to the original BEFORE the film. Not one scene is Roblox code yet.
- **2026-12-23, round 6 (240 script-free community effects read, 110 strong ones measured):** saved in the private vault with numbers and picture sheets ("Nummer 47 in Blau" → `Assets/VFX Vorlagen/Sammlung/VFX Sammlung.md`). Compared with the numbers of our own effects: ours grew at an even speed, lived too long, and had too few flying streaks. Changed: every burst that grows now shoots out and brakes (`ease`, 7 size points), `burst` has long spikes + dark twins that leave the ring, everything ends ~30 % earlier, `glow` has thin streaks rising along the body. `rbxm_read` now writes valid JSON for NaN/infinity (23 files could not be played before).
- **2026-12-23, round 5 ("VFX üben"):** own poses, ice and fire hits, black heart, curtain edge. New pictures: `disc_solid`, `flip_ice_4x4`, `frost_floor`, `flip_fireball_4x4`. New block `pose` (float, power, cast; writes Motor6Ds + a looped KeyframeSequence, limbs lag behind the body), `burst` takes `"element": "ice"|"fire"`. Lessons: an element needs its own SHAPE that stays after the flash, not only its colour; fire needs LightEmission 0 and dark holes, else it is a pale blob; squashed particles grow taller, so lift them or the floor cuts them; a wide glow in front (the band) can grey out a black layer: find the layer in front before changing the black one.
- **2026-12-23, round 4 ("VFX üben"):** portal, storm, black hole, sword. New pictures: `vortex`, `disc_streak`, `flip_crown_4x4`, `flip_slash_4x4`. New block `combo` (3 cuts, `times`, `angles`). Lessons: depth = the same spiral several times, smaller, darker and further BACK; a flat disc reads as a black hole only with a thin bright band across the front; a cut must sweep (flipbook: grows in 3 frames, then tears) and the white is only a short thin layer over the full colour; look at a storm from below, like a player. Before/after pictures must show a moment where the old effect is visible.
- **2026-12-23, round 3 ("VFX üben"):** hit was a white blob cut by the floor, body stayed grey, curtains looked like light beams. New pictures: `star_impact`, `flip_curtain_4x4`, `flip_skin_4x4`. Hit now lands at chest height and runs in three steps (2 frames dark + coloured + small white star, then torn rings, then the floor). Body gets a dark tint + crawling fire edges + flames in FRONT (ZOffset 0.7-0.9). Curtains leave a gap in front and behind. Lesson: a hit needs a readable shape with a dark twin behind it, not more light; an aura needs layers in front of the body too.
- **2026-12-23, round 2 (own effects, 4 examples):** first try had square edges, fat lightning, white portal. Reason: only 13 pictures, strip pictures used as square particles, brightness 5-15 on big layers. Fixed: 11 own pictures drawn (swirls, torn rings, smoke, flame, bolt, web, rays, dust), blocks rewritten, big layers brightness 0.6-3, only tiny dots 9-30. Lesson: **pictures decide more than numbers**.
- **2026-12-23, round 1 (9 files from the user):** read, played, rebuilt, every number checked. Rules in pro-effects.md. User: "ich habe vor es mehr und mehr zu verbessern bis du es richtig gut kannst".
