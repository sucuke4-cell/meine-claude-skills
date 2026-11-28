---
name: motion-graphics-styles
description: "Library of 20 visual/motion styles (particles, liquid morph, holographic, neon glow, wireframe 3D, glassmorphism, kinetic type, isometric, clay 3D, ASCII, gradient mesh, comic book, split-flap, retro VHS, halftone, Bauhaus, pixel art, blueprint, art deco, neo-brutalism) translated into when and how to use each one in the user's three.js story videos, thumbnails and title cards — with ready shader passes and HTML overlays in style_kit.js. Use when a video, intro, flashback, dream, reveal, title card, thumbnail or transition needs a special look, or the user asks for new animation/graphic styles."
---

# Motion-Graphics Styles (20 styles → story tools)

Source: a viral list "20 Claude animation styles" (Particles … Neo-brutalism). For a STORY video a style is never decoration — it must mean something (memory, dream, danger, game, reveal). Tool: `video-studio/shared/style_kit.js`.
- Screen styles: `const style = addStylePass(composer, W, H)` once, then every frame `style.set('vhs' | 'comic' | 'pixel' | 'blueprint' | 'hologram' | 'neon' | 'ascii' | 'clay' | 'sepia' | 'none', amount, t)`. Fade amount 0→1 over ~0.15 s on a cut.
- Overlays: `splitFlap()`, `kineticTitle()`, `card(id, 'bubble'|'panel'|'glass'|'brutal'|'deco', html, t, t0)`, `gradientMesh()`, `wireReveal(obj, k)`; call `hideOverlays()` at the top of every frame.

| # | Style | Looks like | Use it in our stories for | How |
|---|---|---|---|---|
| 1 | Particles | many tiny glowing points | magic, energy, memories rising, money/words flowing | life_kit `motes()` / `smoke()` with bright colour, bloom 0.5 |
| 2 | Liquid morph | shapes melt into each other | transitions between worlds, dream start | crossfade + scale/blur in CSS on the canvas (0.4 s), or sphere scale wobble |
| 3 | Holographic | cyan scan lines, rainbow edges | future, sci-fi rule, "the system" talking, phone screens | `style.set('hologram')` |
| 4 | Neon glow | dark + bright glowing colours | night city, nightclub, villain lair, arcade | `style.set('neon')` + bloom 0.8–1.0 + `world.setNight(1)` |
| 5 | Wireframe 3D | glowing grid lines of objects | scans, X-ray, "building" an object, hacker/computer view | `wireReveal(obj, k)` |
| 6 | Glassmorphism | frosted blurred glass cards | phone notifications, app UI, stats pop-ups | `card(..., 'glass', ...)` |
| 7 | Kinetic type | words fly/drop in rhythm | hook titles, end question, chapter titles | `kineticTitle(id, words, t, t0)` |
| 8 | Isometric | 45° top-down miniature view | maps, "how the town works" explainers, plans | orthographic-ish: fov 20–25, camera far at 45°/35° |
| 9 | Clay 3D | soft rounded plasticine | cute/kid stories, cosy flashbacks | `style.set('clay')` + rounded avatars |
| 10 | ASCII art | picture made of characters | hacker, glitch in the matrix, computer rule | `style.set('ascii')` (short!) |
| 11 | Gradient mesh | moving colour blobs | title cards, end screens, thumbnail backgrounds | `gradientMesh(id, t)` |
| 12 | Comic book | ink lines, halftone dots, panels, bubbles | funny moments, shocked reactions, "meanwhile…" | `style.set('comic')` + `card('bubble')` / `card('panel')` |
| 13 | Split-flap | airport board digits flipping | counters (words, money, days, seconds left) | `splitFlap(id, value, t, t0)` |
| 14 | Retro VHS | wobble, colour fringe, noise | home-video flashbacks, old memories, "years ago" | `style.set('vhs')` |
| 15 | Halftone | newspaper dot print | news reports, old photos, posters in the world | `style.set('halftone')` |
| 16 | Bauhaus | bold circles/squares, primary colours | design of title cards, thumbnails | HTML card with geometric shapes (red/yellow/blue) |
| 17 | Pixel art | big pixels, few colours | video-game rules, "level up", retro game world | `style.set('pixel')` |
| 18 | Blueprint | white lines on blue grid | plans, secret maps, how a machine works, heist | `style.set('blueprint')` |
| 19 | Art deco | gold lines, elegant symmetry | rich people, 1920s, luxury, gala | `card(..., 'deco', ...)` + gold materials |
| 20 | Neo-brutalism | flat colours, thick black borders, hard shadows | labels, lists, stickers, thumbnails, "facts" | `card(..., 'brutal', ...)` |

## Rules
1. One special style per moment, max 3 different styles per video. The main story stays in the normal look.
2. Every style needs a story reason (memory → sepia/VHS, system → hologram, plan → blueprint, joke → comic).
3. Style switches happen on a CUT or with a 0.15–0.3 s fade, never in the middle of a sentence.
4. Readability first: captions stay normal (outside the pass) and inside the safe zone.
5. Test the style on a 1-fps sheet: faces must stay readable (no pixel/ASCII on emotional close-ups).

## Part 2 — 20 more styles (2026-11-28) and where they fit
| Style | Use it for | How |
|---|---|---|
| Raymarch 3D | — (too heavy for our renderer) | skip |
| Infinite zoom / Starfield warp | time jumps, "years later", entering a dream or a screen | `style.set('warp', sin(u·π))` over 0.6–1 s, cut in the middle |
| Fluid sim / Ink in water | soft transitions, memories dissolving | `inkWipe(id, t, t0)` |
| Kaleidoscope | dreams, magic, confusion, hypnosis | `style.set('kaleido')` (short) |
| Aurora | magical nights, wonder | life_kit `aurora()` in the night sky |
| Volumetric light | church/forest/attic light shafts, revelations | `style.set('rays')` + `style.light(x, y)` at the sun/window |
| Origami fold / 3D card flips | page-turn chapter changes, "meanwhile" | `cardFlip(renderer.domElement, t, t0)` — swap the scene at the midpoint |
| Ribbon trails | magic, a thrown object, a flying light | life_kit `ribbon(pathFn)` |
| Magnetic dots / Flow field / Particles | energy, wishes, words or money flowing toward someone | life_kit `flowDots(n, area, { attract })` |
| Voxel | our block characters already are this look | — |
| Matrix rain | simulation, hacker, "the town's system" | `style.set('matrix')` |
| Topographic | maps, plans, "the whole valley" | `style.set('topo')` |
| Stained glass | church, legends, a hero remembered, a memorial | `style.set('stained')` |
| Cel-shaded | comic-book/anime episode look | `style.set('cel')` |
| Ink outlines | the "painted toon world with black ink" look of top cartoon channels | `style.set('ink', 0.8)` for a whole episode |
| Sumi-e brush | old legends, ancient times, calm sad moments | `style.set('sumie')` |
| Chalkboard | explaining a rule or plan, school | `style.set('chalk')` |
Comic stickers ('???', 'ZZZ', '!', '1 HOUR LATER') come from hud_kit `sticker()`.

Demos: `video-studio/episodes/_styletest/scene.js` (big world + 8 styles) and `_styletest2/scene.js` (Part 2 styles, aurora, trails, flow dots, stickers, safeCam).
