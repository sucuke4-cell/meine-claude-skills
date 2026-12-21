---
name: roblox-vfx-flipbook
description: Draws and previews layered Roblox VFX with the White Layer Method in PhotoCraft. Use for pet flames, anime lightning, impact bursts, slashes, auras, reward reveals, or other tintable particle flipbooks and their Studio setup.
---

# White Layer Method

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Start with [the pet prompt](PROMPT.txt) and [the flame preview](assets/lion/lion.gif). The Eclipse Lion video is a WebGL look test. This pack includes the four white flame sheets, [the colored sheet](assets/lion/Solar.png) and the drawing code. The lion model, solar disc and 3D ribbons stay separate.

## Make the fire fit the pet

1. Identify the defining feature and look at it from the front and side. Use the mane, wing, fin or tail as a guide. A screenshot is enough for a concept. Get the actual rig before placing effects in Studio. Look for parts that move together and check whether the mane is merged into the body.
2. Keep a steady base of light. Pick several points along the moving feature. Keep the center of the face clear. For the solar flare, leave a gap near the front paws so the player can read the pose. Let loose sparks drift away independently.
3. Rebuild the flame with the commands below. For other animals, adapt the plume shapes to the silhouette and motion. Use the moving feather edge for petals or the back of a fish for a curling wave. Keep the four layers registered to each other. Check the seam from frame 16 to frame 1.
4. After approval, use the colored sheet for a lower emitter count or the white sheets for live tinting. For the solar palette, use #FF5520 glow at about 53% opacity, #FC3211 rim, #FFAB12 mid and #FFFBD1 core. For a continuous flame use looping playback at 24 fps with a common start frame. Stagger complete groups across the pet. Keep all four layers in each group synchronized. The one-shot example in the wiring guide is for hits.
5. Compare effects off and on from gameplay distance while the pet moves. Watch two copies for synchronized pulsing. Check close and distant views, keeping the defining feature visible at low detail.

Run from this skill folder in a fresh output directory. Drawing needs [PhotoCraft](https://github.com/storytold/photocraft) with photocraft-cli on PATH. The preview uses Python 3, Pillow and NumPy. Use the included GIF if you just want to see the result.

```bash
python3 scripts/lion_flame.py --name Corona --out out/lion
python3 scripts/flipbook_preview.py out/lion/layers --loop --out out/lion-preview
```

## Bonus lightning examples

The lightning example uses two separate drawings. [Bolt](assets/bolt/bolt.gif) crackles during the charge. [Starhit](assets/starhit/starhit.gif) flashes on contact and opens into a broken ring. The traveling 3D bolt, scenery, lighting and camera motion are separate parts of the showcase.

## Get a first preview

Open the two GIFs to see storm, fire, poison and void side by side. The original white PNGs are under each effect's `layers/` folder. You can use these immediately. For a different palette, edit a working copy of `PALETTES` in the preview script. Keep the originals.

Run from the folder containing this file. Use a fresh output directory each time. Previewing PNGs uses Python 3 with Pillow and NumPy. Drawing new sheets also uses [PhotoCraft](https://github.com/storytold/photocraft) with `photocraft-cli` on PATH. The drawing scripts accept `--cli` with an absolute executable path. Tested with PhotoCraft 0.23.1. If setup is missing, show the included GIFs and explain what is needed before drawing.

```bash
python3 scripts/flipbook_preview.py assets/starhit/layers --out out/hit-preview
python3 scripts/flipbook_preview.py assets/bolt/layers --out out/bolt-preview
```

## Draw the motion

1. Pick the action the player should notice. For lightning, change the branches every two frames, flash on contact, then open the burst into a hollow ring. Start the streaks at that ring as it expands. Let them travel outward and disappear.
2. Build four white-on-transparent sheets. **Glow** is a padded blur. **Rim** defines the silhouette. **Mid** fills the inset body. **Core** is the thin, hottest highlight. Keep identical registration across sheets. Tint at preview time and in Studio.
3. Draw 16 poses in reading order on each 1024×1024 sheet. Each cell is 256×256. Leave the outer 4 px of every cell transparent on all sides. Allow another three blur radii around glow geometry. Hide the background before export.
4. Use code to draw the shape of each frame. For new effects, copy the closest script into a working folder with its sibling imports. Keep the PhotoCraft driver and change the geometry and timing. See [drawing notes](references/drawing.md) for slash, impact, reveal and loop recipes.
5. Render the tinted sheet and animated GIF. Check each of the four lines in the edge report for zero alpha. Inspect the animation for clipping, flat ends, halos, off-center layers and a weak impact. Fix any failures and show the user the tinted preview before any upload or Studio change.

### Rebuild the lightning textures

```bash
python3 scripts/hero_set.py --only bolt --out out/demo
python3 scripts/hero_set.py --only starhit --out out/demo
python3 scripts/flipbook_preview.py out/demo/bolt/layers --out out/demo/bolt/preview
python3 scripts/flipbook_preview.py out/demo/starhit/layers --out out/demo/starhit/preview
```

Each drawing command exports an editable PhotoCraft document and four PNGs. Each preview writes `palettes_sheet.png` and `palettes_anim.gif`. The GIF approximates the colors. Check the actual scene lighting in Studio.

## After approval

Confirm the intended test place and asset owner. Follow [Roblox setup](references/roblox-wiring.md) for the emitter example, daylight settings and timing checks. Use four aligned emitters per effect. Trigger each group together. For lightning, the charge and the contact burst happen at different times. Compare a first hit with repeated hits, in daylight and in the intended lighting. Report what you verified and leave publishing to a separate request.

Credit to [yorusdevs](https://www.youtube.com/watch?v=7VQpF5ERE0M) for the layered drawing technique. Other influences include Egor for impact and reward timing, Yelik Dev for loose particles and Good Good 3D for [optional Blender effects](references/blender-and-bake.md).
