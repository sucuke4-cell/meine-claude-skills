---
name: story-video-studio
description: "Makes finished, animated story videos (9:16 MP4 with 3D blocky characters, AI voices, captions, music and sound effects) for this user's TikTok/YouTube series, for free, with the video-studio folder in the meine-claude-skills repo. Use when the user wants a new episode or part of 'Never Open the Red Door' (Milo, Juno, the Admin, the Keeper), wants a story turned into an animation or a ready-to-post video, or wants an existing episode changed (music, voices, scenes, captions). Needs a Claude Code session (laptop or cloud) with the repo; not possible in the plain chat app."
---

# Story Video Studio

Turns a story into a finished vertical video, all generated in code: no paid tools. Explain to the user in simple German; all video content is English.

## Where everything lives
Repo `sucuke4-cell/meine-claude-skills`, folder `video-studio/`:
- `setup.sh`: installs three.js, Kokoro TTS (free, offline voices) and Python packages, downloads the voice model from GitHub releases (Hugging Face may be blocked).
- `build.sh episodes/<name>`: voice-over → music + sfx mix → frames (Playwright + headless Chromium) → `out/<name>.mp4`.
- `shared/render.mjs`: renders frames; `RANGE="a-b"` re-renders only some seconds, `node shared/render.mjs <ep> 30 "1.5,20"` renders test stills.
- `shared/music.py`: procedural cinematic score. Moods: mystery, tension, action, sad, otherworld, dread, climax, silence.
- `episodes/part1`, `episodes/part2`: each has `make_vo.py` (script + voices + timing), `make_audio.py` (music cues + sfx), `scene.js` (3D scene, one `case` per story scene), `index.html` (caption styles), `timeline.json` (generated).
- Finished MP4s are on the git branch `videos` (not on `main`, to keep the plugin small).

## Making a new episode
1. **Story first.** Write it as 10–14 scenes, 60–100 s: hook in the first 3 s (recap or question), clear goal and stakes, a mystery or clue, an emotional beat, a twist that was foreshadowed earlier, and an open cliffhanger plus a comment question. Show it to the user and get an OK before building.
2. Copy the latest episode folder to `episodes/partN`. In `make_vo.py`, edit `SCENES` (gap, speaker, key, text). Speakers: N narrator `am_onyx`, M Milo `am_puck`, J Juno `af_nicole`, A Admin `bm_george`, K Keeper (`am_onyx`, pitched down + echo), AK Admin with the Keeper's voice.
3. In `scene.js`, write one `case` per scene: positions, poses, faces (`smile laugh shock worried determined stern smirk redeyes keeper sleep sad blank`), camera `camPos`/`look`, and overlays. Use `vs(key)` / `ve(key)` to sync to the voice lines.
4. In `make_audio.py`, set the music `cues` and sound effects. Keep the background quiet and free of hiss (the user asked for no rushing noise). Use tonal sounds and low-passed rumbles, never plain white noise.
5. **Check before the full render.** Render 2 stills per scene, put them on a contact sheet and look at them. Fix any shot where a character's head or the open door blocks the camera (the most common problem). Then run the full render (about 0.45 s per frame with 4 workers).
6. Check the finished MP4: a contact sheet of frames, and the loudness (mean about −15 dB, peak ≤ −1.5 dB).
7. Send the MP4 and a cover JPG to the user, with a TikTok caption, a YouTube title and description, and a comment to pin. Remind them to switch on the "AI-generated content" label. Commit the code to `main` and the MP4 to the `videos` branch.

## Series bible (keep it consistent)
- **Milo:** orange hair, red hoodie with a white stripe, jeans, white shoes; brave and loyal. Since Part 2 he is trapped behind the door.
- **Juno:** purple pigtails, yellow jacket, black skirt; Milo's best friend; whispers.
- **Admin:** gold crown, purple shirt. Secretly connected to the Keeper: his eyes glow red and he speaks with the Keeper's voice.
- **Keeper:** tall, black, hooded, glowing red eyes; rule: "every time the door opens, someone must stay."
- **Rules:** #1 Never open the red door. #2 Never trust the admin.
- The characters are original blocky avatars "in Roblox style": no Roblox logos, and never present it as official Roblox content.

