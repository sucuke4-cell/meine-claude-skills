---
name: art-to-3d-1to1
description: Turn ANY picture into a textured Blender/GLB model that matches it 1:1. Works for characters, monsters, animals, vehicles, buildings, guns, props, food and signs, from one photo or drawing, and makes the missing sides as art on Meta AI first. Use when the user wants a picture or idea made in 3D or Blender, says 1:1, sends an image and wants it as a model, or needs game-ready models that look exactly like their art.
---

# Any picture to 3D, 1:1

The model is built from the picture itself: outline, colours and details are taken from the art, never modelled "in the style of" it, and never put together from plain shapes without art.

## Our test results (added 2026-12-24)
Test: four straight pictures of our own fish boss with fins, teeth, lantern and umbrella, no hand corrections.
- `any_to_3d.py`: 81 s, closed mesh, outline match front .92, side .86, back .92, top .96 (the target is .97). The body was good. The lantern arm broke, the umbrella and the tail fin fell apart: anything thin is lost.
- So for creatures: take the body from this script and model thin parts (arms of lanterns, umbrellas, fins, antennas) separately, or try `tubes` and `limits`.
- `art_to_3d.py` with ONE side picture and one single part: match .993 from the side, but fins became as thick as the body. Give every thin part its own `plate` entry with a small depth.
- Straight pictures of an existing .glb: `roblox/blender/views_from_glb.py`. Set `side_faces` and `top_front` to match.
- Which skill: this one when art of several sides exists. `bild-zu-3d` when there is one picture and clean, editable parts are wanted.
- Making missing sides with an online image generator: only with the user's OK. Show pictures first, nothing goes into the game unasked.

## Pick the way
| The picture | Read | Script |
|---|---|---|
| **Anything**: vehicle, building, animal, person, monster with legs, food, furniture, prop, sign, a photo | `references/anything.md` | `any_to_3d.py` |
| Gun, blade, tool, fish: something held or seen from the side | this page, below | `art_to_3d.py` |
| Legless arm-walker (monkey or monster that walks on its hands), front + side + back sheet | `references/characters.md` | `character_to_3d.py` |

