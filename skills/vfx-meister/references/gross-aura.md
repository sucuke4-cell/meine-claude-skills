# Big auras: arrival, burst, loop, collapse, with sound (method, 2026-12-29)

For "mach mir so ein krasses Projekt": one object that carries the whole aura, a real arrival, a loop that lives and an end. Learned by taking a 27 s recording apart (1632 pictures) and building it again with own pictures and own sounds. Numbers were measured in that recording, not in Studio.

## 1. The plan before any picture
1. **One sign.** One simple body that is seen in every layer (cube, ring, eye, lantern). Small copies of it fly around, its outline is the shape of every ring on the floor, its spiral is the picture on the small ones. That repetition makes it look expensive.
2. **One ladder of light** for everything: black > deep colour > colour > pale > white. All pictures are grey, the ladder colours them. A disturbance only swaps the ladder.
3. **Own idea first** when it goes into a game: other sign, other colours, other story. The build order below stays.

## 2. Build order of the loop (each layer alone, then beside the reference)
| Layer | How | Numbers that worked |
|---|---|---|
| Tunnel in the body | 10 to 14 nested boxes, only the BACK walls are drawn, each one smaller and twisted | size x .80, twist 11 degrees each; stands on a corner; 4.9 degrees/s |
| Outer shell | black plate with circuit lines and a window in the middle, edges glow | edge 8.75 studs, middle 15 studs high |
| Small signs in the corners | flat picture that faces the camera, not real 3D (3D turned white) | 42 % of the edge, .30 out from the middle |
| Heart and long thin lens line | soft dot + streak, the line is 5 to 6 times as wide as the body | |
| Open corner brackets | three short lines per corner, a bit outside | 1.30 of the edge |
| Cover on the floor | dark soft disc BEFORE the light, otherwise the light has no contrast | radius 16 |
| Water of light | two flowing pictures that turn against each other (streaks pulled along swirls) | half size 12 and 15 |
| Hair rings | 40 to 50 very thin lines + a soft smear, rounded square; three turn, one runs outward every 2.15 s | |
| Wide floor glow | lifts the lines of the floor | radius 42 |
| Columns, needles, pixels, stars | at the back half stronger, front almost nothing so the figure stays free | ring 10 to 12, 9 studs high |
| Glass boxes and dark mini signs | drift up slowly, tumble | 48 and 7 |
**Figure:** floats .75 studs, arms 17 degrees out, one leg higher. Draw it AFTER everything that lies on the floor (floor light covered it).

## 3. Arrival in five beats (4 s)
1. **Jump:** the sign is there at 13 times its size, the player stands inside the tunnel. On for 1 to 5 pictures, off for 5, on again. The off pictures make it big.
2. **Fold:** size falls in **steps**, not smoothly: 112 > 88 > 36 > 23 > 15 > 8 > 1. Each step sits on a flash or one black picture, leaves an empty wire frame at the old size and a square ring on the floor.
3. **Point:** a tiny star, floor light off, everything dark, .15 s. Sound is silent here too.
4. **Drawn impact, 6 pictures:** colour negative (2), the sign as black drawing with coloured edges and white speed lines on black (2), the same on white with black lines (2). Then two pictures pure black and white of the burst.
5. **Burst in two waves:** rings that face the camera + square rings on the floor + small signs thrown out + glass boxes slowed by air, then .5 s later a tall frame of light that opens to the sides. Then the loop.
**End:** one last floor ring, water shrinks in .15 s, wire frame stays behind while the body shrinks, pieces fly off, one star, dark.

## 4. Disturbance ("glitch") that looks right
- Never one flash. **Groups of 2 to 4 within .5 s, 1.4 s apart,** each 2 to 5 pictures long. Read them out of a recording automatically (share of white pixels per picture), guessing the kind was wrong in 9 of 47 cases.
- Four kinds: (a) black and white on a black floor; (b) turned round: warm grey light plate (not pure white) with dark ink lines on the floor, shells alternate white / colour / black, figure dark; (c) whole picture as colour negative; (d) only a few hard bars.
- Few bars and small shifts: bars over the whole body destroy its shape.

## 5. In Roblox
- Inner walls only = MeshPart or box whose faces look inward (a box turned inside out), `DoubleSided` off. Shells: 10 parts, moved by one RenderStepped loop, not physics.
- Colour ladder: grey pictures, `Color` per mode, swap in one go. White plate and rings = `Decal`/`Beam` on flat parts. Drawn impact = full screen `ImageLabel` for .1 s.
- Whole picture negative does not exist: use a coloured Highlight or a full screen picture for 2 frames.
- Phone (a suggestion, not measured): 48 glass boxes > 16, pixels 270 > 90, columns 22 > 10.
- **Not tried in Studio yet.**

## 6. Eyes
Measure with `scripts/flash_check.py`. The close copy had 4 flashes in one second (allowed 3), so it always gets a **calm switch**: no flips, no bars, drawn impact stays one picture, everything else the same. That version passed with 2 and still looks strong.

## 7. Sound for it
See `sfx-designer`, recipe `video-studio/shared/sfx_recipes/cube_aura.json`: hum that climbs while the sign folds, 80 ms of silence, dry drawn hit, .1 s later the big burst, glass, second push for the frame, loop = low hum + quiet choir + water that breathe with the floor ring (2.15 s), one soft flicker per GROUP of flashes (single ones sounded like shots), chord sinks at the end.

## 8. Workflow that saved time
Frames of the reference as sheets > camera from the floor lines > loop first > colours measured in 6 zones > arrival picture by picture > flashes by numbers > sound from the same time list > film. Compare at the SAME picture number, six to fourteen pairs on one sheet, ten rounds.
