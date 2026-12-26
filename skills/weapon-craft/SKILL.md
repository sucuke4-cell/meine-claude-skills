---
name: weapon-craft
description: "Designs and builds original fantasy weapons, blasters, staffs, tools and other hand items for ANY Roblox game in Blender by script (free): layered shapes, scales, fins, glow core, moving parts with pivots, painted textures in one atlas, attachment points, automatic check, plus the plan for the effects. Use for 'Waffe', 'Blaster', 'Schwert', 'Stab', 'Rifle', 'Tool', 'Item in der Hand', 'Skin für eine Waffe'."
---
# Weapon craft

Kit: `kit/weapon_kit.py` (build, paint, export), `kit/weapon_check.py` (check a GLB). Examples: `examples/koi_blaster.py`, a koi carp that is a water blaster, and `examples/moonmoth.py`, a luna moth that is a greatsword (drawn, with wings, fur and a blade; best pattern for a rich look). Needs `bpy`, numpy, Pillow.
After a picture 1:1: `bild-zu-3d`. Effects in Roblox: `roblox-vfx`. Before showing: `detail-lupe`. Never rebuild a weapon from another game or pack. For a video or film: render the `.blend` directly, the size limits for Roblox do not count there.

## 1. The idea first
- **One thing IS the weapon**, not a decoration on a gun: the fish's mouth is the muzzle, the gill cover is the moving plate, the tail is the stock. Say it in one sentence.
- **Outline**: readable as a black shape at 100 pixels. One long direction, one surprise, spikes or fins that flow the same way.
- **One motif, three places** (sun rays on the core, on the magazine and on the stock).
- **Colours**: one main, one contrast, one metal, one light. Light only on 2 to 6 % of the surface, with one clear centre.
- Show the user pictures of the idea first and wait for the OK before it goes into a game.

## 2. Build
1 unit = 1 stud, +Y muzzle, +Z up, **origin in the grip**, only the half x >= 0 (`finish` mirrors it). 4 to 5 studs for a two-hand item.
- Order: body (`loft`), outline pieces (`fin`, `plate`), layers, rims (`sweep`), small things last.
- **Layers** make it rich: base, plate on top, rim, inlay, gap with light. Every plate is a closed piece that sinks a little into the one below.
- `plate` with bevel and a small `crown`, so light runs over it. `scales` for scales, shingles, feathers. `rays` for the bones of fins and wings.
- **Wings, tails, blades, fur:** `fan` spreads a closed wing from a root to an outline (`lift` bends it, `thick` gives the folds between the veins), `ribbon` makes tails and cloth, `blade` a blade from widths and one cross-section (fuller, step, edge), `fur` lays tufts on a body like roof tiles. `twin(done, "WingUp", "WingLow")` after the bake copies a part to the other side with the same texture, so four wings cost the pixels of one.
- **Own part** for everything that turns, slides, glows alone or falls off (`part(name, objects, pivot)`), with its real turning point.
- `point("Muzzle", ...)`, `Grip`, `HandLeft`, `Core` and so on: effects and hands hold on to these.

## 3. Paint
`paint(name, base, deep, edge, ...)` darkens gaps, lights real edges and varies the surface; `tint` adds gradients and patterns by place. `bake` writes Color, Roughness, Metalness, Emissive in one atlas.
- Mirrored halves share the texture: twice the sharpness. `focus = {"Core": .5}` gives plain glowing parts less room.
- **Rich look with few triangles:** draw the side view yourself (cracks, runes, light edges, dark gaps) and lay it over the shape: `paint(..., art=("side.png", y0, y1, z0, z1))`. Narrow faces keep the plain colour. A studied sniper reached a very detailed look with only 15,500 triangles this way. Weak point: from above and below there is no drawing, so build real depth there. Never use somebody else's picture. Test: `kit/test_art.py`.
- `lit="side_lit.png"` is a second drawing: what glows (moons, pearls, thin lines). **Draw and build from the same outline**: `examples/moonmoth_art.py` holds the curves, the model imports them, so rings sit exactly on painted eyes.
- `bake(..., tiny={"cream": .36, "gold": .5})` gives hundreds of small plain pieces less room. Look at the Color atlas once: whatever fills it should be what people look at.
- A bright thin line on the outer edges makes a dark weapon readable. Every glowing piece is its own part, so the game can make it pulse.
- Try with `--small` (512, 8 s), then once with 2048 (about 70 s).
- Metal needs something to reflect: dark in the gaps, bright on the edges. Eyes are glowing slits, never painted on.

## 4. Check, always
```bash
python examples/koi_blaster.py OUT --small
python kit/weapon_check.py OUT/KoiBlaster.glb --points Muzzle,Grip,Core
python examples/render.py OUT/KoiBlaster.blend OUT/views side,front,back,top,low,hero 10
```
Making-of, size next to a 5-stud figure, show picture: `examples/moonmoth_steps.py`, `examples/moonmoth_scene.py`. A page to turn it by finger, offline, one file: `python kit/turntable.py X.glb X.html "Title" "Subtitle" NODE_FOLDER` (three and esbuild from npm). Send it as a file, publish nothing.
The checker finds parts over 20,000 triangles, floating pieces, empty triangles, wrong axis, missing points, and shows the sharpness per part. Then look at every view yourself: patterns that look like something else, pieces poking through, colours bleeding.

## 5. Effects plan (one small module per weapon, same names for all)
`attach(model)`, `equip()`, `aim(on)`, `charge(0..1)`, `fire(hitPosition, hitNormal)`, `reload(seconds)`, `destroy()`. It only shows things. **The server checks distance, speed of fire and hits and decides the damage.** The camera kick comes back as numbers, so the game's camera stays the only owner. Fewer particles on weak phones.
A shot has five beats: gather (core brighter, fins fold in), snap (one bright frame at the muzzle), travel, hit (follows the surface), settle (fins swing out, core dim). Each moving part follows its own pivot.

## Lessons
- "Pointiness" in Blender marks every small piece as one edge and washed out the whole koi pattern: use the Bevel node.
- Three curved lines on a round plate look like a smiley: use short straight ones.
- The AgX view makes strong colours pale: use Standard for check pictures.
- Neighbouring scales at the same height cut into each other: lift every second one.
- Colour layers must have the same kind (`FLOAT_COLOR`) before joining, or the paint can get lost.
- A part with a black texture is inside out: Blender guesses the outside wrong on shapes that end in a point. The kit now turns them by their volume.
- Noise that is much finer along the blade than across looks like a barcode on steel. Keep it broad and weak.
- Wings must stay low where they enter the fur: bend them by the real distance from the root, not by the place in the grid.
- Picture with moonlight: a bright moon behind the weapon makes everything pale. Moon darker than white, strong light from behind, weak light from the front, glow 1.5.

Tested 2026-12-26 in Blender and, for the page to turn, in Chromium only. **NOT in Roblox Studio**: import, size in the hand and speed on phones are open.