Not sure: use the first row. Only one side to see: make art of the other sides first (`references/anything.md` has the prompts and how to attach the user's picture), then build. Do one model, show it beside the art, get an OK, then do the rest.

Known characters, brand logos and other people's product designs are not copied; offer an original design with the same feel. Never use a real person's face to embarrass them.

# Side-view things: guns, blades, tools
Trace the picture instead of modelling a lookalike. The outline, holes, part borders and colours all come from the art itself; only depth is authored, in a small JSON config. From the side the model *is* the picture. Hand-modelling "in the style of" the picture never comes out 1:1, so do not do it.

## Setup
Works in the cloud workspace, no GPU needed. A build takes 1.5 to 2.5 minutes on 2 cores.
`pip install --break-system-packages bpy opencv-python-headless scipy matplotlib numpy scikit-image`
If `bpy` will not install, run the script with a local Blender's Python after installing the other packages there.

## What the picture needs
- Straight side view (orthographic look), whole object in frame, plain flat light background or transparent PNG, about 1500 px wide or more, no cast shadow.
- No picture? Make one with an image generator the user has (Meta.ai in their own signed-in browser worked: free, 2048 x 1152) or give them the prompt. This wording gives art that traces well: "Create an image, landscape 16:9: a polished stylized 3D game render of a toy-like <gun> that is a <animal>: <details>. Smooth airbrushed shading, soft gradients, glossy highlights, bevelled chunky shapes, thin bright edge highlights, premium mobile game weapon icon quality. No visible brush strokes, no black outlines, no rough paint, no scratches. Exact side profile view facing right, perfectly horizontal barrel, orthographic, whole object in frame with margin, plain flat light grey background, no floor, no shadow, no text." Use a medium grey background for white or icy things. "Hand-painted" gives rough brush daubs: avoid it. Redo any picture that shows the back or front end, or has loose floating pieces (they get dropped).

## Steps
1. Put the picture next to a new config, starting from the closest one in `examples/` (`porcupine.json`: fur, quills, steel, wood. `chicken.json`: feathers, glossy plastic, round barrel, horn. `octopus.json`: tentacles, scope, things wrapped round a barrel. `dragon.json`: scales, wings, spikes, tanks, faces left).
2. `python3 scripts/art_to_3d.py x.json --grid` then look at `grid.png`. Purple is what gets cut away. If purple eats into the object (common with white or cream areas), add a point inside each false hole's box to `not_holes`. Real gaps (trigger guard, sight) must be purple.
3. Read part corners off the grid and write `parts`. Rough polygons are fine: borders snap to the painted edges.
4. `--preview`, then look at `preview.png`: magenta part borders on top, depth map below (red = thick). Fix before building. It takes seconds.
5. Run without flags. Look at `sheet.png` (art, model side, front 3/4, back 3/4, from behind). Target `OUTLINE OVERLAP` of 0.985 or more. The score only covers the side, so judge the other angles by eye, from behind most of all: that is what a first-person player sees.
6. Show the user the sheet, with their art beside the model. Do one model, get their OK, then do the rest.

Outputs in `<name>_out/`: `.blend` (textures packed), `.glb`, `sheet.png`, single renders, and textures.

## Config
All coordinates are picture pixels, x right, y down. Depths are HALF thickness in the same pixels.

Top level: `name`, `image`, `length` (studs, muzzle to back), `parts`, and optionally `bumps`, `bores`, `strands`, `not_holes`, `cut` and `keep` (lists of polygons forced out of or into the object: use `cut` for floor shadows and glow that fades into the background), `facing` (`"left"` if the muzzle points left in the picture, so every gun ends up pointing the same way), `holes` (points inside the only real gaps; everything else is filled, easier than `not_holes` when there are many), `hole_min` (150), `bg_tolerance` (22), `density` (1), `speck` (1500).

`parts` are painted in order, later ones win. The first must have `"poly": null` so it covers everything.
- `kind`: `soft` (bodies, fur, tails: domed, thin at the outline), `plate` (flat parts with a bevel), `round` (barrels, tubes, horns: turned along x, or `"axis": "y"`). When something covers part of a barrel or scope, add `"center": y` and give the real radius as `depth`, or the covered bits come out thin.
- `depth`: a number, or `[[x, depth], ...]` to vary along the length (thinner at a snout or tail tip).
- `rim`: depth at the part's edge. `bevel`: how far in it reaches full depth. For `soft`, `tip` is how fat a spike must be to count as body.
- `with`: names of other parts to treat as one mass when rounding. Use it on anything partly covered (a body behind a wing), otherwise it sinks along the cover's border.
- `fill_below: [x0, x1]`: on a soft part, only round the top edge there (body sitting on a receiver).
- `relief: [big, fine]`: how strongly painted creases are pressed in. Quills/feathers `[7-9, 2]`, wood carving `[5, 1.5]`, steel `[0, 1]`.
- `hue: [low, high, min_saturation]` (OpenCV hue 0-180): keep only that colour inside the polygon. Good for wraps, combs, belts. Red wraps round: `[165, 9, 130]`.
- `rough`, `metal`; `snap` (7; use 4 for parts thinner than about 20 px). `poly` can be a list of polygons.

`bumps`: `{"at", "r", "kind": "dome"|"bowl"|"smooth", "height", "gloss"}` for eyes, ears, and glossy noses (smooth removes false creases from highlights).
`bores`: `{"at", "r", "depth", "facing": 1|-1, "dark": [x, y]}` hollows a muzzle. `dark` is a picture point whose colour fills the inside.
`strands`: real separate quills, feathers or fur clumps on `soft` parts. They cover the back, top and ends, where a side picture has nothing to show and would smear. Use one entry per furry part. `parts`, `area` (polygon), `direction` they point, `length`, `width`, `flat`, `spacing [along, across]`, `lift`, `wrap` (higher = further round the sides), `sides` (false for smooth feathers), `colors` (gradients root to tip, sampled from the art).

For generated or JPEG art also set `"clean_edges": true, "rim_light": 6, "fold": 20, "fold_inset": 6, "smooth": 2.5, "trim": 2, "loop_smooth": 12`. It removes the white glow line on the outline (it smears into pale stripes over the back) and rounds off a nibbled edge. See `shark.json`, `monkey.json`, `kangaroo.json`.

More part options: `"with": "all"` treats every other part as covering this one, `"except": [...]` leaves out thin fins, wings and ears so the body still rounds off under them. `center` can also be a curve. A projectile that sits in a muzzle must be its own part and start where it leaves the barrel. `bores` take `"over": 40` when the picture shows the opening as an ellipse.

For grenades, pads, traps and melee (see `salamander.json`, `sloth.json`, `ram.json`, `skunk.json`):
- `"along": "y"`: `depth` and `rim` lists run down the picture instead of across. Automatic for `"axis": "y"` rounds, so a pot or lantern is `[[row, radius], ...]` with `center` = its middle x.
- `"on": [cx, cy, rx, ry, rz]` on a `plate`: it lies on a ball or egg of that size and `depth` is the height above it (tail round a pot, straps, tentacles). `depth` 2 gives the plain ball.
- `balls` (top level): `{"at", "r" or [rx, ry, rz], "inset", "clamp_row"}` adds a true sphere with the art on it. Use it for ball tips in a muzzle (also `cut` the ball out of the outline) and fat round bodies; traced ones get a flat strip at the edge. The printed overlap reads low then, because the cut ball is not counted.
- `tops`: `{"rows": [r0, r1], "patch": [x0, y0, x1, y1], "scale"}` paints big flat upward faces with a clean patch of the art instead of streaks.
- Round muzzles drawn slightly turned: let the radius shrink over the last bit to follow the outline (`[[1325, 109], [1365, 84]]`), or the end gets torn flaps.
- Wide glow on fur or skin: raise `rim_light` to 14-18.
- Wide winged things: ask for a top-down picture, then turn the finished model flat.
- Ask for "strict side profile, only one eye visible". A face turned to the camera ends up on both sides.

## Known problems
- Fuzzy smear behind a part: too big a depth jump to its neighbour. Lower that part's `rim` or raise the neighbour's `depth`.
- Spikes sticking out sideways: mislabelled specks. Raise `speck` or loosen the hue range.
- Barrel bulges where a bracket joins it: give the bracket its own `plate` part.
- Thin things over a thick body (horns, wing tips): vary `depth` along x so they taper to 10-20 where they leave the body.
- Both sides are mirrored, so any writing reads backwards on the far side. Tell the user.
- What cannot be seen in the picture is invented. Be upfront about that when showing the result.

## Roblox
Every mesh is kept under 20,000 triangles. A full model is about 300-400k in total: fine for the gun in the player's own hands, too heavy on every player. Offer a light copy (`density` 0.45 and no `strands` took the chicken from 311k to 105k with the same outline match; lower `density` for less) for other players' hands. Import the `.glb`, back up first, test one, and do not publish without the user's yes.
