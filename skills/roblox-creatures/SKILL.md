---
name: roblox-creatures
description: "Makes the user's OWN low-poly creatures, animals, monsters and bosses for Roblox games and Roblox-style videos: design prompt for a multi-view reference sheet, image-to-3D (or Blender-only modelling when free is needed), a 5-step Blender cleanup script (merge, decimate to N tris, flat palette colours, mirror, clean + smooth), rig + idle animation with few bones, FBX export and import into Roblox Studio with a studs look and neon glow parts. Scripts: video-studio/roblox/blender/creature_cleanup.py + creature_preview.py (run headless, also in cloud sessions via pip bpy). Use when the user wants a creature, pet, mount, boss or monster model for Roblox Studio, a game, or a 3D model cleaned up for Roblox."
---

# Roblox Creatures — own low-poly animals and bosses for Roblox

Method studied 2026-12-19 from a public tutorial pack (GitHub DM02Rbx/studded-animals: a kitsune and a stone rhino,
one .blend + PROMPTS.txt). **The pack has no licence** → we copy the METHOD only. Never put its models,
its kitsune design or its prompts' exact wording into the user's games or videos. Every creature here is our own design.

Checked quality of that pack (render previews): ~8,900 triangles, 20–22 bones, 10–12 s idle, 80–100 studs tall,
6 flat colours, mirror-symmetric, small separate "Glow" meshes → that is the target level.

## 1. The pipeline (always show pictures to the user before the next step)
1. **Design** — ask: what creature, which role (pet, mount, boss, enemy), how big in studs, mood (cute / scary / epic).
   Write an original design brief: silhouette first (one strong shape readable at 50 m), 1 signature feature
   (tails, horns, crystal back, rune collar…), max 6 colours with hex codes, symmetric, standing T/neutral pose.
2. **Reference sheet** (image) — prompt template in §2. Free: the user's ChatGPT/Gemini free images, or
   ask before anything with credits (Higgsfield `generate_image`, OpenArt). Show the sheet → wait for OK.
3. **3D model** — choose with the user:
   - **free**: model it in Blender with Python ourselves (like roblox/blender/make_fight_props.py): blocky/low-poly
     shapes, exact control, no cost. Best for Roblox-style creatures. For furry/spiky monsters use skill
     `shard-beasts` (shard_kit.py).
   - **AI 3D** (much better organic shapes, costs credits): cheapest tested = Higgsfield Rodin Gen-2.5 Fast text-to-3D,
     3 credits, very good result (see shard-beasts §4d). Also Meshy, Higgsfield `generate_3d`
     (`multi_image_to_3d` with 2–4 views of the sheet). ALWAYS state the price and get a yes first.
4. **Cleanup** — `creature_cleanup.py` (§3). Preview with `creature_preview.py`, show the user.
5. **Rig + idle** — ≤ 20–25 bones (spine 3–4, neck/head 2, 4 legs × 3, tail chain 2–3 per tail, jaw 1).
   Idle must feel alive: breathing on the chest (scale 1–2 %), slow head look left/right, weight shift,
   EVERY tail/ear/appendage moves with delay (follow-through, offset phase per tail), knees slightly bent.
   Loop length 8–12 s, first frame = last frame. Max 4 bone weights per vertex (Roblox limit).
6. **Roblox Studio** — §4.

## 1b. Face and surface rules for monsters
Full method: `get-references`, section 6b (MIT, flabagizza). Check every boss against this:
- Mouth corners down, a smile curve looks friendly. A few big fangs over the lip, short uneven teeth behind.
- Eye deep under a heavy brow. Horns grow out of swollen skin, nothing looks plugged in.
- Cracks are cut in, get thinner and fork. Glow only in few places on a dark body.
- Jaw, lids and brows are separate parts with the pivot at the hinge. Render awake, asleep, side and close-up.

