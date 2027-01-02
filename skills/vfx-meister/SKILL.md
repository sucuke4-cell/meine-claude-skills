---
name: vfx-meister
description: "Learns Roblox VFX from finished files and gets better every round. Five jobs: (1) LEARN a .rbxm effect the user sends; (2) COPY one 1:1 or in another colour, size or phone version ('mach die Angel Aura in Lila'); (3) CREATE an own effect from building blocks with our own pictures ('mach mir eine Feuer-Aura, ein Portal, einen Treffer'), auras in rarity levels (rare to secret), phone versions, and repair glaring ones ('zu grell'). (4) DIRECT a cinematic move (cutscene ultimate with camera, hero, impact frames) or rebuild one from a reference VIDEO. Use whenever the user sends .rbxm VFX files or VFX videos, wants an effect like one of them, wants a new aura, portal, storm, black hole, spell or hit effect, says an effect looks weak, or says 'VFX üben', 'lern daraus'. (5) FILM: invent and build a whole cinematic sequence of 20-60 s with an own idea, as real Roblox code and as a film ('mach sowas in der Art', 'mach mir eine Animation', 'Zwischensequenz', 'die Welt zerbricht')."
---
# vfx-meister – learn, copy, create, improve

**No advertising:** no Discord, links, "made by" or foreign names in the scene, in object names, descriptions or the final message (user rule, 2026-12-28). A credit only where a licence demands it, in the README.

The user (beginner, German, on the phone) wants this skill to grow until the effects are really good. So **every use ends with the improve loop**.
Read `references/lernbuch.md` first (open weak points, what the user liked), then only the job you need. Tools: `T=roblox/vfx-kit/tools` (details: `$T/README.md`).
Luau tools (`luau`, `luau-compile`, `luau-lsp`) come from the luau-lang/luau and JohnnyMorganz/luau-lsp releases on GitHub; put them in one scratch folder.

## Template library
240 community effects with numbers, colours and picture sheets: private vault `Assets/VFX Vorlagen/Sammlung/VFX Sammlung.md`. Look there first for a reference of the asked kind; read one with rbxm_read. No licence: learn and rebuild with own pictures, never copy files or texture ids into this repo.

More numbers: 1188 data sheets (every layer with colour, size, timing) and 75 numbered pictures in the private vault `Tools/vfxmith-datenblaetter/` (`suche.py "ice slam"`, `suche.py --zeig <id>`, note `VFX Bilder.md`). Same rule: learn, never copy.

**Fresh cloud session:** `bash $T/setup_cloud.sh <work>` (checker, types, recordings, all pictures). **With figures, in this order:** `python3 $T/preview/bodies_check.py <moves>.body.json` -> `bash $T/preview/effect_film.sh sheet ...` -> `phone ...` (counts the parts) -> `final ...` -> open the `_lupe.jpg` it makes (every picture around the hits). Do not write these helpers again.
**After writing a Luau effect without figures:** film the code itself with `$T/preview/record_effect.py <Name> <luau> rec.js 2 $T/preview/directors/ice_slam.js`, then `$T/cine/render.mjs`; look at evening, day (`DAY=1`) and phone (quality 1) before showing it.

**Before writing any emitter, beam or screen effect as Luau:** read `references/roblox-messwerte.md` (Size is half the side, RotSpeed runs backwards, what bloom does, no stutter). Not checked by us yet.

## Safety check for any downloaded Roblox file (before anything else, never open it in Studio first)
`python3 -I $T/vfxmith/vfx_catalog.py <folder> <out>` and look at `suspicious` in `files.json`; then read the scripts as text (`$T/vfxmith/rbxdump.py <file> --scripts <dir>`). Typical backdoor: a script named Fix, Welding or LoadCharacter
hidden inside a rig, code below hundreds of blank lines, `require(<number>)`, `getfenv`, webhooks. "SaveInstance" or "Decompiled" in a script = stolen from a live game: leave it out. Best: take only the effect parts, no scripts. "effects 0" with many scripts = the effect is built by code: read the timeline module instead.

