# Film quality: how a preview film gets as rich as a real one
Learned 2026-12-24. The first own film (`LastMinute`, a few hundred blocks) was too plain next to the user's reference: "nicht nur Quantität, sondern auch Qualität und Details bis hin zur Grafik". The second one, `roblox/vfx-kit/tools/film/star_eye` ("The Star That Looked Back", 51 s), uses a new renderer. Read together with `kino-sequenz.md` (idea, curve, shots, sound).

## 1. Which way?
| Wish | Way | Limit |
|---|---|---|
| "mach ein Video / einen Film", looks first | `tools/film` (three.js, real light, shadows, mirror, bloom) | a film only. NOT Roblox code, say so |
| "für mein Spiel" | Luau: `Cutscene`, `Swarm`, `Actor`, then `record_cutscene.py` | parts and pictures only, plainer |
| both | film first as target picture, Luau after OK | glow, glass and mirror must be replaced by pictures and beams |

## 2. What made the difference (biggest first)
1. **Thousands, not hundreds.** Per picture 5 000-60 000 tiny points and thin lines (`F.PT`, `F.LN`), sizes from 1 to 40 pixels, at every distance: some right in front of the lens, most far away.
2. **A real place first.** Bricks, planks, books with gold bands, gears with teeth, papers, a lamp. 3 light colours: warm lamp, cold sky, dark rest. The strange world only impresses after an ordinary one.
3. **Material change.** The same objects turn into star drawings while a front runs over them: dark sky inside, engraved lines, bright rim, points on the edges. Keep the fill dark, the lines carry it.
4. **Darkness is the budget.** Almost every first version was too bright: fog x 1/3, sky x 1/2, glow x 1/4. If white reaches more than a small core, turn the emitters down, not the exposure.
5. **Reflection.** Mirror floor or water doubles every light. Calm it near the feet.
6. **Nature curves.** Cracks taper and branch, a whale's body waves, a scarf follows the wind, an iris has two colours and fibres.

## 3. Build with the renderer
```bash
cd roblox/vfx-kit/tools/film            # three.js is read from video-studio/node_modules
COLS=3 TW=640 node render.mjs star_eye/film.js sheet.jpg 4,10.3,14.6 .667 4      # chosen moments
node render.mjs star_eye/film.js film.mp4 0-51@30 .75 4                            # all, in the background
```
Own film = folder with `film.js` that exports `build(F)` and gives `draw(t)`: a pure function of time (parallel pages, any moment alone). Copy `hero.js` (block figure, 7 faces, hair, scarf), take `set.js` and `sky.js` as examples. Point sizes follow the output size, so a small sheet shows the same brightness as the film.
Order: idea -> table of shots -> set -> hero -> each shot as ONE still -> light -> sheet of 4 pictures per second -> film -> sound.

## 4. Mistakes that only frames show (check each one)
- Something stands in the walking path (he went through a chair). Look at 8 frames in a row of every walk.
- A held thing sticks out of the back of the hand: make it end inside.
- Hair, collar or head hang into a close-up of the hands: `h.top(false)`.
- Bowed head sinks into the scarf: the head has to move forwards and up.
- Flying papers cover the hero: remove everything near the line lens -> hero.
- The far arm belongs in front of the body, the near arm away from the face.
- Hero in front of the giant: put him beside it, the giant above him, never behind his head.
- A round lens needs an eye that is turned to the camera, and a dark back, otherwise you look through it.
- Side by side with the reference: is mine lighter? emptier? Then fix that first.

- From behind with raised arms he looks headless: spread the arms, keep the head free.
- Measure against the reference (crop its frame first): share of pixels below 0.15 and detail per picture (tool: `scripts/film_compare.py <reference> <ours> out.jpg`). The reference is much darker (80-90 %), the first fall scene of ours only 6-14 %: halving the wall brought out rings and star figures at once.
- Phone: send about 1280 wide, below 40 MB.

## 5. Quality check before showing (all yes)
Idea in one sentence and understood without words · face seen in at least 4 shots · no neighbour shots with the same size · every picture has near, middle and far · no white area larger than a hand, except the one hit · black and silence before the reveal · last picture is a question · all frames seen at 4 per second · nothing slides, floats or passes through · honest line: what is film, what is Roblox.

## From the film into Roblox (2026-12-24, StarPull)
Never rebuild a film scene from blocks. Order: (1) export set, figure and loose things with an export module (`export_kit.js`: pivot in the middle of each piece, marker cubes, all pictures inside the GLB, dome and wall face inwards); (2) `Props.open` / `set:move` / `Props.figure` / `set:copies` in Luau with the numbers of the film; (3) endless flows = self-similar mesh cloud, copies scaled `exp(-k*u)`; glowing discs = `Swarm.flat`, arcs and light shafts = `Swarm.lane`; (4) preview with `tools/preview/film_cutscene.py`, side by side with the film; (5) light version for phones and missing models; (6) one import on the laptop, then the Studio test decides.

**A whole film (2026-12-24, StarEye, 51 s, 24 shots, 390 lines of film.js -> 1 000 lines of Luau):**
- One effect, one table `SHOTS`, one list `CUTS`. At every cut `set:clear()`, then show what this place needs. Keep the times of the film: its sound track fits without a change. Reuse a finished scene through its `scene()` function and a time map instead of copying it.
- Shader pictures become textures: sky = 6 pictures around the lens, eye = layers (iris, pupil, eight lid steps), wall = strip that repeats. `Swarm.picture` shows them unlit and can be DARK, which additive cards cannot.
- See-through things are drawn from far to near by their middle. Layers on one place need a small step in Z; a big plate under the lens counts as very near: cut it into four quarters. A big soft glow that cuts through a body shows a hard curve: push it behind the body or fully in front.
- **Stars: meshes only for tiny ones (up to about 2 pixels), everything bigger is a soft round `Swarm.glow`.** Big star meshes look like confetti.
- Still water: a second figure with `Figure.mirror`, sky upside down, a dark see-through plate, thin moving light streaks. The mirrored whale without ripples looked wrong: leave it out in wide shots.
- Hard mirror twin only in calm, dark water. Against a bright burst figure + twin look like one tall tower: hide the twin and lay about 14 soft dark strips on the water where the lens sees each height (`f = lensY / (lensY + h)`), swinging with time.
- One bright shard that shows only in the full render and not in single stills = leftover of the preview, not of the Luau: render that short range again.
- Whale: 18 slices that each get a CFrame, black body, ForceField rim, stars nearly white, 7 soft glows BEHIND it, 60 twinkling crosses on the skin.
- Room of light: no books, no short edges, no wall boards, lines 40 % visible, dark see-through furniture under them. All edges at once = wire fence.
- Pictures in a GLB made by three.js canvas textures lie upside down in the file (`flipY`): set `flipY = false` for everything that Roblox shows by its picture id.

Left out because Roblox cannot do it: mirror floor, drawing-by-light materials, colour fringes of the lens.
