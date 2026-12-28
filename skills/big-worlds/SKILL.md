---
name: big-worlds
description: "Makes the maps of the user's three.js story videos BIG and complete instead of one small set: procedural town/city around the hero location with street grid, hundreds of instanced buildings, trees, parks, a skyline ring and horizon hills (city_kit.js makeWorld), plus rules for placing hero sets, camera sight-lines and fog so the background is never empty. Use whenever a new location or town is built, when shots look like a small island with nothing behind it, or when the user says the map should be bigger."
---

# Big Worlds

Problem it fixes: a hand-built set covers ~40 m; anything further away was empty grass and sky. Now every outdoor location is a full world.

## Build order (every outdoor episode)
1. **World first**: `const world = makeWorld({ center, radius: 160–220, style: 'town' | 'grey' | 'city', seed, clear: [{ x, z, r }] })`; `scene.add(world.group)`.
   - `clear` = circles where YOU build hero sets (plaza, school, house). The grid stays outside them.
   - Use the same style as the story mood (poor street → 'grey', cosy town → 'town', rich/modern → 'city'). Different districts = several makeWorld calls with different centres/styles.
2. **Hero set** inside the clear circle: Blender props + world_kit `building()` + life_kit.
3. **Horizon**: makeWorld already adds a skyline ring (R × 1.15–1.65) and hills (R × 2.3–2.9). Set `scene.fog = new THREE.Fog(skyColour, R * 0.7, R * 5)` and camera `far ≥ R * 7`; sky dome radius ≥ R × 6.
4. **Night**: `world.setNight(k)` lights ~45 % of the windows.
5. **Life** on top (living-worlds): birds over the town, smoke, cars on the grid streets, walkers on sidewalks.

## Camera rules
- Before rendering, check 4 directions from the hero spot: each must show buildings → skyline → hills → sky. If not, extend radius or add a district.
- Aerial establishing shot early in the video (the scale is a selling point now).
- Street-level shots look DOWN a street (vanishing point) — the grid gives depth for free.
- Streets are at multiples of `block + street` from the centre (default 34 m); put hero characters on sidewalks, not inside instanced houses.

## Performance
Instanced meshes: 1 draw call per floor type, so 500+ houses are cheap. Keep radius ≤ 250 with style 'town'; with 'city' ≤ 200 (tall buildings cast big shadows — the sun shadow box only covers the hero area anyway).

Demo: `video-studio/episodes/_styletest/scene.js` (first 5 s: aerial + street view).
- Encoding: always cap the bitrate (`-crf 22 -maxrate 8M -bufsize 16M`). Big detailed worlds otherwise produce 150 MB+ files that GitHub rejects (100 MB limit); 8 Mbit/s is plenty for TikTok/Shorts.

## A boss arena for Roblox, built from code (learned 2026-12-28)
Checked in a computer preview only, not yet in Studio.
- **One list of places for everything.** One script writes the pieces (GLB) and one table "piece, place, turn, size". The Luau builder and the preview both read that table. A test compares both positions, so the picture that the user sees is the arena that gets built.
- **Three shapes that come back everywhere** (for a raven lord: umbrella, raven, drop lantern) make a place feel designed. About 70 % quiet colour, 25 % second colour, 5 % bright accent.
- **Layers of depth:** fight floor, railing with small things, near roofs with chimneys, two or three rows of houses that get higher and simpler, flat silhouettes, moon. One landmark off the middle line.
- **Measure, do not guess:** nothing visible inside the fight circle, way in free up to 7 studs, wall closed all round except at the gate, highest floor stone below the height at which floor effects lie (otherwise the stones hide them), triangles per mesh, MB per file, number of parts.
- **Budget:** many parts, few different meshes. Spend triangles on what stands within about 60 studs. Turned balusters eat them first.
- **Night:** few real lights plus glowing windows. If light roofs look like snow under the moon, darken the roof picture, not the moon. A name sign needs its own small lamp on the side that players come from.
- **Every piece alone under the magnifier** (front, near). It found what the whole picture hid: a coil of rope with a gap, floating pillar caps, barrel hoops that were only a skin.
- Roblox drops glow pictures inside a GLB. Save them as separate files and list which mesh gets which.
- Last test: let the real recorded fight run inside the arena and look from the player's camera.