## 1. LEARN a file the user sends
```bash
bash $T/learn.sh file.rbxm <work folder> <luau folder> "r=10"
```
1. Read `<Name>.scripts.txt` completely. Anything that loads code by id, sends data or sells something → tell the user, do not install.
2. Look at `<Name>.jpg`. Too far or cut off → play again with `r=`, `at=x,y,z`, `yaw=`; black effect → `bg=190,196,206`.
3. Read `<Name>.dig`. Ask: which 3 layers carry the look? What does it do that our blocks cannot? Which picture type do we lack?
4. New trick → one line in `references/pro-effects.md` (technique only, no names of makers' textures or ids). Better: put it into a block of `vfx_recipe.py` or draw the missing picture in `make_textures.py`.
5. File, Luau and one picture → private vault `Assets/VFX Vorlagen/` + a row in `VFX Vorlagen.md`. Rights are unclear unless a licence is there: never into this public repo.

## 2. COPY ("genau so", "in Blau", "fürs Handy")
Original from the vault → `$T/vfx_to_luau.py` with `--hue --scale --mobile --only` → `$T/verify_luau.py` with the same options → play the `--json` model → show → OK → Studio.
Say once that rights must be cleared before a game with a copied effect is published.

## 3. CREATE an own effect
1. Turn the wish into: feeling, ONE colour + dark, purpose (aura = loop, hit = burst), size. Look at the nearest example in `examples/`.
2. Write a recipe and build it:
```bash
python3 $T/vfx_recipe.py my.json my_model.json --tex tex && python3 $T/vfx_score.py my_model.json
node $T/preview/play.mjs my_model.json tex out "r=9" .5,1,1.5,2
```
**An attack, ultimate, trap or boss hit that a player sees:** read `references/spielbare-moves.md` first (plan sheet, clock, mass, layers of a blow, fire, light, floor, camera, fairness) and measure with `$T/move_check.py`. For anything bigger than a sword hit take the block `blow`, not `burst`.
**A move that works in a game (body, hits, server, camera):** do not start from zero. `roblox/move-kit/` is our own kit: 50 pieces, 39 example moves, a move is a list of 3-8 lines, with bodies, surfaces and 95 sounds that play by themselves. A film with moving cameras and sound: `tools/cut.py`. Read its `README.md`, copy the nearest move from `docs/moves.md`, look at it with `tools/film.py`, then run `tools/check.sh`. Not yet seen in Studio.
**Choose the kind first (user rule, 2026-12-29):** do not hold on to one model. Any effect may be a reference; every kind must be mastered. Before building write down which material, which way to end and which light fit THIS effect, and take the one that gives the best result. A set of effects gets different kinds, not one look in several colours. Table and lessons: `references/lernbuch.md`, "Every kind of effect". Six finished examples: `VfxKit/Cuts.luau` (water, ink, crystal), `VfxKit/Bolts.luau` (sky, chain, black). Six more: `VfxKit/Arts.luau` (smoke, wind, cloth, sand, gravity, holy light). Four hard ones where the figures act: `VfxKit/Wonders.luau` (plants, molten metal, sound, time). Four where the body itself becomes the effect: `VfxKit/Marvels.luau` (mirror, raven swarm, wave, shadow giant). **Movement first, effect second:** act out attacker and target with `vfx-kit/tools/preview/bodies.py`, then take times and places of the effect from hands, feet and fists.
**Anime look, drawn effects, impact frames, glow, hit-stop, 'wie im Anime':** read `references/anime-effekte.md` first (ten rules, timing sheets, sources). **Explosions of every size (default: our own style, `BlastOwn.luau`; realistic only for realistic games):** `references/anime-explosionen.md` (eight rules, picture and sound on one clock, what we got wrong) and the finished code `VfxKit/Blast.luau`.
**Fight effect (slash, hit, slam, explosion, dash, guard, dome, geyser):** first look into our own 115 (`$T/combat_set.py`, `$T/combat_moves.py`, rules in `references/kampf-effekte.md`), with sound (`$T/combat_sounds.py`).
**Aura on a body, rarity levels, breath attack, phone version, something is too bright:** read `references/aura-rezepte.md` first. Block `rim` (six styles, five levels) instead of `limbs`, which hides the player. **Anything that flashes:** `python3 scripts/flash_check.py film.mp4` (this skill's folder), then "Calm version" in `references/roblox-messwerte.md`. Judge brightness with `studio=1`, measure with `$T/aura_check.py`, new pictures with `$T/picture_check.py`.
Blocks: rim ground limbs glow sparks embers smoke curtain flare storm suction portal lightning slashes (loop) **hit** (the hit to take: `"element": "fire"`, `"ice"` or none = magic with lightning; `"phone": true`; contact comes .24 s after `fx:Emit()`, second burst at .54 s) burst (old plain hit, turns white, only for old recipes) blow (a hit as big as a house: thrown earth, stones that land, cracks, pressure ring; `earth` = colour of the ground) combo (3 sword cuts) pose (`"style"`: float, power, cast; R6), plus `layer` for anything special. 4-6 blocks are enough.
3. **Look at the pictures yourself, large.** The score only measures the build: a blown-out white portal once got 9/10. Check: no white blob, no square edges, figure visible, clear silhouette, dark behind light, eye knows where to look.
   Bursts: also film night and day with `real=1` and run `move_check.py` (commands at the top of `spielbare-moves.md`).
4. Fix the weakest thing, render again. At least 2 rounds before the user sees it.
5. Show a picture or a 3 s video, wait for the OK. Then `vfx_to_luau.py` + `verify_luau.py`.
Pictures marked "not uploaded yet" are empty in the Luau: they need an upload on the laptop, then the id goes into `src/VfxKit/Textures.luau`.
Combat timing, own meshes, screen shake, character moves: skill `roblox-vfx` (VfxKit). Hand-drawn flipbooks: `roblox-vfx-flipbook`.

### What makes a hit feel strong (learned 2026-12-24 from 13 finished effect films)
- Order: warning (circle, glow, energy pulled in) -> a very short quiet moment in picture AND sound -> 3-5 frames black and white -> flash, brightest on its first frame and gone after 0.2 s ->
  pieces start at full speed and are braked -> something stays (embers, smoke, glowing cracks).
- White-hot core, strong colour at the edge, dark behind it. Fading parts are eaten away by noise, not only made see-through.
- Fire must cool down: yellow, orange, dark red, grey smoke. Smoke that keeps glowing looks like cotton. Lava is mostly dark crust with bright gaps.
- Huge things move slowly, seen from below, with haze and tiny sharp details.
- A dragon or snake: only the head follows a path, the body follows the head. Fly in from far away, pass close with the face visible, coil about 2.5 times, dive in. The trail starts behind the neck.
- Practised in `roblox/vfx-kit/tools/cine/scenes/rain_stop.js` (rain stops, ball of water, hit). What it taught: rain needs long thin lines (`band_core` ribbon, `glow_soft` with stretch), sparkle pictures look
  like snow. A water crown needs soft waves, sharp steps look like ice. A sheet alone looks like glass, put the water flipbook inside. Trails that pass close to the camera must get thin.
  A white flash over a dark picture turns grey: keep it at .15 to .5 and under 3 frames.
- Mix: every sound of the hit is moved so that its measured loudest point sits on the hit, the riser is cut hard, then 0.2 s of real silence. Print the loudness of each part (rain, gather, silence, hit).
- The sound of a hit has crack, body, low end and tail. Put the LOUDEST point of the recording on the frame, not the start of the file.

## 4. DIRECT a cinematic move, or rebuild one from a video
1. Reference video: copy it to scratch, make a sheet of 30 small frames and one of 9 large frames. Write the beats with seconds, colours (max 3), camera per cut, what is behind / in front of the figure.
2. Read "Cinematic moves" in `references/pro-effects.md`. Look at the nearest scene in `$T/cine/scenes/` (blue_hole, planet_cut, gold_circle, storm_sword, star_hole, fire_sword, cloth_fire, sea_dragon, rain_stop, ice_slam = crystals that grow and break) and `examples/cine.jpg`.
3. Write a scene file (API = comments in `$T/cine/cine.js`), then look at 9 moments, fix, look again, film last:
```bash
mkdir -p tex && cp roblox/vfx-kit/textures/*.png tex/ && python3 $T/cine/cine_textures.py tex
node $T/cine/render.mjs scene.js tex sheet.jpg .5,1,2,3 640 360    # then: film.mp4 0-8@30 960 540
```
   Compare with the reference by numbers: `$T/vfxmith/refcompare.py` (README there). Per round: write the 3 biggest differences in plain words, fix only those, render again; about 3 rounds for shape, size and timing, then 3 for details
   (sparks, torn edges, grain). Also look from the side and from above: an effect that fits one camera only is a flat card.
4. Own block figure, own colours for clothes: never copy a creator's avatar, logo or shirt print. Reference frames and videos never go into this repo.
   Black hole, portal, orb: use `K.post({core})`, `K.mist` and `K.orbit` from the start (example: `star_hole.js`).
5. A scene is a PREVIEW film without Luau export, say so. If it shall run in Roblox, write it as Luau from the start (job 5). Cloth and dragon bend their mesh every frame: in Roblox that needs EditableMesh or a skinned mesh.

## 5. FILM: a whole cinematic sequence, own idea
Read `references/kino-sequenz.md` completely: own idea first, then the curve, shots, Roblox blocks, sound, five looks. Example: `roblox/vfx-kit/src/Effects/LastMinute.luau`. For a film that shall look as rich as a reference video read `references/film-qualitaet.md` too: renderer `roblox/vfx-kit/tools/film`, example `star_eye`, quality check at the end. The user wants quality and details, not many effects.
**Film of a boss or monster** (skeleton, attacks, rage scene, 45 to 70 s): read `references/boss-film.md` first (order, camera, light, effects, sound, all mistakes of eight films) and check with `roblox/vfx-kit/tools/film/boss/boss.sh`.
**Big aura project** (arrival, burst, loop, end, glitches, own sound; "mach mir so ein krasses Projekt"): read `references/gross-aura.md` first, it holds the build order and all numbers. Sound is part of it, never deliver it silent.
The user only says "mach sowas in der Art": do not ask for details, invent it (own thing, own rule, own sign, own 2 colours), say the idea in one sentence, show a sheet of 9 pictures, then the film.
A new film gets a NEW picture world. Do not reuse clock, gears and brass.

## 6. IMPROVE LOOP (after every use, also after small ones)
1. `references/lernbuch.md`: one dated line = what was made, what was weak, what was changed. User feedback word for word.
2. Put the lesson where it works by itself: block in `vfx_recipe.py` > picture in `make_textures.py` or `blast_textures.py` (calculated smoke, earth, stone, cracks) > rule in `pro-effects.md` > note. A lesson that only stands in the log is not learned yet.
3. A changed block: render the 4 examples again; none may get worse.
4. Update the skill level table in the log honestly. Commit and push; Tagebuch entry in the vault.
"VFX üben" from the user: take the top open point of the log, one practice round (build, look, fix block or picture, render the examples), show before and after.

## Rules
Preview first. Never "tested in Studio" before the laptop did it. No credits or paid tools without asking. Nothing invented (ids, Roblox properties). Explain to the user in simple German.

## Boss fights
New boss, boss rework, rage mode or boss cutscene: read `references/boss-design.md` first, for the model and its pictures `references/boss-models.md`. **Boss as Roblox code** (light model, baked pictures, real movements in Luau, server and client, tests): `references/boss-roblox.md`.

**The user sends a drawn clip:** `scripts/clip_timing.py clip.mp4` tells new drawings from holds (camera shift taken out), share of white and fire, and shake in % of the height. **Best moments in slow motion:** `roblox/vfx-kit/tools/preview/film_slow.py film.mp4 out.mp4 1.1-2.6`. **A note learned from a foreign pack goes public:** `skills/mein-assistent/scripts/copy_check.py <note> <pack>` must list nothing.

**No cartoon fire (user, 2027-01-02):** never draw flames or stack hard colour steps. Fire comes out of `$T/flame_textures.py` (3D gas), ice out of `$T/ice_textures.py` (Blender, few big unequal blocks, never a ring of equal spikes, no dark outline). Built into `rim` (fire, frost); why and how: `roblox/vfx-kit/ideas/fire_frost/README.md`.
- **Never show a plain draft of a hit** (user 2027-01-02: "viel zu wenig vfx und viel zu einfach"). Acts, about 30 different pictures, own shapes per element, and still no white-out. Ready as block `hit`; why it is built so: `roblox/vfx-kit/ideas/hit/README.md`.
**Own shape per element (2027-01-02):** another colour is not another shape. Each element gets its own picture and direction; drafts for fire and frost with the rules: `roblox/vfx-kit/ideas/fire_frost/README.md`.

**Small helpers (2026-12-30, each tested on cases with a known answer).** `$T` = `roblox/vfx-kit/tools`, `python3` in front:
- `$T/picture_match.py <foreign picture>`: our closest picture for a rebuild (59 of 60 turned, mirrored, moved ones found in first place).
- `$T/preview/strips.py out.jpg <textures> auto:6 a.json b.json`: effects under each other with start, end, brightest moment, coverage, burnt-out white (original beside ours, normal beside phone).
- `$T/preview/aura_styles.py out.jpg all [--phone]`: all six styles in all five levels, says what is too much alike, burnt out or no bigger than the level below.
- `$T/preview/layer_film.py recipe.json out.mp4`: lesson film, one layer more per loop, bars measured in the picture; names layers that are hardly seen (they can go, good for the phone).
- `scripts/blast_lobes.py film.mp4 every:5 --sheet s.jpg`: bumps on the edge of a blast (180 of 180 drawn ones right). Rays and rings count too, mask them out.
- `$T/luau_data.py <luau> file.lua` / `--compare old new`: what a data module gives back, every changed value, nan, holes in lists.
