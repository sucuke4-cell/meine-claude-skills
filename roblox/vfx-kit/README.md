# VfxKit – reusable Roblox VFX architecture

Our own kit (2026-12-21). Client-side effects with one Heartbeat loop, timeline cues, clean-up, quality levels and
server-validated replication.

| Path | What |
|---|---|
| `src/VfxKit/init.luau` | `register`, `play(name, ctx) -> handle`, `setQuality`, `stopAll` |
| `src/VfxKit/Runner.luau` | jobs, cues (`at`), per-frame updaters (`every`), `onCleanup`, graceful `stop` |
| `src/VfxKit/Build.luau` | safe part/attachment/emitter/beam/trail/card/light builders, `ns`/`cs` sequence helpers |
| `src/VfxKit/Motion.luau` | easing, bezier, `animate`, `grow`, `orbit`, `spin` |
| `src/VfxKit/Sounds.luau` | `at(job, time, name, holder, volume)`, `volume` (0 = off); silent until an id is entered |
| `src/VfxKit/Cutscene.luau`, `Swarm.luau`, `Actor.luau` | whole films: camera, bars, cover, light and empty space (all given back) · hundreds of pooled parts per frame · a freely posed copy of the player's figure |
| `src/VfxKit/Screen.luau` | camera shake, colour pulse (always undone), `kick` = one hard push that flips every frame, weaker with distance |
| `src/VfxKit/Blast.luau` | explosions in three sizes (`BlastSmall`, `FireBlast`, `GiantBlast`): flash, simulated fire with its own soot, following bursts, smoke, stones, pressure. `ctx.layers = 1..6` shows only the first layers. Sound ids and pictures not uploaded yet |
| `src/VfxKit/BlastOwn.luau` | the same three explosions in our own glowing style. **Default.** `ctx.element` = fire, water, storm, void, ice, nature; `ctx.look = "real"` gives the photo-like version of `Blast.luau` instead |
| `tools/blast3d.py` | fire simulation that makes the twin sheets `blast_body*` and `blast_heat*` and the smoke sheets |
| `src/VfxKit/Cuts.luau` | three sword arts (second version, 2026-12-29): `CutWater` (one flow that follows the blade and carries the target away), `CutInk` (step, three strokes that hang, click, they tear open), `CutPrism` (crystals run to the target, white light in, seven colours out). `ctx.cf` = feet of the attacker looking at the target, `ctx.target` = feet of the target, `ctx.blade` = function that gives grip and tip of the real sword (optional). `Cuts.TIMES` = when to move people and do damage |
| `src/VfxKit/CutPaths.luau`, `src/VfxKit/CutMoves.luau` | way of each sword 60 times a second, and the body movement; both written by `tools/preview/bodies3.py` (run it without scene names) |
| `tools/blade_textures.py` | 15 pictures for the cuts; preview places: `tools/preview/directors/cuts.js`. Not uploaded yet, not seen in Studio |
| `src/VfxKit/Bolts.luau` | three kinds of lightning (second version, 2026-12-30): `BoltSky` (a thrown spear becomes the lightning rod: feeler in steps, strike, two weaker strokes, beads, burnt fern), `BoltArc` (takes the light of the street lamps, presses it into a ball, lets it out through the palm), `BoltBlack` (black lightning runs over the ground and stands up as thorns, the fist breaks them). Optional: `ctx.rod` = upper end of the spear, `ctx.points` = the lamps in order, `ctx.hand` = function for the palm. `Bolts.TIMES` = when to move people and do damage |
| `src/VfxKit/BoltMoves.luau` | their body movements, written by `tools/preview/bodies4.py` (run it without scene names) |
| `tools/bolt_textures.py` | 21 pictures for the lightning; preview places: `tools/preview/directors/bolts.js`. Not uploaded yet, not seen in Studio |
| `src/VfxKit/Veils.luau` | smoke, wind, cloth (second version, 2026-12-30): `SmokeVeil` (he turns to smoke, two men of smoke take his pose live, a fist goes through one, palm from behind), `GaleSpiral` (three soft parries feed a whirl that lifts, opens and throws), `ClothBind` (one strip of silk with a real length: rests round her, flies, wraps, tightens, unrolls). `ctx.cf`, `ctx.target`, `ctx.character`, `ctx.targetCharacter`; `Veils.TIMES` = moments for damage, `Veils.REACH` = distance |
| `src/VfxKit/VeilMoves.luau` | their body movements, written by `tools/preview/bodies5.py` (run it without scene names) |
| `tools/veil_textures.py` | their pictures; preview places: `tools/preview/directors/veils.js`. Not uploaded yet, not seen in Studio |
| `src/VfxKit/Forces.luau` | sand, gravity, holy light (second version, 2026-12-30): `SandWave` (stamp, a ridge races to him, a funnel swallows him to the hand, stillness, the desert throws him out), `GravityWell` (palm up = light, palm down = heavy twice, a black hole on the other hand, nothing, everything comes back), `DawnLight` (wings close as a shield, burst open, five spears, the beam pulls the dark out of him, he may stand up). `ctx.cf`, `ctx.target`, `ctx.character`, `ctx.targetCharacter`; `Forces.TIMES` = moments for damage, `Forces.REACH` = distance |
| `src/VfxKit/Speed.luau` | speed lightning (2026-12-30): `SpeedLightning` (the time of everybody else nearly stands, she runs up to him and round him, five blows, brakes, stands; only then the lightning comes along her whole way and all five blows land at once). It reads the real hands, feet and head of `ctx.character`, so it fits any way the game lets her run. `Speed.TIMES` = moments (hold the target from `slow` to `boom`, damage at `boom`), distance `Speed.REACH`. Movement: `SpeedMoves.luau` (`tools/preview/bodies7.py`), pictures `tools/speed_textures.py`, sound `sfx_lib/speed.py`, film place `tools/preview/directors/speed.js` |
| `src/VfxKit/Puppet.luau` | threads (2026-12-30): `PuppetThreads` (ten threads, a cross of wood, the target dances, is wound up, snip). `Puppet.TIMES`. Movement `PuppetMoves.luau` (`tools/preview/bodies8.py`), pictures `tools/puppet_textures.py`, sound `sfx_lib/puppet.py`, film `directors/puppet.js` |
| `src/VfxKit/Paper.luau` | paper (2026-12-30): `PaperDragon` (a clap, a scroll, pages fold into a dragon that bites, flies over the top and goes into the ground). The game moves the target along `Paper.mouth(t)` from `TIMES.bite` to `TIMES.slam`. Movement `PaperMoves.luau` (`bodies9.py`, same way table), pictures `tools/paper_textures.py`, sound `sfx_lib/paper.py`, film `directors/paper.js` |
| `src/VfxKit/Delete.luau` | delete (2026-12-30): `DeleteFile` (marked, window, YES, the target comes apart into blocks, 99 % hangs, gone, UNDO). Reads the real limbs; `ctx.paint(limb, x, y, z)` and `ctx.ground` give the colours. The game sets the target back at `Delete.LAG`. Up to 703 parts, a phone about 155. Trees, house and sky come apart only in the film. Movement `DeleteMoves.luau` (`bodies10.py`), pictures `tools/delete_textures.py`, sound `sfx_lib/delete.py`, film `directors/delete.js` |
| `src/VfxKit/Toy.luau` | toy (2026-12-30): `ToyGlobe` (a music box is wound up, the target dances small in the snow globe, the ball bursts). `Toy.TIMES`; the game hides nothing itself, a double is shown at `Toy.doll(t)`. Pictures `tools/toy_textures.py`, sound `sfx_lib/toy.py`, film `directors/toy.js` |
| `src/VfxKit/Orchestra.luau` | music (2026-12-30): `LastNote` (every hit is a note, musicians of light appear, two cymbals close on him, one little ting). `Orchestra.TIMES`. Pictures `tools/orchestra_textures.py`, sound `sfx_lib/orchestra.py`, film `directors/music.js` |
| `src/VfxKit/Stars.luau`, `BearData.luau` | stars (2026-12-30): `GreatBear` (she joins the stars, the Great Bear climbs down and strikes). Bear made by `tools/bear_mesh.py`. Up to 1050 parts, a phone 271 (only faces that look at the camera): test on a real phone first. Pictures `tools/stars_textures.py`, sound `sfx_lib/stars.py`, film `directors/stars.js` |
| `src/VfxKit/Cards.luau` | cards (2026-12-30): `WildDeck` (FLAME, FROST, BOLT, SHIELD, TWIN, the last card stays face down). `Cards.TIMES`, damage at flame, frost, bolt, cross. About 260 parts, a phone 169. Pictures `tools/preview/cards_ideas.py`, sound `sfx_lib/cards.py`, film `directors/cards.js` |
| `tools/setup_cloud.sh`, `tools/preview/effect_film.sh`, `tools/preview/bodies_check.py` | everything for a fresh session in one command; sheet, phone check, final film and magnifier; finds bodies inside each other before filming |
| `src/VfxKit/StageMoves.luau` | the movements for these four, written by `tools/preview/bodies11.py`. None of the four was seen in Studio, pictures and sounds are not uploaded |
| `src/VfxKit/ForceMoves.luau` | their body movements, written by `tools/preview/bodies6.py` |
| `tools/preview/ideas.sh`, `bodies_ideas.py`, `directors/ideas_*.js`, `ideas_sheet.py` | idea pictures before anything is built: still poses, own places, captions. `ideas_base.js` has the helpers (lightning along any way, meshes from flat triangles, many cubes in one mesh, a figure as light, small worlds with `grp`, cut shapes with `cut`). `bear_ideas.py` makes the bear of stars, `cards_ideas.py` the playing cards |
| `tools/force_textures.py` | their 14 pictures (the black hole is ray-traced); preview places: `tools/preview/directors/forces.js`. Not uploaded yet, not seen in Studio |
| `tools/art_textures.py`, `tools/preview/directors/arts.js` | pictures and places of the first versions of smoke, wind, cloth, sand, gravity, light (used for "before" films). Their code is replaced by Veils and Forces |
| `src/VfxKit/Wonders.luau` | four hard kinds: `WildBloom` (plants), `MoltenHammer` (liquid metal), `Resonance` (sound), `StillSecond` (time). Made for a figure that moves: times and places come from the movement |
| `src/VfxKit/Marvels.luau` | four effects where the body becomes the effect: `GlassDouble` (mirror), `RavenCloak` (swarm), `TideBreaker` (wave), `ShadowGiant`. Give `ctx.character` and `ctx.targetCharacter`, the giant and the double copy their joints. `Marvels.TIMES` = moments for damage. The user is hidden and shown again by the swarm |
| `src/VfxKit/MarvelMoves.luau`, `tools/marvel_textures.py` | their movements (R6 and R15) and 18 pictures. Not uploaded yet, not seen in Studio; the reflection is a `ViewportFrame` and untested |
| `src/VfxKit/ArtMoves.luau` | the movements for them, R6 and R15, playable with MoveKit (`Acting.poses[name] = pose`). Recordings of CMU, the credit line inside stays |
| `tools/wonder_textures.py` | draws their 19 pictures. Not uploaded yet, not seen in Studio |
| `tools/preview/bodies.py`, `figure.js` | two block figures acted out from recordings (joints, planted feet, scarf that swings) and drawn with hair, folds, faces with moods. Use in a director: `//USE figure.js`, `//DATA BD <scene>.body.json`. Example: `directors/wonders.js` |
| `tools/cut_textures.py` | draws small pictures others use too (`pixel`, `drop_long`, `ink_splat`). Not uploaded yet, not seen in Studio |
| `tools/nova_textures.py` | redraws the simulated sheets in clear tones (`nova_ink*`, `nova_body*`, `nova_core*`, `nova_cloud*`), white and grey, colour comes from the code |
| `src/VfxKit/Quality.luau` | 0..3 level, `count()`, `allows()` |
| `src/VfxKit/Textures.luau` | texture ids (paste after upload; "" = placeholder) |
| `src/VfxKitNet.luau` | server `fire` (allow-list, rate limit, range) / client `listen` |
| `src/Effects/` | effect definitions (demos) |
| `textures/` + `tools/make_textures.py` | our own white/greyscale VFX textures |
| `tools/preview/record_effect.py` | films a real Luau effect without Studio: runs it in the mock, writes every frame down, `tools/cine/render.mjs` draws it (`directors/ice_slam.js` = camera, street and figure; needs the textures of `cine_textures.py`) |
| `tools/preview/record_cutscene.py` | films a cutscene from its real Luau code, or a sheet of chosen moments in seconds |
| `tools/film` | renderer for rich films (shadows, mirror, glow, ten thousands of points), example `star_eye`. Film only, no Luau |
| `tools/preview/anim_json.py`, `anim_figure.py` | solve, check and film a character animation without Blender (needs a copy of the make-anim pack and `pip install mathutils`) |
| `tools/ForgeAudit.luau` | read-only scan of a Studio place for VFX Forge leftovers |
| `src/VfxKit/Char.luau`, `Lightning.luau` | character helpers (root, hand, feet, speed, hit-stop), pooled lightning bolts |
| `src/Effects/*.luau` | demos: BrainrotAura, CosmicAura, StarTideAura (our galaxy aura), SwordCombo, FrostSpecial, Transformation, StormAura, IceSlam, LastMinute (37 s film), StarPull (9.6 s, from imported 3D models), StarEye (the whole 51 s film "The Star That Looked Back", 24 shots, needs both models), StarPullLite (the same from plain parts: phones, or models missing) |
| `src/VfxKit/Breath.luau`, `src/Effects/{Fire,Frost,Storm}Breath.luau` | breath attack out of a mouth or hand in three materials (3.4 s). Five new pictures are not uploaded yet (`flip_puff/arcs/stardust/mist_4x4`, `soft_band`): until then fire and frost are mostly empty in a game |
| `tools/aura_check.py`, `tools/picture_check.py` | measure an aura (burnt white, figure hidden, seen by day, particles alive) and a flipbook picture (cut edge, grey, popping, loop) |
| `tools/aura_textures.py` (62), `tools/combat_textures.py` (44), `tools/aura_shapes.py` (9 GLB) | our own pictures and small shapes for auras and fights, drawn from numbers; the pictures are made on demand, not stored here |
| `tools/combat_set.py` (96), `tools/combat_moves.py` (19) | own fight effects as recipes: needle, claws, moons, novas, slams, geysers, domes, crystals, dash, thrust, guard ... at most 77 particles at once, no white glare. Both need `oid.json` = picture name -> any id. The rules three tones, slash in front, body free come from "LihFolk Vault V2" by LihFolk (CC BY 4.0) |
| `tools/combat_luau.py`, `tools/combat_sounds.py` | puts all of them into ONE Roblox module: `Pack.play(name, cframe, {Scale, Quality, SoundKit = kit, Volume})`; picture ids are filled in after the upload. `combat_sounds.py` says which own sound belongs to which effect and when it hits |
| `tools/smoke/pack_smoke.py` | plays every effect with its sound against a pretend Roblox: `python3 pack_smoke.py CombatPack.luau SoundKit.luau out.luau && luau out.luau` |
| `tools/preview/play.mjs` additions | trails, spinning parts, `swing=`, `fly=`, `floory=` (height of the ground), small meshes (`MeshData`), decals, highlight (`glow`) |
| `src/VfxKit/Props.luau`, `assets/StarPull.json`, `assets/StarEye.json` | imported 3D models for cutscenes: finds zero point, turn and scale by marker cubes; copies, block figure with faces, pictures inside the GLB |
| `tools/film/export_glb.mjs` + `star_eye/export_kit.js` (room, boy), `star_eye/export_film.js` (sky, eye, fall, glass, whale, burst, room of light) | turns a film set into one GLB for Roblox (max 20 000 triangles per mesh); `tools/ImportStarPull.luau` puts it in its place in Studio |
| `tools/preview/film_cutscene.py` | plays the Luau code in the mock and draws it with shadows, metal and bloom (`sheet.jpg 1,4.5` or `film.mp4 0-9.6@30`); not Studio |
| `src/VfxKit/Anims.luau`, `src/VfxAnims/` | R15 character animations that start their effect on the right frame (`VfxKit.perform(name, ctx)`), demo sword |
| `anims/` + `tools/pack_anims.js` | animation sources for the make-anim kit by fwjelaa (CC BY 4.0) and the packer (max 2 deg error) |
| `demos/VfxShowcase.client.luau` | test panel (buttons per effect, quality, stop all) |
| `demos/VfxServer.server.luau` | optional replication entry (server validates) |
| `out/VfxKit_Install.luau` | ONE script for the Studio command bar: installs everything (one undo step) |
| `tools/check.sh` | luau-lsp type check + `check_props.py` (property tables vs Roblox API) + smoke test (`tools/smoke`, mock Roblox) + installer build |
| `tools/poses.py`, `tools/concepts.py` | concept sheets (avatar render + our textures) for previews |

