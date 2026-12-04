---
name: mood-skies
description: "Makes the time of day and the place readable at a glance and kills empty backgrounds in the user's three.js story videos: night skies with a big cratered moon + halo, thousands of twinkling stars (some coloured, some with cross-sparkle), a faint milky way, moonlit cloud streaks and shooting stars (sky_kit.nightSky); forest walls of jagged needle pines right at the clearing edge (treeWall) and layered forest/hill/mountain silhouettes all around the horizon (horizonRing), so a low camera never sees a flat green or empty plane behind the hero. Includes the checks to find WHAT fills a background (pick.mjs). Use for every exterior scene, always for night, forest, village and spooky scenes, and whenever the user says the background is empty, plain, just green, or that you can't tell it is night."
---

# Mood Skies — the sky and the horizon tell the story

Tools: `video-studio/shared/sky_kit.js` (nightSky, horizonRing, treeWall), jagged-needle `treePine` in world_kit, `shared/pick.mjs`. Test scene: `episodes/_nightsky`.

## Why (user feedback, 2026-11-29)
- "You should see immediately that it's night — a moon, many little stars, small details so the mood is there."
- "In the witch video there was no forest background, just a green background — that doesn't go over well. I always want the details in there."
Root cause found with `pick.mjs`: the green wall behind the witch's hut was (1) the huge flat-green pyramid roof of the hut and (2) giant green horizon-hill blobs of the NEIGHBOUR village 300 m away (makeWorld hills reach ~2.5× its radius) — not the forest.

## Rules
1. **Every night exterior gets `nightSky()`** — moon (often in frame for the establishing shot), stars, milky way, moonlit clouds; add `shooting: t` for a magic beat. Call `nsky.userData.update(t, camera)` each frame and hide it inside.
2. **Every exterior has a real backdrop at 3 distances:** near = props/hero set, middle = `treeWall` (2–3 rows of real trees, 1–3 m outside the clearing, gap where paths/cameras go), far = `horizonRing` (forest/hills/mountains silhouettes, fog-tinted per layer). A low camera must see trees/houses/hills against a detailed sky — never a flat colour.
3. **Two locations in one scene file:** turn off `makeWorld({hills:false})` on the neighbour or move it ≥ 6× its radius away — its horizon hills will invade the other set. Use a `horizonRing` per location instead.
4. **Big single-colour surfaces get texture:** roofs (`TEX.roofTiles`), trees (jagged needle tiers, not smooth cones), ground (cobble/forest floor). A flat-coloured large mesh in a close shot reads as "nothing".
5. **9:16 sky = 40 % of the frame — keep it LIGHT enough** (lesson dragonegg1, contrast_check): top colour `#3a7ad8` rendered as deep dark blue and the whole frame had no highlights (90 % luma 75–100 → qa "flat contrast 100"). Day sky top ≥ `#6aa6ee`, bottom warm/pale (`#ffe2c4`); night: moon + lit windows/lanterns in frame give the highlights. Tested: lighter sky + `rig.punch` raised the contrast spread by +12 … +27 per shot without overexposing.
6. **Day skies too:** big `cumulus()` clouds (prop_kit), warm sun glow at golden hour, tinted clouds for emotional beats.
7. **Debug the background, don't guess:** `node shared/pick.mjs <ep> <t> x,y` names the mesh under any screen point (Points/sprites skipped).

## Checklist (every exterior)
- [ ] Night: moon/stars visible in at least the establishing shot; day: clouds.
- [ ] Middle distance: tree wall / houses / fences, no bare plane.
- [ ] Far: horizon ring, nothing from a neighbouring set invading.
- [ ] Low-angle shots checked: no flat green or flat sky filling > 30 % of the frame.
- [ ] `contrast_check.py` on the preview: every scene ≥ 110; "no highlights" → lighter sky / lit windows / moon.

Related: `creature-craft` (readable darkness, bright_check.py), `object-craft`, `big-worlds`, `living-worlds`, `fine-details`.

## Northern lights (penguin1, 2026-12-04)
`aurora({ center, radius: 200–300, height: 140, colors: [0x3affa0, 0x8a5aff] })` from sky_kit, `.userData.update(t)`. Needs an OPEN sky: keep
mountains far (z −400+) and low (h ≤ 80) or they fill the frame as dark walls. Night snow must be darkened (0x7a88a8) or the night lift
turns it white.
