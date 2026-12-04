---
name: fine-details
description: "Adds the small details that make the user's three.js story videos look rich and alive instead of basic: strand hair (tapered curved locks with sheen instead of blocks), ears and shoe soles on characters, fur, muzzle, collar and eye shine on animals, multi-scale surfaces (grass with blades, clover and flowers; asphalt with cracks and patches; sidewalk slabs with stains; brick, siding with dirt at the base, plaster with rain streaks, tiled roofs), grass tufts and ground clutter, plus a lively colour grade (contrast S-curve, vibrance, warm-highlight/cool-shadow split toning, sharpening) and a QA check for dull colours. Use whenever characters, animals or places are built, or the user says something looks too basic, blocky, plain, flat, dull, grey or 'dead'."
---

# Fine Details

Tools: `video-studio/shared/detail_kit.js` (hair, textures, grass, clutter), the grade inside `world_kit.setupComposer`, and `shared/qa.py` (colour check).

## 1. Characters
- **Hair** is built from many tapered, curved locks (`buildHair`, used automatically by `makeBlockAvatar`): a soft superellipsoid shell (rounder and slightly bigger than the block head, never a box) cut along an organic hairline with pointed bangs, silhouette tufts that break the outline, 14–80 locks on top, physical material with sheen. Options: `bangs: 3` (points on the fringe), `shell: { round, size, cy }`. A straight hairline or a box-shaped silhouette = still blocky → add bangs/tufts. Locks are round tubes flattened only along the direction away from the head (never twisted ribbons — those render as glitchy shards); strands come from a soft groove bump map, not thin high-contrast lines (they shimmer). Pulled-back styles (slick, ponytail, bun) get no outward tufts. Swoop has a sculpted quiff for height. Shell and locks share ONE hair material (same colour, sheen, grooves; strands run crown → down on the shell) so it reads as one hairstyle, never two layered kinds of hair. Always check hair in an extreme close-up still before rendering. Styles: swoop, slick, curly, bob, long, ponytail, bun, pixie. Options: `hair: { style, color, thick: 1.5, tie: 0xe8405a }`; `blocky: true` = old look.
- Rules: hair colour never pure black (use 0x1a1010 / 0x2a1a10 so the sheen shows); give each main character a hair colour that differs from the others; long hair hides ears automatically.
- Every avatar now has **ears** (with inner shade) and **shoes with a sole, a toe cap and laces** (`sole:` colour option).
- Faces: 20+ expressions (see story-shorts-playbook). Freckles/lashes/beard/mustache options add identity.
- Clothing: shirts already have seams and fabric grain; add ONE accessory per main character (backpack, scarf, chain, glasses, belt) — not more.

## 2. Animals
- `dog(color, seed, { belly, collar })`: fur texture (directional strokes), lighter belly and muzzle, glossy nose, eye shine, collar with a gold tag. Same rules for any new animal: two-tone fur, eye highlight, one accessory.

## 3. Ground and walls — the 3-scale rule
Every surface needs **macro** variation (big soft colour blotches), **meso** detail (cracks, patches, slabs, stains, clover, flowers) and **micro** grain. A flat colour or a single repeating pattern reads as "basic".
| Surface | Use |
|---|---|
| grass | `TEX.grass(base)` (world_kit `ground(…,'grass')` uses it automatically) + `grassTufts(n, area, { keepOut, flowers })` near the camera |
| road | `texMat(TEX.asphalt(), …)` — cracks, patches, oil spots |
| sidewalk | `texMat(TEX.sidewalk(), …)` + a kerb box + `scatter(n, area, { flat: true })` leaves/pebbles |
| walls | `building({ …, wall: 'siding' / 'brick' / 'plaster' })` — siding has board shading and dirt at the base; plaster has rain streaks |
| roofs | tiled automatically (`TEX.roofTiles`) |
| big city | city_kit façades have window sills and street grime |
- Edges sell realism: kerbs, door steps, window sills, a darker band where wall meets ground, gutters. Add them near the camera.
- Detail goes where the camera looks: near ground and the walls behind the characters get the most; far skyline stays simple (fog hides it).

## 4. Colour that lives
- The composer grade is ON by default (`setupComposer(…, { contrast: 0.16, vibrance: 0.38, split: 0.5, sharpen: 0.35 })`): S-curve contrast, vibrance (lifts dull colours more than strong ones), warm highlights + cool shadows, light sharpening. Tune per mood: horror → vibrance 0.1, contrast 0.25; cosy → split 0.7.
- Hero colours: each main character owns one strong saturated colour; extras and walls stay calmer so the heroes pop.
- Never grey-on-grey: even a "grey poor street" gets warm window light, a coloured door, a red mailbox.
- Shadows should be cool (blue/violet), never brown/black mud; keep a fill light near the camera so faces stay readable.
- **QA**: `python3 video-studio/shared/qa.py out/<name>.mp4` reports median saturation and contrast spread and fails on dull (< 22) or flat (< 110) footage. Measured: our earlier videos 20–30 / 113–137, the new grade + details 33–44 / 134–156.

## 5. Checklist before rendering (close-ups first)
1. Hair: strands visible, sheen visible, not one colour block?
2. Ears, shoe soles, one accessory per hero?
3. Ground near camera: blades/flowers/cracks/leaves — no flat colour?
4. Wall behind the subject: texture + trim + dirt band?
5. Colour: does the hero colour pop against the background? Shadows cool, not muddy?
Demo: `video-studio/episodes/_detailtest/scene.js` (old vs new hair, 8 hair styles, street, grass, dog).

## Lesson meme1 (2026-11-30): grass tufts hide small characters
- `grassTufts` blades are ~0.4 m tall: with a pet-sized hero (block cat, scale 0.2) and a low camera they covered the face in every shot. Put tufts only along walls/fences/the sidewalk edge, never on the open lawn between the camera and a small character.

## Shirtless block bodybuilder (chad2, 2026-12-04)
- `makeBlockAvatar({ shirt: 'bare', color: skin, sleeve: skin, muscles: 1.5, muscleColor: skin })` = drawn pecs, six-pack, obliques, back lines. Add 3D pec plates + delts + traps (RoundedBox, glossy skin) for relief under hard light — but no 3D ab plates on top of the drawn abs (doubled six-pack).
- A face-decal beard disappears under a hard top/side key in B&W: build the beard as dark 3D blocks (jaw strips + chin/jaw block below the mouth).
- Block materials are matte: the same B&W edit needed ≈ 3.5× the light of the glossy marching-cubes chad (chad1), plus hemi 0.35–0.6.
