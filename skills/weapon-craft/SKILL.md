---
name: weapon-craft
description: "Designs and builds original fantasy weapons, blasters, staffs, tools and other hand items for ANY Roblox game in Blender by script (free): layered shapes, scales, fins, glow core, moving parts with pivots, painted textures in one atlas, attachment points, automatic check, living wings, tails and bodies with bones, Roblox scripts, own effects, a show film and a page to try it. Use for 'Waffe', 'Blaster', 'Schwert', 'Stab', 'Rifle', 'Tool', 'Item in der Hand', 'Skin für eine Waffe'."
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
- **Bones for soft parts:** `region(objs, "tail")` before `part`, then after `finish` `rig(done, {"Fore": dict(part=..., twin=..., path=[root, ..., tip])})`. Every wing, tail and antenna gets its own chain (`ForeUF1` = chain + Up/Low + Front/Back + number), skin included. A part that only turns stiffly needs no bones.
- **Everything that is no pair of wings** (fish, snake, dragon, whip, cloth): `spine(done, {"Spine": dict(parts=["Body", "Tail"], path=[...])})`. One chain may run through several parts, `mirror=True` makes a left and a right one, `region` moves only marked pieces. Example: `koi_blaster.py` (24 bones: body, back fin, side fins, barbels). The front half with the barrel stays stiff, else it cannot aim.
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

## 5. Make it live: wings, effects, film, page (example `examples/moonmoth_live/`)
- `moth.js` = movement, `fx.js` = effects, used by the film (`film.js`) AND the page to try it (`page.js`), so both always match. All in small fixed time steps with a seeded random, so several programs can render parts of one film at once (`render.mjs`, 4 parts, 468 pictures in 1080x1920 in about 3 minutes without a graphics card).
- Everything in one go: `sh examples/moonmoth_live/build.sh WORK_FOLDER NODE_FOLDER PYTHON` (needs Playwright for the pictures).
- **A real wing beat** (measured luna moth, facts from bioRxiv 10.1101/2024.07.07.602433): first half of the beat = push, body pitch 2 to 25 degrees, the body rises fastest right after the start of the push. Only the root is driven; the outer wing joints are springs that lag behind, the front edge leads (twist), the hind wing follows the fore wing, tails are five small weights in the air. Cold moths tremble before they fly: that is the wake-up.
- Order for a move: gather (light, ring, flakes run in), 0.1 s of nothing, cut in 0.3 s, trace stays, trace flies on, trace turns into something that belongs to the weapon (small moths).
- **The trace of the blade is a drawing of the weapon** (here a wing with hem and eye spots, `moonmoth_fxart.py`), laid along the real way of the blade, never a plain white arc.
- Everything is made of what Roblox has too: flakes = ParticleEmitter, tip lines = Trail, ring and crescent = flat mesh with picture, small moths = two cards, shards = parts.
- Page: `python kit/turntable.py X.glb X.html "Title" "Subtitle" NODE_FOLDER --page examples/moonmoth_live --picture wave=wave.png ...`. Test with phone and wide size and press every button.
- Before the long render: a sheet every 0.1 s for each fast part, full-size crops of joints, and a script that measures jumps, crossing tails and the biggest change between two pictures.

### Second example: `examples/koi_live/` (a fish that swims and shoots water)
- `rig.js` = soft bones for ANY weapon (`turn`, `spring`, `chain`), `water.js` = pond that mirrors, rings, drops, connected jet, `lotus.js` = flower that opens. `sh examples/koi_live/build.sh WORK NODE PYTHON`.
- **Swimming:** one wave runs from the head to the tail and grows on the way (head nearly still, tail tip a tenth of the length). Faster swimming = faster beat, not much wider. The body bends into the curve and leans, fins lag as springs and lie down at speed, barbels hang in the air.
- **A jet is one tube through bits of water that each fly on their own.** Aim it with the calm direction of the barrel, not with the shaking body, or the recoil bends the water into a zigzag.
- Recoil comes as a soft push of 0.09 s. One hard step whipped the tail 0.38 studs in a single picture; `check.mjs` finds this (jumps, swing, hits, height) in 10 s before the long render.

## 6. Roblox version (`roblox/`, read `roblox/README.md` first)
`LivingRig.luau` is general, `Moonmoth.luau` the example, server and client scripts are there, `pack.py` makes one file for Studio.
- **Test without Studio:** the real script runs in plain Luau with stand-ins, is compared bone by bone with the film, and its result is drawn in the browser. This found: a wide Trail has hard corners (now bent Beams), wings going through the arm (grip turned by 90 degrees), a Beam that blinked in its first picture because its Transparency was set too late, a charge sound that clicked when stopped (now it fades).
- The lint check must be read, not only the last line: a warning stopped the test script and the old pictures stayed. Look at the time of the files when a picture does not change.

### Plan for every weapon (one small module per weapon, same names for all)
`attach(model)`, `equip()`, `aim(on)`, `charge(0..1)`, `fire(hitPosition, hitNormal)`, `reload(seconds)`, `destroy()`. It only shows things. **The server checks distance, speed of fire and hits and decides the damage.** The camera kick comes back as numbers, so the game's camera stays the only owner. Fewer particles on weak phones.
A shot has five beats: gather (core brighter, fins fold in), snap (one bright frame at the muzzle), travel, hit (follows the surface), settle (fins swing out, core dim). Each moving part follows its own pivot.

## Lessons
- A gun shape seen from the front looks like a lamp on a stand: show it from the side or from behind at an angle.
- Blue light on gold turns green: use nearly white light near metal.
- Flat leaves with a low sun behind them blow out to white: high roughness, weak mirror.
- Mirrored water needs full size and `multisample: 4`, else the shore has steps. Hills all around, so every camera has a horizon.
- **Remove vertex colours before export**: three.js and Roblox multiply them over the finished texture.
- A tail that lies on the wing gets a dark box in the baked light. Let it start inside the wing with a pointed end and leave at the hem.
- Soft tails need a wall: keep every tail on its own side of the middle, else they pass through the grip.
- The blade is so fast that straight lines between two steps show corners: use a curve through the points and spread the picture by angle, not by time.
- A bright gap in a glow shader (1 - x*x below zero, then pow) makes huge white spots: clamp first.
- Trembling above 9 beats per second only flickers at 30 pictures per second.
- Own shaders look too dark when drawn straight to the screen: end them with `#include <colorspace_fragment>`.
- "Pointiness" in Blender marks every small piece as one edge and washed out the whole koi pattern: use the Bevel node.
- Three curved lines on a round plate look like a smiley: use short straight ones.
- The AgX view makes strong colours pale: use Standard for check pictures.
- Neighbouring scales at the same height cut into each other: lift every second one.
- Colour layers must have the same kind (`FLOAT_COLOR`) before joining, or the paint can get lost.
- A part with a black texture is inside out: Blender guesses the outside wrong on shapes that end in a point. The kit now turns them by their volume.
- Noise that is much finer along the blade than across looks like a barcode on steel. Keep it broad and weak.
- Wings must stay low where they enter the fur: bend them by the real distance from the root, not by the place in the grid.
- Picture with moonlight: a bright moon behind the weapon makes everything pale. Moon darker than white, strong light from behind, weak light from the front, glow 1.5.

Tested 2026-12-26 in Blender, for films and page in Chromium, for the Roblox scripts in plain Luau with stand-ins (no real phone). **NOT in Roblox Studio**: import, bones, size in the hand and speed on phones are open.
