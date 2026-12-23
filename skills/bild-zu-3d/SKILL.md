---
name: bild-zu-3d
description: Turns ONE picture of an object (umbrella, sword, staff, bottle, chest, helmet, tool, prop, item icon) into a complete, real 3D object in Blender that looks right from every side, plus a turnable HTML page (front/side/back/top/under, zoom, works offline), a render from the picture's view, .blend and .glb. Use whenever the user sends a picture of an item and says "mach das in 3D", "bau das nach", "3D-Modell aus dem Bild", "von jeder Seite", "wie ChatGPT", or wants an item icon to become a real object. For characters/animals with a face, or a finished Roblox upload, use make-model (vault) and take the all-sides rules from here.
license: MIT
---

# Bild zu 3D

The user's rule (2026-12-23): **a picture shows one side, but the object has all sides.** The first lava umbrella copied only the
front like a stage set (thin half on the front, improvised back). The user rejected it: "du hast nur den Aspekt übernommen und kein 3D daraus gemacht". 
Never hand over a model that was only checked from the picture's view.

## 1. Understand the object before measuring
Write down, in a few lines:
- **What is it and how does it work?** (An umbrella is round and has a pole in the middle, a sword has two equal faces, a chest is a box with a lid, a wheel turns.)
- **Its symmetry**: round around an axis, N-fold (8 ribs, 6 claws), left/right mirrored, front = back, or one-off part. The picture shows
  perhaps 3 of 8 ribs: build all 8.
- **Part list** with, for each part: shape family (turned, swept beam, horn/hook, skin between bones, faceted block, gem), where it sits,
  what it is attached to, and what its hidden side looks like.
- **Camera**: usually slightly from above. Find `pitch` with a repeated part: if tips at the side and tips at 45° have the same real height, the nearer one
  appears lower by `depth * sin(pitch)`. Small sideways shift of front parts against the axis gives `yaw`.

## 2. Measure
`python kit/grid.py picture.png out 340,20,930,420 ...` makes zoomed crops with a pixel grid. Read coordinates of silhouettes, kinks, cracks, colours
from them. 2–4 crops are enough. Pixels are for measuring only; depth comes from step 1.

## 3. Build (copy `examples/lava_umbrella.py` or the short `examples/potion.py`)
Run: `blender -b -P my_object.py -- sheet:0,1,2 out 450 14`. Helpers in `kit/photo3d.py`:

| Need | Helper |
|---|---|
| picture pixel + depth → 3D point | `start(yaw, pitch, cx, cy)`, `P(x, y, depth)`, `mid(y, depth)` |
| round part | `turned` (around the Z axis) |
| rib, blade spine, claw, beam | `sweep` (path + cross section + size per point) |
| horn, tail, hook with glowing cracks | `lava` |
| any solid through sections | `loft`; faceted block by hand: `obj` with `mirror=True` |
| the other side | `mirrored` |
| cloth / wing between bones | `skin()` in the umbrella example: one surface all the way round, with thickness, scalloped edge |
| part lying on a curved surface | `ground` / `seat` in the example: its walls run back until they touch, so nothing floats |
| materials | `mat`, `painted` (stone that is lighter on top), `glowpaint`, `hotrock` |

Rules:
- Closed solids with real thickness. No flat cards, no open backs, no painted-on parts.
- Repeat parts around the axis by loop (`for a in RIBS`), never by copying the front.
- Every part touches or enters its neighbour. Look for floating parts in the side view.
- Hidden sides follow the same style and the same amount of detail as the front.
- `LITE=1` builds the light version (page, GLB), without it the fine one (render).

`examples/umbrellas/` holds nine more umbrellas (`bash run.sh "lotus moor" front 600 12`) and `parts.py` with ready pieces: petal, gear, dome, skin, fur/ice shards, hook, eyes, chain rings.

### What makes it look good (learned by comparing with ChatGPT's umbrella, 2026-12-23)
- **Dark stone and metal**: some metal (0.4 to 0.6) and roughness about 0.3, plus rim lights. The light then draws the edges by itself; keep the edge
  material only slightly lighter than the stone. Bright painted edge lines look like a wireframe. Parts that face up and forward need the darker stone.
- **Glow brighter than white** (strength above 1, strong red, little green, almost no blue) with a low-gloss surface. It becomes saturated orange instead of pale.
- **Paint the shadow**: glowing cloth gets darker right beside every bone and stays bright at the hem. Without it the bones look pasted on.
- **Faceted plates** in three steps: outer rim, bevel, slightly raised face. Overlap several plates like armour.
- **Work in quick rounds**: 14 samples and small pictures while shaping, the big render once at the end. `aim(..., fit=True)` frames any size.

## 4. Check from all sides (always, before showing anything)
Render the 8 views in 2–3 parallel Blender runs (`sheet:0,1,2`, `sheet:3,4`, `sheet:5,6,7`), then
`python kit/sheet.py out sheet.jpg picture.png`. Look at the sheet and answer:
1. Front: same silhouette, proportions and colours as the picture?
2. Side: does it have a believable depth, or is it a flat plate / does something stick out too far?
3. Back: as finished as the front?
4. Top and under: round where it must be round, all repeated parts there, nothing poking through, no holes?
5. Diagonal: does every part sit on something?
Fix and repeat until all five are yes. Compare details with crops of the picture at the same scale. Usual faults: bones too thin, too much yellow in glow,
upward stone too light, corners poking through the skin from below.

## 5. Deliver
- `LITE=1 ... -- page name.html`: **always give the user this turnable page** (one file, offline, mouse and finger).
  Photograph it once (headless Edge/Chrome) to be sure it works and matches the Blender colours.
- `-- picture name.png 2048 48` (also saves the .blend; about 4 minutes on the laptop, run in background) and `LITE=1 ... -- glb name.glb`.
- Say honestly which sides were invented, because the picture does not show them.
- Roblox: one mesh may have at most 20,000 triangles. The GLB (corner colours, often 60,000) must first be reduced or split and glow parts
  need Neon. Ask before anything goes into the game.

## 6. Light game version (Roblox)
In `examples/umbrellas/`: `blender -b -P game.py -- lotus game` makes one mesh of about 7,500 triangles with a baked 1024 colour picture, a glow picture and
proof views in `game/`; `pack.py` puts all ten into one GLB; `icon.py` (on a saved .blend) and `iconfix.py` make shop icons; `gsheet.py` puts light and fine version side by side.
Learned on 2026-12-23:
- Loose bits (sparks, drops) vanish or eat triangles when reduced: leave them out (`DROP`) and add particles in Roblox.
- Compare front, back and below with the fine version before uploading, then check in Studio which way the face looks.
- **Use `MeshPart.TextureID` for the colour, not a SurfaceAppearance.** Many new SurfaceAppearances hit Roblox's texture pack limit (429) and the console warns that
  the textures may not be visible in game. A small PointLight in the object's colour replaces the glow mask.

## If the user also shows another AI's 3D file
On this laptop ChatGPT (Codex) keeps its work in `Documents/Codex/<date>/<chat>/work` (scripts) and `outputs` (results). When the user wants to know how it
did something, read the build script there. Read only: change nothing, and never open `~/.codex/auth.json` or other logins.
Look at it from all sides and learn the idea (which symmetry, which parts). Build from the picture with own measurements; do not copy its mesh data.
