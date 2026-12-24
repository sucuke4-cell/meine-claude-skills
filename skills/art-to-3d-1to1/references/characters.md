# Characters: monkeys, monsters, people

`scripts/character_to_3d.py` turns ONE picture holding front, side (facing left) and back views into one watertight mesh. The front view gives the outline, the side view gives the depth, and all three are painted on. A build takes about 20 seconds on 2 cores, no GPU. `bake.c` must sit next to the script (gcc is needed). Extra package: scikit-image.

## The picture
Landscape 16:9, 2048 px wide. This prompt gave 14 usable sheets out of 14 on Meta AI (legless arm-walkers for a VR game; swap the body sentence for other bodies):

"Create an image, landscape 16:9: a character turnaround sheet with exactly three views of the same creature in a row, evenly spaced, not touching: LEFT = straight front view, MIDDLE = strict side profile facing left, RIGHT = straight back view. Same size, same height, same pose, hands on the same ground line. The creature has NO LEGS and NO FEET: big head, compact torso that ends in a smooth rounded bottom hanging in the air, nothing below it, no tail. It stands only on two very long thick arms planted straight down and wide apart like legs, big flat hands on the ground with chunky fingers pointing forward, wide empty background gap between the arms under the torso. The creature: <DESCRIPTION>. Polished stylized 3D game render for a VR horror game, smooth airbrushed shading, chunky sculpted shapes, premium game character quality. Perfectly symmetrical, orthographic, whole body in frame with margin, plain flat light grey background, even flat lighting, no floor, no shadow, no text, no labels, no loose floating pieces."

Use a medium grey background for white characters. Shapeshifter pair: make the normal monkey first, then a monster "disguised as <that monkey> that has just torn out of its disguise", with patches of the same fur left on. Describe original creatures; do not ask for another game's characters.

Getting pictures out of Meta AI in the built-in browser: its Download button opens a save dialog on the person's PC. Instead show the picture full size in an overlay on the page and take `zoom` captures of the whole pane, three across (813 px each) scaled so the character is about 880 px tall, with a small colour tag in the corner of each to tell them apart. The captures land in the workspace as files; join them. A freshly made picture can show as broken until the page is reloaded.

## Steps
1. Copy the nearest config from `examples/characters/`, set `name` and `image`. Run `--grid` and look at `grid.png`: purple must be background only.
2. Write the numbers below off the grid. `--preview` draws every part outline over the art. Fix, repeat.
3. Run without flags. Look at `<name>_sheet.jpg`: art on top, model front, side, back under it, then three angled views. Judge the angled views by eye.
4. Show the person one model before running a big batch. Then run all.

The body assumed is a head, a torso and two arms that reach the ground. For a creature with legs the parts code needs extending; say so instead of forcing it.

## Config
Front coordinates are picture pixels. Side coordinates are picture x minus `side_dx` (0 if left out). Rows are picture y.
- `head`: `hw` = `[[row, half width], ...]` from top to chin, `side` = `[[row, front, back], ...]`. Give the head front WITHOUT the muzzle (cheek and forehead line).
- `torso`: same two lists, including the part hidden behind the head and arms.
- `arm`: `side` list only, for the near arm; leave the far arm out. The inner line is found from the gap between arm and belly. Optional `lean`, `rise`, `blend`, `hand` (share of the height that is hand, 0.13).
- `lumps`: muzzle, brow, jaw, beard: `{"at": [x, y], "r": [rx, ry], "len": 110}`. Its front follows the drawn side profile.
- `dents`: open mouths and slits, `{"at", "r", "depth": 40}`; negative depth makes a bulge for big eyes.
- `side_hide`: `[[x, y, rx, ry]]` side-view eye, so the character does not get four eyes. Always set it.
- `ears`: `{"at", "r", "side": [front, back]}`, mirrored by itself.
- `tubes`: stalks, `{"pts": [[front x, y, side x, radius], ...]}`; the last point can be a bulb.
- `fin`: half thickness of a mohawk, spines or back fins taken from the side outline, with `fin_rows` and `fin_top` (rows above this may also be in front of the middle).
- `extras`: slab parts such as mushrooms and candles: `{"rows": [y0, y1], "side": [...]}`.
- `glow`: `{"hsv": [[h0, h1, min s, min v]], "strength": 2}` makes eyes, bulbs and embers light up (OpenCV hue 0-180).
- `gaps`: one point inside a pinched-off bit of background between arm and belly (white patch in the armpit = missing gap).
- `ground`: row of a drawn floor line. `body_bottom` and `erase_drips` `[x0, x1]`: remove drips hanging under the belly. `armpit_min`: raise it when something else beside the head is mistaken for the armpit gap.
- `tris` (200000), `texture` (4096), `height` (1.0 m), `relief` `[fine, broad]`, `rough`, `tufts` (0 turns the thin fur tufts off), `bg_tolerance` (14; 9 for white fur on grey).

## Triangles
Default 200k. For a standalone VR headset make a light copy too: `"tris": 20000, "texture": 2048` kept the same outline match (front 0.975) in a 1.2 MB file.

## What to expect
The 14 examples scored 0.95-0.98 front, 0.90-0.96 side, 0.89-0.95 back. The back can never reach the front's score, because the generator draws the two outlines slightly differently and the model has one outline. Weak spots to tell the person about: hand tops, inner arms and shoulder tops are filled in because no picture shows them; teeth are painted on a carved mouth, not separate; arms are fused to the body as one skin; there is no skeleton yet.