Rules: client only; one loop; every effect is a Model destroyed at its end; bursts use `Emit()`; textures stay white
and are tinted in code; never invent asset ids.

## Install in Studio (laptop)
1. Open `out/VfxKit_Install.luau`, copy everything.
2. Studio → View → Command Bar → paste → Enter. (Or ask Claude Code with the Studio MCP to run it.)
3. Press Play → panel top left → click the effects. Undo with Ctrl+Z if needed.
4. The textures are already uploaded (ids in `VfxKit/Textures`, owned by the user's Roblox account). Another account may have to upload `textures/*.png` itself and replace the ids.

## Test status
Studio test done on the laptop (2026-12-21, R15, PC + phone simulator): all 6 effects run without errors, follow the
character and clean up; five bugs found and fixed. Textures uploaded, sword arcs rebuilt with
`Build.glowCard` (fixed direction). Ice spikes (`Build.spike`), lightning (solid core + glow)
and the strike flash match the concept sheets. The first three animations play in time with their effects; they are
published (ids in `Anims.ids`, user-owned: only for experiences of the same owner). Call `VfxKit.Anims.preload()` at start. Still open: R6,
a real phone. After all fixes on the laptop: property check and smoke test pass, all 22 scripts compile in Studio.
**Open: the luau-lsp type check** (blocked by Windows Smart App Control there; `check.sh` prints INCOMPLETE). Run it in the cloud.

**Shadow ink and tendrils (2027-01-02):** styles `shadow` and `tendrils`, pictures from `tools/shadow_textures.py`, see `ideas/shadow/README.md`. Five pictures are not uploaded yet.
**Fire and glacier aura (2027-01-02):** `rim` in `tools/vfx_recipe.py`, pictures from `tools/flame_textures.py` and `tools/ice_textures.py`. Seven pictures are not uploaded yet; not seen in Studio or on a phone.

**Hit (2027-01-02):** block `hit` in `tools/vfx_recipe.py` (magic, fire, ice; 114 to 137 layers, phone 67 to 75). New pictures `splinter_a`, `splinter_b` from `tools/ice_textures.py`. Not seen in Studio or on a phone.