## 2. Reference-sheet prompt template (fill in, keep our own design)
```
Professional 3D model reference sheet of ONE original creature, multiple views. Landscape 3:2,
plain dark charcoal background, small labels under each view (never on the creature).
STYLE: stylized low-poly 3D render, large flat-shaded facets, crisp hard edges, solid flat colours,
no texture, no fur strands, no gradients, no glow, no particles, no scenery, soft neutral light.
CREATURE: <body type, build, posture, attitude: e.g. ancient, imposing, final boss / cute pet>.
- <head shape, eyes, mouth>  - <legs/paws/claws>  - <signature feature, exact count, shape, gaps between parts>
- <markings: big, bold, angular — no thin lines>
COLOURS, only these: <name #hex> × max 6.
SYMMETRY: perfectly mirror-symmetric, head straight, legs side by side, neutral standing pose.
VIEWS (same creature, same scale, nothing cropped, views never overlap):
top row 3/4 FRONT, FRONT, BACK; middle row LEFT SIDE, RIGHT SIDE; bottom small: HEAD FRONT, HEAD SIDE,
<signature part>, PAW, COLOUR PALETTE.
```
Rules: no names/designs of existing franchises (no Pokémon names like "Ninetales", no copied mascots);
folklore creatures (kitsune, dragon, golem) are fine when the design is ours.

## 3. Cleanup script (tested 2026-12-19: 53,190 → 5,468 tris, recovered the exact 6 palette colours)
```bash
blender -b -P video-studio/roblox/blender/creature_cleanup.py -- raw.glb out/Fox --tris 7000 --colors 6 --height 20
# or with a palette: --palette F2ECE2,DADAE4,CB2244,8E1A2E,FCC43A,221C20   (--no-mirror for asymmetric creatures)
blender -b out/Fox.blend -P video-studio/roblox/blender/creature_preview.py -- out/prev
```
Steps in order: merge by distance → decimate to N tris → flat colours (from texture / vertex colours /
materials, k-means or given palette) → cut at X = 0 and mirror → dissolve degenerate + delete loose →
smooth by angle 30° → scale to `--height` studs (1 Blender unit = 1 stud), feet on Z = 0 → `.glb` + `.blend`.
- Colours must be sampled BEFORE decimating (the script does this). Too many shades? lower `--colors`.
- Front of the creature = −Y in Blender (same as make_fight_props.py). Mirror plane = X = 0, so centre the model first.
- Roblox refuses MeshParts over 20,000 triangles; aim for 3,000–9,000 per creature.

**Cloud session without Blender:** `python3 -m venv ~/bpyenv && ~/bpyenv/bin/pip install bpy` (Blender 5.3 as a
Python module, ~400 MB), then `~/bpyenv/bin/python creature_cleanup.py IN OUT …`. No GPU → previews use Cycles on CPU
(~4 s per picture at 700 px). Draco/meshopt warnings on GLB export are harmless.
**Safety:** a .blend from the internet can contain Python that runs on open. Open foreign files only with
scripts off (`use_scripts=False`, Blender's default "Auto Run Python Scripts" off) and check for text blocks first.

## 4. Into Roblox Studio
1. Blender: select the creature's collection objects (mesh + armature) → File › Export › FBX:
   "Selected Objects" on, "Add Leaf Bones" off, Apply Scalings "FBX All", default axes (Forward −Z, Up Y),
   "Bake Animation" on.
2. Studio: File › Import 3D (3D Importer) → Scale Unit **Stud** → check rig + animation in the preview → Insert.
   With the Studio MCP connected (laptop session), Claude can do the import and placement directly.
3. Glow parts: separate small meshes → Material **Neon** + colour. Never neon on the whole body.
4. Studs look: a MaterialVariant / texture with studs in Studio, not modelled in the mesh. Studs keep the same
   size in studs on every creature (so a small pet shows bigger studs relative to its body).
5. Animation: the imported idle becomes an Animation; publish it and play it with an AnimationController/Animator.
6. Test in Play mode: size next to an R6/R15 player, collisions (CollisionFidelity Box/Hull for big bosses), FPS.

## 5. For videos (three.js)
The cleaned `.glb` loads into our three.js scenes like the other Blender GLBs (roblox_kit.js / GLTFLoader);
use the creature's own idle or animate bones in code (dragon-motion / creature-craft tips for life-like motion).
