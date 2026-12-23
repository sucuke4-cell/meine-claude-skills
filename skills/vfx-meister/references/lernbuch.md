# Lernbuch (newest round on top)

## Skill level (honest, 1-5)
| Kind | Level | Next step |
|---|---|---|
| Copy a file 1:1 | 4 | test one in Studio |
| Aura on the body | 4 | own idle pose; darker body for light characters |
| Ground rings | 4 | cracks and floating stones as meshes |
| Portal | 4 | another world visible inside (picture of a place) |
| Hit / burst | 4 | direction (hit from the side), own shape per element (ice spikes, fire tongues) |
| Storm | 4 | from the side the ceiling is only a line; bolts that hit the ground |
| Black hole | 4 | heart fully black, start and collapse animation |
| Slashes | 3 | direction follows the sword (attach to the blade), own animation |
| Character pose for an aura | 1 | own floating idle (use xyzin-r6-animation) |

## Open weak points (top = practise next)
1. The 18 new pictures are not uploaded to Roblox yet (laptop): without them the own effects are mostly empty in a game.
2. Player and Studio have never been compared side by side.
3. `combo` always faces the camera: needs flat cards or a sword attachment so the cut follows the blade.
4. `storm`: 133 layers is a lot for phones, use `--mobile`; a flat ceiling is a thin line when seen exactly from the side.
5. The heart of `suction` looks dark brown instead of black (light layers show through).
6. The lower edge of `curtain` is a straight line on dark floor when a curtain is close to the camera.
7. Own floating pose for auras (still level 1).

## Rounds
- **2026-12-23, round 4 ("VFX üben"):** portal, storm, black hole, sword. New pictures: `vortex`, `disc_streak`, `flip_crown_4x4`, `flip_slash_4x4`. New block `combo` (3 cuts, `times`, `angles`). Lessons: depth = the same spiral several times, smaller, darker and further BACK; a flat disc reads as a black hole only with a thin bright band across the front; a cut must sweep (flipbook: grows in 3 frames, then tears) and the white is only a short thin layer over the full colour; look at a storm from below, like a player. Before/after pictures must show a moment where the old effect is visible.
- **2026-12-23, round 3 ("VFX üben"):** hit was a white blob cut by the floor, body stayed grey, curtains looked like light beams. New pictures: `star_impact`, `flip_curtain_4x4`, `flip_skin_4x4`. Hit now lands at chest height and runs in three steps (2 frames dark + coloured + small white star, then torn rings, then the floor). Body gets a dark tint + crawling fire edges + flames in FRONT (ZOffset 0.7-0.9). Curtains leave a gap in front and behind. Lesson: a hit needs a readable shape with a dark twin behind it, not more light; an aura needs layers in front of the body too.
- **2026-12-23, round 2 (own effects, 4 examples):** first try had square edges, fat lightning, white portal. Reason: only 13 pictures, strip pictures used as square particles, brightness 5-15 on big layers. Fixed: 11 own pictures drawn (swirls, torn rings, smoke, flame, bolt, web, rays, dust), blocks rewritten, big layers brightness 0.6-3, only tiny dots 9-30. Lesson: **pictures decide more than numbers**.
- **2026-12-23, round 1 (9 files from the user):** read, played, rebuilt, every number checked. Rules in pro-effects.md. User: "ich habe vor es mehr und mehr zu verbessern bis du es richtig gut kannst".