## Series 2: "Shadow Shift" (In this town, your shadow clocks out at 9 PM)
- Folder `episodes/shadows1`: its own town world (`main.js`, built into `scene.js` by `build_scene.py`, which reuses the helpers and avatars from part2). Street with houses, lamps, a clock tower, the factory (interior at z=-60) and Theo's room (at z=+60). Times of day are set with `setTOD('dusk'|'night'|'morning')`. Shadow people come from `makeShadow()` and are moved with `placeShadow(holder, x, z, rotY, standK)`.
- Cast: **Theo** (12, green hoodie, brown cap hair, voice `am_liam`), **Mom** (`af_sarah`), the **Foreman** shadow (tall, top hat, white eyes, `am_fenrir` pitched down + echo), and Theo's own shadow (it cannot talk and writes on walls).
- World rule: at 9 PM every shadow stands up and walks to the old factory for the night shift; they come back at sunrise. People without a shadow slowly fade (Theo's hand turns transparent).
- Part 1 cliffhanger: the shadows build a glowing "sunrise" in the factory. Theo's shadow hid in his closet and wrote "THEY LIED. IT'S NOT A SUNRISE." The tower strikes nine again at midnight.
- Part 2 (`episodes/shadows2`, built from shadows1's main.js plus `_assets.js` and `_switch.js`): Theo's shadow draws a black sun on the wall ("TONIGHT 9:00"); Mom's shadow turns its head and smiles; the black sun rises over the factory, the lamps die and people fade. Theo pulls the lever at the clock tower: all the lights blaze, the black sun cracks and the shadows are pulled home. Twist: Theo's new shadow wears the Foreman's top hat. The real shadow is missing. Next: Part 3 ("Where is Theo's REAL shadow?").
- Part 3 (`episodes/shadows3`, from shadows2's main.js plus `_assets3.js` and `_switch3.js`): the top-hat shadow follows Theo one second late and threatens to take him at nine. Mom believes Theo. In the factory, a door behind the time clock leads to a bright hall where hundreds of shadows hang from hooks like coats (the HALL set at z=-100). The Foreman stands up and drags Theo; Mom's flashlight (SpotLight + beam cone) makes him let go; Theo punches his card and his real shadow comes home and waves. Twist: the last hook holds a dusty shadow tagged "MARA" (Mom's name), and the shadow following Mom smiles. Next: Part 4 ("Whose shadow is following Mom?").

## Series 3: "In This Town" (compilation format, copies the viral montage style)
- Folder `episodes/townclocks1` (self-contained `main.js`, built by `build_scene.py`): one long street with houses/lamps/clock tower plus per-story props (umbrella+rain, market stall+doll, birthday cake with a changeable number of candles, a garden of tomato plants whose eyes open, a spooky house with stacking welcome mats, a siren pole + a window where Mom smiles). Reuses the shared avatars/helpers.
- Format: 6 short original "In this town..." micro-stories (~18-22s each), narrator (am_onyx), big captions, each a weird town rule + a quick twist, ~2 min, ending on "Which rule would you break?". This matches the compilation style the user likes from TikTok. Make new episodes by swapping the 6 rules and props; keep them original (no clocks-only repeat).

## New look (from whatifstoriess study) + emotional format
- `shared/avatars_round.js`: ROUNDED, expressive avatar system (sphere head, capsule/rounded limbs, soft shading). makeAvatar({seed/skin/hair/top/legs/hairStyle/acc}); setFace (smile/happy/laugh/sad/cry/worried/surprise/angry/warm/blink), setBlush, setTears, pose, idle (breathing+sway), blinkFace, walkPose, place. Use this for all NEW episodes; keep the old blocky makeAvatar only for the earlier Red Door / Shadow Shift series.
- Reference channel whatifstoriess: ONE continuous emotional "what if" story (~90-115s), a strong visual metaphor (he uses grey→color), many locations, FAST narrator (am_onyx speed ~1.06), fast cuts (~1 caption word per cut), bittersweet/wholesome. Hook = title card + first line.
- Example `episodes/window1` ("The Window She Drew"): grey room, alley windows with chalk drawings, and vignette locations (ocean+whale, forest+fireflies, city night, snow mountains, outdoor street, sunset beach). Grey vs warm/color lighting via setMood('grey'|'warm'|'color').
- USER RULE: for every NEW story, make NEW characters AND a NEW town/area/places (don't reuse the same set). Always use the rounded avatars, lots of expression + gesture.

## World-building v2 (much higher quality) — use this for ALL new episodes going forward
- `shared/world_kit.js`: richer environment kit. setupRenderer/setupComposer (adds UnrealBloomPass + a subtle vignette/grade pass — call `composer.render()` instead of `renderer.render()` each frame), makeSky (gradient dome)+sunGlowSprite+cloudField, ground() with a real grass/sand/stone/dirt texture (not a flat color), water() with animated sparkle, contactShadow() (put one under every character so they don't float), treeRound()/treePine() (layered foliage, not a single cone), building() (real window grid with individually-lit glass, door+frame+knob+porch roof, corner trim, hip or gable roof, optional chimney), pier(), lighthouse() (striped tower, lamp room, rotating beam via setBeamAngle), boat(), rainField() for storms.
- Demo: `episodes/lighthouse1` "The Lighthouse That Waited" — fishing village, pier, lighthouse with sweeping beam, storm with rain+lightning, rescue of a stranger (not her father). Bittersweet, hopeful ending.
- HARD LESSONS (check these on every new episode before the full render, they bit us hard):
  1. **Portrait video has a much narrower HORIZONTAL fov than the vertical fov number** (three.js fov is vertical; aspect 0.5625 roughly halves the effective horizontal view). Two characters side-by-side more than ~1.5 units apart at a normal camera distance WILL get cropped at the left/right edges. Keep multi-character shots either front-to-back (one behind the other) or within ~1-1.5 units of lateral separation, or pull the camera back / raise fov to ~58-65 for wider two-shots.
  2. **Never point the camera through/past a subject from behind it.** When framing a tall landmark (tower, building), the camera's z (or relevant axis) must be on the near side of the subject, with the look-at target AT or beyond the subject — not the reverse (camera beyond the subject looking further away = empty sky, looks like a render bug). Sanity-check establishing shots by computing which side of the subject the camera sits on.
  3. Night/storm scenes need real ambient fill (hemi ~0.9-1.1, a moonlight directional ~0.6-0.9) or everything reads as pure black — moody-dark is fine, invisible is not.
  4. Point lights placed close to a character for "rim light" easily blow out with bloom on; keep intensities low (~3-6 at a few units' distance), not 10+.
  5. After any batch of fixes, re-render stills for literally all scenes (not just the one you changed) before committing to the full render — fixes elsewhere can reveal or hide problems.

## Look v3 — "near 1:1 whatifstoriess" (use for ALL new episodes)
- Demo: `episodes/battery1` "What If Your Energy Was Visible?" (Maple Hill: town street, brick school, classroom, cafeteria, Eli's kitchen, bedroom; energy-battery HUD above every head). Copy its scene.js structure for new stories.
- `shared/interior_kit.js`: room() (floor + 4 one-sided inward walls + ceiling, sunlit window openings that cast real light patches; a camera OUTSIDE a wall still sees in), desk/chair/chalkboard/wallClock/poster/longTable/tray/cookie/locker, bed/nightLamp/rug/shelf/counter/fridge, busStop/schoolBuilding/fence/flowerBed/streetLamp, sign(text), makeBattery() HUD sprite, energyStream() glowing particles from A to B.
- `shared/avatars_round.js` additions: talking mouths (`talkFace(av, t, speaking, baseExpr)` flaps the mouth while that character's voice line plays), gesture library `G` (wave, point, shrug, cheer, handsHead, crossArms, hug, explain, sad, give, handShoulder, laughBend, sit) applied with `poseG(av, t, ...gestures)` on top of idle breathing.
- `shared/music.py`: new major-key moods `warm` and `hope` for wholesome/emotional stories (the old moods are all minor/dark).
- Fast cuts: each scene is a list of shots `cuts(t, [[untilTime, camFrom, camTo, lookFrom, lookTo, fov], ...])`, a new angle every ~1.5–2.5 s, timed to voice keys (`vs('key')`).
- Captions: 1–2 words at a time, 104 px, pop-in scale, numbers/key words in yellow; title card at the top for the first line.
- `CU(until, avatar, {ang, d, up, ly, fov, keep})` = automatic close-up: camera in front of the face at ~3.1 units, frames head + battery, slow push-in, and hides other characters' HUDs (solo) so they don't cover the face.
- When the user reports bugs, follow `debugging-and-error-recovery` (reproduce at the exact second, find the root cause, fix, then add a lesson below so it never comes back).
- HARD LESSONS v3:
  6. Close-ups closer than ~2.8 units crop the face and the HUD; use CU() instead of hand-placed cameras.
  7. Faces are a flat decal on the front of the head: pure side views (two characters facing each other, camera at 90°) show only hair. "Cheat" characters 30–45° toward the camera before hugs/dialogue, or use over-the-shoulder close-ups.
  8. For sitting use put(..., {sit:true, seat:<seat height>}) (hip = seat), for lying {lie:true} (head goes toward -z when rotY=0); hide the contact shadow for both.
  9. Interior moods need a neutral white hemi (~1.35) plus room point lights; warm-tinted lights make every skin tone look orange.
  10. Draw popups/HUD positions after all characters are placed in the frame (frames render out of order in parallel workers, never rely on the previous frame).

## Narrator voice (since 2026-11-28)
- Measured the user's favourite reference narration (bright, expressive, fast): median pitch ~200 Hz, very wide pitch range, bright tone, ~7 syllables/s. The old narrator `am_onyx` (81 Hz, flat, dark) was the furthest of all voices from it.
- Default narrator now: `af_jessica`, speed 1.08, plus a presence boost (2.5-6 kHz band added at 0.6) and gentle compression (see `out/voice_test` script in this session / battery1 make_vo pattern). Alternative: `bf_alice` (British). Write lines with punctuation (!, ?, …) so the voice stays lively.
  11. **Review the FINISHED video at 1 frame per second** (copy every 30th frame into stills/ and build contact sheets) before sending it. Stills every 1.5 s during development missed many bugs the user then saw.
  12. Give every crowd member an explicit, different outfit (top colour, hair style, accessory, skin) — random seeds can produce identical-looking twins.
  13. Add a camera-side "front fill" directional light every frame (from the camera toward the look target, ~0.85) so faces are never black when the sun is behind them.
  14. Text the viewer must read (a note, a letter, a sign) goes in as a 2D HTML overlay card, not as a tiny 3D plane — and hide the caption while it shows.
  15. Keep flying props (kites, birds, balloons) on the far side of the subject, away from crane/camera paths; check that strings/ropes never sag to the ground (sag ≤ 0.3 between hands).
  16. Characters at a door must stand outside the porch roof (≥ 1.2 units out) or their head clips it; walk-ins should end at the door and then hide the character.

## Helper skills (added 2026-11-28, all free)
- Before writing a script: `voice-performance-director` (pauses, emphasis, per-line speed for Kokoro).
- Layout and pacing: `short-form` (TikTok covers the bottom ~320 px and right ~120 px: keep captions and titles inside x 90–990, y 120–1600).
- Soundtrack: `sound-design`.
- Graphics upgrades: `threejs-lighting`, `threejs-materials`, `threejs-textures`, `threejs-postprocessing` (keep per-frame cost low: rendering is CPU/SwiftShader).
- Reference videos from the user: `video-reference-analyst` first.

## Creator Pack (video-studio/creator-pack/)
Own, original material for planning every video: `01-story-idea-library.md` (30 ideas in 5 genres + 8 hook formulas), `02-creator-checklist.md` (8 steps idea → posting), `03-master-prompt.md` (fill-in production prompt + quick fixes), `04-character-reference-pack.md` (6 archetypes with turnaround sheets, colours, voices, makeAvatar options), `05-environment-reference-pack.md` (6 environments with palettes, lighting cheat sheet). PDFs in `creator-pack/pdf/` (rebuild with `python3 creator-pack/build_pdfs.py`). Use the library for new story ideas, but always re-cast and re-name the town.

## Narrator voice v2 (chosen by the user on 2026-11-28 — use for ALL new videos)
- Male, high-pitched "viral TikTok storyteller": Kokoro `am_adam`, generate at speed 0.82, then raise pitch by +6 semitones with plain resampling (`scipy.signal.resample_poly(s, 1000, 1414)`, played back at the same sample rate). This makes it higher and faster (net tempo ~1.16) with NO phase-vocoder artefacts.
- Do NOT use librosa.pitch_shift or similar phase-vocoder shifting for big shifts: the user heard it as "talking into a microphone with water in it".
- After resampling: high-pass 90 Hz, presence boost (2.5–6 kHz band added at 0.5), gentle compression (see `episodes/temple1/make_vo.py`).
- This replaces the af_jessica narrator for new videos.

## Camera language v4 (from a course-preview study, 2026-11-28 — use for ALL new videos)
Every shot gets a JOB. Pick the camera move from what the beat should make the viewer feel, never at random. Helpers in `video-studio/shared/camera_kit.js` (`SHOT.*`, `shake`, `MOOD_COLOR`, `dip`).
| Beat | Shot | How |
|---|---|---|
| Opening / new place | WIDE — establish the world | high + far, tiny slow drift |
| "How big is it?" | AERIAL — reveal the scale | drone orbit, slowly descending, looking down |
| Something is wrong | SLOW ZOOM — builds tension | push-in on a face over 3–5 s, almost static |
| Walking / travelling | TRACKING — smooth side follow | camera parallel to the subject, same speed |
| Chase / escape | ACTION CAMERA | low, close, in front of the runner, handheld `shake()` |
| Sad / love / twist lands | STEADY SHOT — lets the emotion land | locked-off, NO movement ("not every scene needs dramatic movement") |
- Rule of thumb: at most 1 moving shot in a row of emotional beats; the quiet locked shot after action is what makes the moment hit.
- Colour per beat (`MOOD_COLOR`): neonNight (purple + emissive window strips + haze) for mystery cities, coldFog (blue-grey fog) for tension, danger (red/pink, bobbing lights) for action, goldenEmotion (sunset) for the emotional ending. Change fog + hemi + key light together.
- Transitions: hard cuts inside a scene; a short crossfade or `dip()` to black only for time jumps / place changes.
- Plan check before rendering: write the shot type next to every VO line in the shot list; if a line has no clear job, it gets a STEADY shot.

## Channel study: "In This Town" shorts (2026-11-28, 47 shorts, ~35.7k subs) — apply to ALL new videos
Measured from titles, view counts and full-size thumbnails (the videos themselves are blocked by YouTube's bot check here; a screen recording upload from the user works for timing/voice).
- **What wins:** one absurd RULE for a whole town/world, said in the title: "In This Town, <rule>… <2 emojis>". Top hits: a town living on a giant cute animal (4.9M), the rich living above the clouds (1.5M), a town that can never stop moving (1.4M), touching the ground costs money (964k), a monster that only moves in the dark (864k), paid for being unlucky (789k), golden ticket in one cereal box (597k), paid for being embarrassed (554k). Patterns: MONEY / RICH vs POOR rules, a GIANT ANIMAL, a MONSTER with ONE weakness/rule, "everyone has X except me".
- **Part 2 usually loses 80–90 %** of the views (1.5M → 44k, 470k → 118k, 258k → 43k). Make every short a complete story; only make a Part 2 when Part 1 clearly blew up.
- Titles that left the "In This Town" formula did much worse (1.6k–35k). Keep one recognisable series formula.
- **Format:** native 9:16 full-frame (his older 16:9 videos with blurred side bars look cheap — never do that).
- **Captions:** ONE word at a time, big rounded font (Lilita One via `@fontsource/lilita-one`, OFL), pale yellow fill + thick black stroke + drop shadow, pops in, around y≈1130–1200 (over the chest). Key words (numbers, money, rule words) in red/green. → `shared/hud_kit.js` `popWord()`; for this, call `chunks(text, 1)` in make_vo.
- **Game HUD overlays** sell the rule visually: stat bubble over a head (`meter()`: "♥ 100%" → "2%"), red title stamp for twists (`stamp()`: "THE FIRST INFECTED"), game-show target card (`targetCard()`), anime speed lines for shock/anger (`speedLines()`), sparkles/particles for magic. Project heads with `toScreen()`.
- **Look:** bright, saturated, toy-like toon worlds (cyan sky, green grass, pastel houses), flat soft light; horror scenes switch hard to dark blue/red with glowing monster eyes. Thumbnails/first frame = a big expressive face close-up or a monster, with the caption word visible.
- **Shot mix:** very close face shots (often low angle, face fills 40 % of the frame), extreme aerial views of the whole town for scale, monster hero shots from below.

## Blender props (since 2026-11-28, free) — three.js still does all animation
- Install once per cloud session: `apt-get install -y --no-install-recommends blender python3-numpy` (Blender 4.0; the glTF exporter needs numpy).
- Each episode can have `blender/make_props.py`: headless Blender script that builds hero props with bevels, smooth shading, PBR/metal/glass materials and REAL 3D TEXT (labels, plaques, numbers), then exports each prop as GLB into `models/`. Run: `blender -b -P blender/make_props.py -- models`.
- Load in scene.js with `GLTFLoader` (`three/addons/loaders/GLTFLoader.js`); `render.mjs` serves `.glb`. Transparent (glass) meshes: `depthWrite=false`, `renderOrder=2`, no cast shadow. Metal needs the PMREM env map (`scene.environmentIntensity` ~0.35).
- Blender is Z-up, -Y front; the exporter converts so the Blender -Y face points to three.js +Z (toward the default camera).
- Use Blender for things primitives look cheap as: jars/glass, cakes, statues, signs with text, coins, vehicles, buildings with columns/domes. Keep characters in `avatars_block.js` (faces animate there).
- Example: `episodes/smile1/blender/make_props.py` (jar with coins + label, birthday cake with candles, Smile-Tax statue, hill mansion, coin).
- Block faces now also have `flat` (expressionless) and `beam` (big open happy smile).
- CU framing for block avatars: distance ≈ 8.4 × scale, look 0.35 × scale below head centre, so the face sits at y≈700–830 with room for a meter above and the one-word caption on the chest.

## Movement, life and ideas (since 2026-11-28 — use for ALL new videos)
- Movement: follow `motion-director` (motion_kit.js: idle/blink/breath on everyone, eased pose tracks, anticipation + overshoot, distance-synced walks, takes, object physics, camera breathing). Use `applyBlock` instead of `poseBlock` and `faceFrame` instead of `talkBlock`.
- Environments: follow `living-worlds` (life_kit.js: SKY / MID / NEAR layer in every shot — birds, wind, flags, smoke, walkers, cars, pets, leaves, motes).
- Ideas: start every new story with `story-idea-engine` (freshness check + score ≥ 8/10, idea bank).

## Big worlds + styles (since 2026-11-28 — use for ALL new videos)
- Every outdoor location sits inside a full procedural world: follow `big-worlds` (city_kit.js `makeWorld`, keep-clear circles for hero sets, skyline + hills, fog, camera far plane).
- Special looks (flashback, dream, system, plan, joke, counters, titles): follow `motion-graphics-styles` (style_kit.js passes + overlays). Max 3 special styles per video, each with a story reason.

## Playbook v5 (from two measured MIT skills, 2026-11-28 — use for ALL new videos)
- Follow `story-shorts-playbook`: story structure with planted details and 3 failing tries; character big by 1.5 s; few places revisited; **player camera as default** (FOV 55–70, above head, 2+ people in frame 40–60 %, close-ups only 10–15 %); stations per sentence; creeping holds; `safeCam()` on every camera; activity loops for every extra; shock face max twice; comic stickers; QA with `shared/qa.py` after every encode.

## Fine details (since 2026-11-28 — use for ALL new videos)
- Follow `fine-details`: strand hair (automatic), ears + shoe soles (automatic), detailed dogs, 3-scale textures for ground and walls (detail_kit TEX + grassTufts + scatter), lively grade (on by default), and the colour check in qa.py.

## Glitch guard (since 2026-11-29 — mandatory)
- Before every full render: `node video-studio/shared/glitch_check.mjs video-studio/episodes/<name>` (expose `window.__scene = scene`) and fix everything; after the encode: `qa.py`. Follow `glitch-guard` for new assets (3-angle sheet) and reported glitches (fix in the shared kit).

## Pace and polish + living objects (since 2026-11-29 — use for ALL new videos)
- Follow the `pace-and-polish` skill: VO gaps 0.15–0.3 s, no forced scene minimum (scene = speech + short tail), 2–3 shots per sentence,
  light rig with one mood per beat + rim light on every character (`light_kit.js`), foreground cards only when the place really has them.
  After the encode: `python3 video-studio/shared/pace_check.py video-studio/episodes/<name>`.
- Objects that come alive: `shared/alive_kit.js` → `addEyes(model, { pos, spread, size, lid })` + `ctrl.set(t, { open, look, mood, squeeze, glow })`,
  `wakeCurve(t, t0)` for "it opens its eyes". Put eyes where nothing covers them (music sheets, cloth), and make hero props `userData.noBlock = true`
  so safeCam does not shove the camera into them. Mouths come from the object itself (piano fallboard, mailbox door, popping toast).
- Music an object plays: make_audio.py writes `melody.json` (note times + key index); scene.js presses the keys from it → picture and sound stay in sync.
- First episode with all of this: `episodes/alive1` ("Things Come Alive on Their 100th Birthday", Willowmere).

**Render queue (many episodes in a row):** background shell tasks are stopped after at most 2 h, so long chains of `until grep …; ./render_queue.sh` die. Put episodes into `episodes/QUEUE.txt` (one per line) and start `nohup setsid ./queue_runner.sh > queue_runner.log 2>&1 &` once — it renders them in order, skips finished ones, and picks up lines added later.

**Real objects (object-craft):** never place a named prop as a single box — use `shared/prop_kit.js` (timberHouse, cart, barrel, crate, marketStall, well, lantern, archGate, cumulus …) or build a new multi-part object by the `object-craft` rules and add it to the kit.

**Creatures + readable darkness (creature-craft):** animals and monsters come from `shared/creature_kit.js` (horse2, beast, bird, dragon, ghost, troll), never from boxes. Night/cave scenes stay readable: `night = 0` + mood night + moon key, warm practicals, rim and fill; `bright_check.py` must say OK (it runs in render_queue.sh).

**Skies + backdrops (mood-skies):** every exterior has a near/middle/far backdrop (props → `treeWall`/houses → `horizonRing`) and a sky that tells the time (night: `nightSky()` moon + stars; day: `cumulus` clouds). Never a flat green or empty background — check low-angle shots, debug with `pick.mjs`.

**Moves (move-library):** characters act with `shared/move_kit.js` (85 moves, `M.move / M.blend / M.sequence`): a gesture per speaking beat, a full-body move per emotion, every narrated action shown, varied idles for crowds.

**Water (living-water):** seas, lakes, rivers and ponds come from `shared/water_kit.js` (ocean with moving waves, glints, depth colour, sky reflection, foam; splash/ripples/stream) — never a flat blue plane.

**Production upgrades (2026-11-29) — use in every new episode:**
0. BEFORE make_vo: STORY.json + `story_plan_check.py` (skill story-architect; horror also horror-dread). build.sh refuses a failing plan.
1. `story_check.py` after make_vo (score ≥ 7) — skill story-doctor.
2. Emotion tags on lines (voice-emotion).
3. Lip-sync runs automatically (lip-sync; list every speaking avatar in the SPEAK map).
4. Props in hands via hand_kit (hand-props).
5. Indoor scenes from room_kit (interiors).
6. Effects from fx_kit on the magic/danger beats (vfx).
7. 2–4 purposeful transitions + camera tricks (cuts-and-camera).
8. Foley per action/surface + matching music mood (sound-world).
9. Recurring characters from cast/ (character-bible).
10. After upload: log the stats (performance-loop).

## Series + upload (since 2026-11-29)
- Multi-part stories: plan and write every episode from `python3 shared/series.py prompt <slug> <n>` and log it afterwards (skill `series-engine`). Map/diagram/fact cards and the "DAY 7" counter come from `shared/info_card.js`.
- Before every upload: `python3 shared/seo_pack.py <ep> …` → `out/<ep>_upload.md` (skill `upload-launch`).
- After QA and before upload: run the `ship-gate` (SHIP / FIX / KILL + own-contribution line). Stats screenshots → `performance-loop` curve fix list; new ideas → `story-idea-engine` outliers and comments.
- Before writing a new script: ask the user about humor (skill `story-voice`, default no humor) and keep narration free of story clichés (story_check flags them).
- build.sh now: early word check on the mix (before frames), smoke test + shot guard before rendering, `--preview` = 10 fps draft (≈3× faster), look.json → channel grade. Use `--preview` first for every new episode, then the full render.

## MANDATORY skill pass before every scene (user feedback 2026-11-30: "you have all these skills but you don't use them")
The japan stories (kappa1/shop1/kumo1) were built with a new kit and forgot the existing skills: empty river backgrounds, a cluttered/buggy shop. Never again:
1. **Before writing scene.js**, list every location and for each one write which skills fill it:
   - background → `mood-skies` (horizonRing / treeWall / nightSky) + `big-worlds` (town, skyline, many houses/trees) — what does the camera see BEHIND the hero in every shot?
   - life → `living-worlds`: at least 3 kinds per location (fireflies, mist, birds, smoke, swaying lanterns, ripples, falling leaves, walkers)
   - surfaces → `fine-details` (textured ground, grass tufts, dirt, weathering), objects → `object-craft`, rooms → `interiors` (furnished, never an empty box)
   - characters → `acting` (lookAt / flinch / listen), `lip-sync`, `hand-props`; creatures → `creature-craft`; **dragons → `dragon-motion` (dragonMove: idle variety, walk, fly, takeoff, land, roar …)**; water → `living-water`
   - people → **`body-motion`** (bodyLife / talkBeats / reactTo on every character); look → **`cinematic-lens`** (DOF in close-ups, motion blur, god rays, dust); first 2 s → **`hook-lab`**; ending → **`comeback-engine`** (end card; NO series badge — user rule); new models → **`auto-frame`** (model_check, frameOn)
   - humor scripts / joke timing → **`storytime-comedy`** (snap→hold, reaction close-up + 0.8–1.5 s silence, film_gate.py before upload)
   - hits, corrections, reveals, dreams → **`impact-fx`** (anime impact once per video, hit-stop + combo on fights, typewriter correction, glitch, spotlight)
   - stickers / titles / props appearing → **`motion-presets`** (`anim: 'auto'` on every sticker, `land()` for drops, `decay()` for slides)
   - shots → `cuts-and-camera`, `shot-guard`; sound → `sound-world`, `music-library`; voices → `voice-emotion`; story → `story-doctor`, `story-voice`
2. `shared/skill_gate.py <ep>` runs first in build.sh and **stops the build** if a skill is missing (background, ≥ 3 kinds of life, detail, acting, rim light, night sky, water kit, furnished interior).
3. `shared/background_check.py out/<ep>.mp4` runs after the encode and flags videos where > 15 % of the seconds have an empty-looking background.
4. Props/creatures near the camera: keep them small and in their own space. A huge lantern, teapot or bag in front of a face is clutter, not detail.

## Lessons from dragon1 "The Dragon Who Applied at the Bakery" (2026-11-30, humor: strong)
- Plan a **floor plan** for every interior before writing shots (camera side = +z, see-through front wall), and keep every speaker turned ≤ 45° away from that side.
- Use camera helpers by **world angle** (`cuW(av, worldAngle)`, `gcuW(worldAngle)`), not by an angle relative to the character: after a character turns, a relative angle silently puts the camera behind the head.
- A character that **speaks** faces the camera side: `lookAt` only while silent (the `LA()` helper in dragon1). Otherwise half the close-ups show the back of the head.
- A prop that one scene grips (parented to a hand) and another scene places in the world must be re-parented to the scene first (`free()`), because frames render out of order.
- Jokes for "humor: strong": rule of three with an absurd 3rd item, a deadpan one-word reply ("No."), a running gag that pays off on the 2nd time (sneeze 1 burns the hat, sneeze 2 turns the clipboard into a croissant), a visual gag sticker on each joke beat, and a sign card at the end.
- `skill_gate.py` now also counts timberHouse / marketStall / treeWall as background set dressing.

## Lessons from dragonegg1 (2026-11-30, fixed in the tools afterwards — video not re-rendered)
- **Contrast lives in the light, not the encode.** setupStage now builds the light rig with `punch: 0.45` (light_kit `rig.punch`: key + rim up, fill/hemi down); override with `setupStage(TL, { punch: 0.3 })` for soft scenes. Day sky top ≥ `#6aa6ee` (mood-skies rule 5). eq/curves in the grade made the measure worse.
- **`./build.sh <ep> --preview` now runs `hook_check.py` + `contrast_check.py`** (per-scene contrast with a reason: "no highlights" vs "shadows lifted"). Fix both before the full render.
- **Dragons/winged creatures:** `frameOn` frames them by core points automatically (auto-frame).
- **Hook:** a cut or crash zoom inside the first 1.8 s even if scene 1 is longer (hook-lab rule 5).

## Lessons from the meme videos meme1–3 (2026-11-30, humor: strong)
- **Meme videos:** pick viral memes with NO real people, scandals, religion or other creators' characters; use the meme's format/joke, build our own cast and town. Look `looks/meme-town.json` for all of them.
- **Close-ups:** never `frameOn([oneHead])` — a single point is a zero-size box and the camera sat inside the head (frame_kit now pads tiny boxes). Use `face(av)` = head-top + chin points (see meme1–3 scene.js).
- **Camera vs. bystanders:** before a close-up, check that nobody stands between the camera direction and the face (meme3: the mayor's CU was shot from behind Dex). Camera `dir` should be within ±60° of where the character faces, on the side away from the other person.
- **Tree walls behind the set:** wide shots of spread-out characters push the camera far back — into the `treeWall` ring (meme3 lake shot was all green). Keep the ring radius > camera distance + 6, or frame such shots by hand.
- **Contact sheets:** `python3 shared/contact_sheet.py <ep> out.jpg t1,t2,…` (PIL; ffmpeg crashed with many inputs). Two stills per scene before every preview.
- **Render time here:** ~1.5–2 s per frame with 4 workers (50 s video = 25–45 min). Run `build.sh` in the background without a short timeout; a `timeout 1500` killed the meme1 preview at 90 %. Chain several episodes with a detached script (nohup setsid), not a 2 h background task.
- **Glossy look:** `shared/gloss_kit.js` (glossy/glass/bubbleMat/finish) — Frutiger Aero town in `episodes/meme3`.
- **Covers:** `shared/tools_cover/cover_shot.mjs '[[t,cam,look,fov,out]]' <ep>` (uses the scene's `window.COVER` layout) + `thumbnail_free.mjs bg out '{"top","bottom","tag",…}'`. Pick a cover time far from a cut (a whip blur ruined one try).
- **Inline comments:** twice an edit put code BEHIND a `// comment` on the same line (meme3: the path and the folks of the noon scene never ran; story_kit: initHUD). Put comments at the end of the LAST statement or use `/* */`. `contact_sheet.py` now runs `code_guard.py` first, so stills are never judged from broken code.
- **meme2 review (1 fps):** the calendar shot showed Leo from behind and the "TOMORROW!" sticker sat on top of the caption → stickers stay out of the caption band (y 1100–1300) and a character reading something is filmed from the front with the object as an overlay card; a lying character + DOF + whip in the same 0.5 s turned into mush (one effect per beat).
- **Captions on the spoken word (2026-12-01):** `shared/caption_align.py <ep>` runs in build.sh after make_vo: faster-whisper word timestamps on each VO line, matched to the known script words, misses interpolated. Checked on meme1: the old length-based estimate was up to 0.8 s late ("karate." appeared in the pause); the aligned "Ours" lands at 2.75 s right after the measured pause 2.35–2.77 s. WhisperX was reviewed and NOT installed (PyTorch/GPU, several GB) — faster-whisper is enough because we know the text.

## Lessons from mog1 "In Chiselton, Every Argument Is Settled With a Mog Battle…" (2026-12-01, humor: strong)
- **Audience around a stage:** a crowd IN FRONT of the stage filled the lower half of every stage shot with backs and raised arms. Put spectators in two groups at the SIDES (x ±4…6), turned toward the stage centre; keep the centre line free for the camera. Wide shots still show them.
- **Props that stand on a set all the time** (ribbon posts, signs, poles) cut through close-ups in other scenes. Show such props only in the scene that needs them (`visible` in hideAll + the one scene).
- **Look-downs hide block faces:** `lookAt` to a low target (toddler, cat) + a "loser" head drop pitched the head so far down that only the hair showed. Use `lookAt(av, p, { maxX: 0.12 })` and a small head drop (≤ 0.15); for a deadpan punchline look at the CAMERA.
- **Mirrors / walls:** a "camera in the mirror" close-up needs ≥ 2.5 m between the character and the wall, or frameOn puts the lens inside the mirror frame (brown frames). Over-the-shoulder at the mirror = raw camera behind the character.
- **Joke stickers on the edge:** head-anchored stickers ("MOGGED") were cut at the frame edge when the character stood at the side. Punchline stickers sit at a FIXED screen spot (x 540, y 470).
- **Mog / face-off shots:** two characters side by side facing the camera, chin up, slight lean back (`MOG()` pose in mog1), slow push-in with `pad ≥ 1.4` (1.2 cut the heads); the loser drops his head a little + sad face + deep boom.
- **Music:** `foley.phonk(d, bpm, root, intensity)` — own drift-phonk bed (cowbell riff, sliding 808, clap, hats) for trend / "edit" / stare-down moments; raise `intensity` and gain for "the music got louder".
- **Covers:** `thumbnail_free.mjs` now takes `bottomSize` / `bottomTop` — long bottom lines wrapped and were cut off (keep the bottom line short or set 100 px).
- **VO key clash (found 2026-12-01 when re-mixing mog1):** a voice line keyed `final` wrote `audio/final.wav` — the same file build.sh uses for the loud-normalised master, so the line was overwritten. build.sh now stops on VO keys `mix` / `final`; name such lines `finalround` etc.
- **Real music (mog1 v2):** the user rejected the code-made phonk; real Pixabay tracks are in `video-studio/music/` (LIZENZEN.md) and load with `foley.music_track(name, D, offset)`. Swapping the music of a finished video needs no re-render: re-run make_audio, loudnorm, then `ffmpeg -i old.mp4 -i final.wav -map 0:v -map 1:a -c:v copy`.

## Stopping a running build (dog1 2026-12-09)
`setsid nohup ./build.sh …` starts its own process group. `pkill -f build.sh` leaves its children (make_audio.py, render.mjs) running as orphans, so a restarted build then competes with them for CPU and the same output files. Stop it with `kill -- -$(ps -o pgid= -p <build pid>)`, then check with `pgrep -fa "make_audio|make_vo|render.mjs"` that nothing is left before restarting.

## Film gate and quiet / sad stories (dog1 2026-12-09)
The film gate counts a frame pair as "fast" only below the cut threshold max(8, 3·median+2). A film with mostly locked-off shots has a tiny median, so its real moves (running, walking) are classed as cuts and the score drops to ~0 (dog1: 0.006 RED). Fix without making a sad film jumpy: let every fixed camera FLOAT slowly around its look point (orbit ±0.16 rad over ~12 s + 10 % slow push in/out, see dog1 scene.js "FLOAT"). It keeps all framing and took dog1 from 0.006 RED to 0.129 GREEN in the full render (the scaled estimate said only 0.058, so the estimate is conservative). Plan this from the start for slow genres, and estimate before re-rendering: scale the measured frame differences and recompute the gate formula.

**Delivery of a finished video the user has seen:** `video-studio/shared/deliver.sh` (cover, then video, cover and description on branch `videos`; `DRY=1` makes only the cover).
