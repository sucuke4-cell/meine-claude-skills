---
name: rook-2d-studio
description: "Builds the user's long 2D cartoon survival videos for the channel 'Rook Survives' (16:9, 6-10 min, '60 Days Trapped in…' format) with free code: canvas-drawn places, the rigged character Rook (front / side / back view) and Pebble the cat, flashlight darkness, day cards, supply HUD, comment-choice overlays, Kokoro narrator bm_lewis, procedural music and SFX with an automatic level guard, plus TikTok clips. Includes the self-checks that stop the mistakes the user found in episode 1. Use for every Rook episode, for any 2D survival/day-counter story, and when the user asks for a long YouTube video in this style."
---

# Rook 2D Studio

Folder: `video-studio/rook2d/` (shared code) and `video-studio/rook2d/episodes/<ep>/` (one folder per episode).
Everything is free: HTML canvas + Playwright Chromium + ffmpeg + kokoro-onnx. Never use paid tools (Vsub etc.).

## The look (channel identity – keep it)
- Flat cartoon, thick black outlines (5 px), round white face, dot eyes, thin black stick legs.
- **Rook**: yellow raincoat, green beanie with red pompom, round glasses, brown backpack. **Pebble**: small grey cat, white chest.
- Dark painted places, light comes from the flashlight (darkness layer with a cone cut out), lamps, exit signs.
- Narrator: Kokoro `bm_lewis`, speed 0.88 (user picked voice no. 2 on 2026-11-30). Third person about Rook + "What would YOU do?" questions.

## Pipeline (run from `video-studio/rook2d`)
```bash
pip install kokoro-onnx soundfile          # once; model files go to .models/ (see below)
python3 shared/story_check.py episodes/<ep>     # 1. logic of the days  -> must say STORY OK
python3 shared/tts.py episodes/<ep>             # 2. narration.wav + timeline.json
node shared/render.cjs episodes/<ep> stills     # 3. (no web server needed: render.cjs serves files via page.route)
                                                #    4. 2 stills per line -> LOOK at contact sheets, fix
python3 shared/rook_gate.py episodes/<ep>       # 4b. (+ stills must print 'QA warnings 0')
python3 ../shared/background_check.py episodes/<ep>/stills   # 4c. ≤ 15 % flat stills BEFORE the full render
                                                #     SKILL GATE: every scene has background, ≥2 life kinds, expr + eyes, ≥2 shots, lighting
node shared/render.cjs episodes/<ep> full       # 5. video_only.mp4 (runs the gate first, exit 5 if it fails; prints page errors + facing warnings)
bash shared/render_resume.sh episodes/<ep> 16 4  # 5b. USE THIS: 16 chunks, 4 at once, survives container restarts (re-run = resume)
python3 episodes/<ep>/sound.py                  # 6. mix.wav with level guard (prints auto-fixed windows)
ffmpeg -i video_only.mp4 -i mix.wav -af loudnorm=I=-14:TP=-1.5 -c:v copy -c:a aac ...   # 7. final
python3 ../shared/background_check.py <final.mp4> episodes/<ep>/timeline.json  # 8. no empty/flat backgrounds (FAIL > 15 % flat seconds)
python3 shared/parts.py episodes/<ep> <final.mp4>   # 8. TikTok: the WHOLE story as Part 1/3, 2/3, 3/3 (cuts in parts.json at cliffhangers)
python3 shared/clips.py episodes/<ep> <final.mp4>   #    optional extra highlight clips (clips.json)
node shared/covers.cjs episodes/<ep> <ThumbName>    # 9. TikTok covers (covers.html: window.COVERS) + Thumbnail_<ThumbName>.png (thumb.html: thumb())
```
Model files: download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0) into `video-studio/rook2d/.models/` (git-ignored).

## Files
- `shared/lib.js`: drawing helpers (path, circ, line…), Rook front rig v1, station background.
- `episodes/<ep>/bg.js` (since ep.2): the episode's own cached backgrounds (`cache('name',()=>{…})`), loaded in film.html after engine.js. Keep shared/engine.js for reusable code only.
- Engine helpers added in ep.2: `tipCard` (automatic from script.py `tips`), `snow()`, `breath()` (visible breath = cold), `frost()`, `candle()`, `daysBadge()`, HUD `temp`, icons soup/cereal/crackers/bag/radio, `cat({sweater,grump})`, side rig `armMode:'point'`. audio_kit: `wind`, `whistle`, `crack`, `shatter`, `heli`, `engine`, `radio`.
- `shared/rigs2.js`: `rookSide()` profile walk (knees bend, arms swing, feet don't slide), `rookBack()` walk / climb / hit, `travel()` (ease in/out, phase from distance).
- `shared/engine.js`: cached backgrounds (platform, train, hall, kiosk, camp, tunnelA, tunnelB, shaft, outside), `rook()` front rig, `cat()`, `lighting()`, HUD, captions, day cards, `walker()`, `dayFlip()`, `montageDay()`, `bench()`, `rocks()`, `mouse()`, `countdownBadge()`. The frame engine reads `timeline.json`.
- Episode: `script.py` (scenes with day range + reason), `scenes.js` (one `SC.<id>` per scene: `shots[]` per line, `draw()`, optional `hud()`, `choice()`, `post()`), `sound.py` (cues), `film.html`.

## Hard rules (from the user's feedback – never break)
1. **Facing:** walking = `rookSide` (profile, `dir` = direction). Climbing / walking away / into a tunnel = `rookBack`. Front `rook()` ONLY when standing, sitting or lying. Use `walker()`: it walks side-on and turns to the front ~0.2 s after arriving. The engine logs `FRONT rig used while walking` into `window.QA`; render.cjs prints it; it must be 0.
2. **Days must make sense:** every jump of more than 1 day needs a visible reason: routine montage ("Every morning…"), `dayFlip()` counter, tally marks growing, HUD supplies falling. Urgent events get an immediate reaction (Pebble runs → Rook follows the same night, NOT 6 days later). `story_check.py` enforces this.
3. **Numbers must add up:** food/water/battery in the HUD must match the narration (24 cans, half a can per day → ~48 days; flood leaves 4 cans…). Change the HUD whenever the story changes the supplies.
4. **Sound under the voice:** voice is the reference; music ≈ 18–20 dB under it; SFX ≥ 6 dB under it; water / rain / rumble are quiet beds (BED bus, 0.015–0.03). `audio_kit.finalize()` measures every 0.5 s and lowers music/SFX/beds automatically (prints how many windows it fixed). If one scene shows many fixes, lower its cue levels in `sound.py` instead of relying on the guard.
5a. **Ambience only when it is on screen (user 2026-12-08, ep.4):** no wind/weather bed under whole scenes "for atmosphere" – a wind bed for 15 min got annoying. Wind only in storms, blowing sand, or when the narration names it; crickets only at night; fire only when a fire burns. Calm scenes get NO bed: music + action sounds carry them.
5. **No hiss:** only low-passed noise (`movavg`), never raw white noise.
6. Captions: ≤ 6 words per chunk, never a single orphan word, white with black outline at the bottom; HUD top-left, choice boxes top-centre.

## Story recipe for an episode (≈ 8–9 min, ≈ 1150 words)
Cold open at the scariest day (badge countdown) → "let's go back to day 1" → arrival → first night → exits sealed (choice A/B) → supplies found + the math → camp → routine montage → companion → a loss (light/flood) → mystery clue with a deadline day → failed search → crisis + countdown → deadline day: the choice (same night) → long struggle montage → escape → twist that re-frames the clue → teaser "DAY 1." + question to YOU + subscribe.

## Self-improvement loop (user's wish 2026-11-30)
- Before building: check which skills fit (story-doctor rules, motion-director rules, sound-design levels, pace-and-polish).
- During building: render stills after every bigger change, read the contact sheets, fix at once (do not wait for the full render).
- After each episode: write every new lesson into THIS file (section below) and push the repo, so the next session starts smarter.

## Real survival + learning (user feedback 2026-12-01 – most important rule)
The user: "it's a survival account – he must really SURVIVE. Until now the days pass, but he does nothing real to survive. Add general knowledge so viewers learn something."
- **Every scene shows Rook DOING a concrete survival task, step by step** (not just "days pass"): find/clean water, ration food, keep warm, build shelter, make light, treat a wound, signal for help, keep a routine against panic.
- **Each task explains WHY with a real, correct fact** (e.g. Rule of 3: ~3 min without air, ~3 h without shelter in extreme cold, ~3 days without water, ~3 weeks without food; boil water ≥ 1 min to kill germs; insulate from the ground first – it steals heat faster than air; layers trap warm air; cotton is bad when wet).
- Show it on screen as a short **SURVIVAL TIP card** (icon + ≤ 8 words), 6–10 per episode, plus a recap of the tips in the description. Keep tips correct and safe: never show something that would hurt a viewer who copies it (no fire/fuel heaters indoors without air → carbon monoxide; no eating unknown food; no drinking untreated water). If a tip has a danger, Rook says it ("never in a closed room").
- Mistakes teach too: Rook does one thing wrong, it goes badly, the narrator explains the right way.
- Plan check before writing: list each scene → task → fact → tip card. story_check must also find ≥ 1 task per scene.

## Realistic supplies + real how-to depth (user feedback 2026-12-05 – as important as "Real survival")
The user on ep.3: "Go much more into detail on HOW you really do things – e.g. the fire: how you really make it, what you need, which techniques. And the cans: after 20 years unused, there would be no good food left. Only use cans where it makes sense that there are any and that they are still edible. The videos should be really realistic in content and tips."
- **Every supply needs a believable source** (write it in script.py `survival['realism']`): what Rook carried (backpack: bottle, bar, knife, lighter, first-aid kit), what the place really has (a fishing hut used last season, a store that closed last month, an emergency box WITH a date), or what nature gives (fish, mussels, seaweed, rainwater, plants he can name safely). A place abandoned for years has NO edible food left. Old finds become a teaching moment: Rook checks the date and the can – rusty, bulging, dented on the seam, hissing or bad smell = throw it away (botulism risk). Canned food: best within ~2–5 years.
- **Fewer topics, more depth:** 4–6 survival skills per episode, each shown in 3–6 concrete STEPS with materials and technique, instead of 9 one-line tips. Use the on-screen `howTo(title, steps, k)` panel (engine.js) while the narrator walks through the steps, plus close-up shots of the hands/materials.
- **Depth checklist for a skill (example fire):** what you need (tinder: dry grass, birch bark, cotton fluff with petroleum jelly, dry seaweed won't work; kindling: pencil-thin dry sticks; fuel: wrist-thick wood) → where (rock/sand, out of the wind, away from shelter, clear the ground) → how to lay it (teepee / log cabin, air gaps) → how to light it (lighter/matches kept dry; ferro rod scraped toward the tinder; bow drill = hard, takes practice; magnifying lens only in bright sun) → how to keep it going (feed small to big, don't smother it) → how to put it out (drown, stir, drown again). Every big skill gets this kind of breakdown: water (collect → filter through cloth → boil ≥ 1 min), shelter, signalling, first aid, fishing (hook, bait, where fish are), navigation.
- **Realism check before writing:** for each scene ask "would this really be there / really work / how long would it really take?" Times and numbers must be real (a bow drill fire can take a beginner hours; a fish on a nail-hook can take days). If something is a lucky shortcut, say so.
- `howTo(title, steps, ltl, times)` in engine.js: panel on the LEFT (x 50–810, y 184+), steps appear at `times` (s), finished ones get a green tick. While it shows: Rook and the action stand right of centre (world x ≥ 700), no labels/bubbles on the left, close-ups of the hands/materials on the right. Tested 2026-12-05.
- **Screen zones vs. Rook's head (ep.3 v2 stills check, 2026-12-05):** compute Rook's SCREEN x before placing him: `(wx-cam.cx)*cam.z*1.5+960`. In any line with a tip card (screen x 1170–1870, y 150–300) his head must be at screen x < 1050 – in the storeroom shot (z 1.45, cx 470) world x 560 put his face UNDER the card; fixed with world x 420. Labels in a row need ≥ 200 px between centres at 36 px font (RUST/BULGING/HISSING touched at 170 px). Labels never go where the howTo panel is (x 50–810, y 210–520 with 4 wrapped steps): move them to x ≥ 1300 when no tip card shows. `dayFlip(day,k,y,X)` now takes X: when a howTo panel is up during a day montage, put the day card at (X 1150, y 450), not the default top centre.
- **New cuts → re-check every part's cover + caption (ep.3 v2):** after moving `parts.json` cuts, list which scenes each part really contains (timeline scene starts vs. cuts). The v1 cover 2 said "THE LAMP TURNED ON" but in v2 the lamp moment opened part 3 – cover text, cover picture (`covers.html` scene(n)) and the TikTok caption must all show something that happens IN that part. Then look at the covers: face below the title lines (zoom 1.0 keeps him low; z 1.3 put his face under the title).
- **Water sounds = single drops + bubbles (user 2026-12-05: rain/water sounded weird in ep.3):** audio_kit v6 rebuilt `rain`, `water`, `surf`, `splash`, `drip` (no more filtered noise / laser drip). Same `v` values still give the same loudness. Details + spectrogram check: skill sound-design.
- **Fire on screen = fire in the sound:** audio_kit v5 `crackle(t0,d,v)` (soft roar bed + random wood pops) from the moment the fire is lit until the scene ends, and `boil(t0,d,v)` for a rolling boil. Signal fires, cooking fires and drying fires all get it.
- `story_check.py` enforces it: food/supply words (can, cans, canned, supplies, rations …) need `survival['realism']`; ≥ 3 scenes need `survival['steps']` (≥ 3 steps each).

## Lessons learned
- 2026-11-30: the user wants the TikTok version as the **full story split into parts** (Part 1/3 …), not loose highlight clips. Cut each part right after a cliffhanger line (ep.1: after "Two eyes glow in the dark…" and after "Tomorrow is day forty-one."), show PART n/N under the title and "FOLLOW FOR PART n+1" in the last 5 s.
- 2026-11-30 ep.1 v1: front-facing walk and climb looked bad → side/back rigs. Water bed too loud → BED bus + guard. "Pebble runs, Rook waits 6 days" made no sense → same-night reaction + countdown device.
- `np.convolve` with long windows on 9-min audio takes minutes → use `movavg` (cumsum).
- Lying pose: `rook(x,y,{lie:1})` rotates around the feet; head goes LEFT by ~243 px at scale 1.05; body spans y±48 → place y = surface − 48.
- Portrait-safe captions are not needed here (16:9), but TikTok clips put the 16:9 frame on a blurred 9:16 background with titles above/below; use `textfile=` for text with apostrophes in ffmpeg drawtext.
- 2026-12-01 ep.2 (Frozen Mall) – found in the stills and fixed before the full render:
  - **Supplies logic in the PICTURE too:** the narration said the last battery died on day 35, but day 38 still showed a flashlight → after a resource runs out, swap the prop (glow sticks). Check every prop against the HUD numbers.
  - **Camera must stay inside the painted 1280×720 world** (black borders at zoom/edges) → engine now clamps CAM; zoom < 1 is not allowed.
  - **Lying on the floor:** pivot y ≈ 612 (body straddles the floor line), on a bed: bed top − 48. With pivot FL−48 Rook looks like he floats in front of the wall.
  - Close-ups (z ≥ 1.8) put the face under the captions → frame faces at cy ≈ 420–470, z ≤ 1.8.
  - Captions break at ≤ 30 characters as well as ≤ 6 words (long numbers in words made one line wider than the screen).
  - Choice boxes shrink their text to fit; overlays (labels, timers) never sit where the SURVIVAL TIP card is (top-right) or on a face.
  - Climbing the escalator: the camera must follow the walker (shot as a function of ltl), else he walks out of frame.
  - Sound: when the level guard fixes > ~100 windows, the music is too loud at the source → scale MUS/SFX down in sound.py (ep.2: MUS ×0.55 brought 180 → 79 fixes).
  - TikTok parts: balance the lengths (ep.2: 4:12 / 4:15 / 2:08) by picking question cliffhangers, not just the biggest twist (that would make part 1 = 5:36).
  - **Parallel render crash went unnoticed:** a shot function returned `undefined` exactly at a line change (camFor passes the full previous-line duration / a slightly negative time) → one Chromium crashed, the joined video was 1 min short. Fixes: clamp every sub-shot index; engine falls back to a wide shot and logs it in QA; `stills` now also runs every line change (−0.2/−0.05/+0.05 s); render_par.sh stops if any part is missing. ALWAYS compare the final length with timeline.json total + 2 s.
  - background_check.py on the final video (cards excluded): ep.2 had 16 % flat seconds, mostly the dark cinema and close-ups on plain walls → night interiors need painted detail (panels, frost, sconces, seat lights) + a soft fill cut (L ≥ 0.2), plain walls get posters/racks. Check it with test frames before the full render.
  - Voice margin: use `finalize(..., limit_db=-9)` → 95 % of speech ≥ 8 dB over music/SFX (with -6 only ~6 dB).
  - **TikTok covers** (one per part, 1080×1920): `episodes/<ep>/covers.html` – scene drawn at CAM z=1.0, centre 608 px of the 16:9 frame scaled up; Rook's head at ~45–50 % height, 3 short lines + red PART n/N label in the top half (never over the face), nothing important in the bottom 450 px / right 140 px (TikTok buttons). Pre-fill the canvas with the wall/sky colour, else a black band shows above the world. Always deliver covers together with the parts.
  - Survival tips must be correct AND safe; state the danger (CO, never rub frostbite, eating snow cools you) and add "In a real emergency, call your local emergency number" to the description.

- 2026-12-05 ep.3 (Lighthouse Island) – found in the stills and fixed before the full render:
  - **No web server:** `python3 -m http.server &` / `setsid nohup` get blocked in the cloud session → render.cjs and covers.cjs answer every `localhost:8770` request from disk with `page.route`. Never start a server.
  - **Layered sets for water:** an animated sea drawn over a cached background covered sand, rocks and the lamp-room floor → split every sea location into `bg` (sky + far stuff) → animated `water(...)` (with `y1` bottom) → `bgFG` (sand/rocks/floor/frames) and wrap it in a `<name>Set(lt)` helper. rook_gate counts `xxxSet(lt)` as background + life.
  - **Caption zone:** world y > ~620 (z = 1) lies under the captions. Lying bodies need a raised cot (bed top − 48) or y ≈ 556 on rocks; feet stay above the caption band.
  - **Choice boxes over faces:** engine `choice()` takes `y` (default 300) → use `y:200` when Rook stands centre. Labels never in the top-right tip-card area (ep.3 "FASTER THAN YOU WALK" was half hidden → moved under it).
  - **Climbs:** `rookBack({mode:'climb'})` Y from 700 → 440 and the camera cy from 560 → 300 as a function of ltl, else he leaves the frame.
  - **Lightning:** a flash held for 1/3 s turns whole stills milky white → `lightning()` must be a short decaying flicker (~0.07 s). sound.py syncs `thunder()` to the same hash.
  - `window.TIP_ICON` per episode (ep.3 ⚓) – tipCard shows it instead of ❄.
  - audio_kit v4 sea sounds: `surf` (wave swells), `splash`, `gull`, `horn`, `thunder`, `cough` (engine).
  - Sea episode: BED surf everywhere pushes the guard to 170 fixes → `m.MUS*=0.5; m.SFX*=0.7; m.BED*=0.75` (137 fixes, median −4.7 dB, voice stays clear).
  - **Sea + sky = "empty" backgrounds:** first full render had 43 % flat seconds (background_check) – smooth gradient sky and open water. Fix BEFORE the full render: outlined + shaded clouds `cloudsL`, `farIslands` on the horizon, `sunRays`, `stars`, ripple texture in `water()` (default 130 dashes), window sky layers (`lampSky_<mood>`) + gulls behind glass. Measure test frames with peek + the check's formula (top 5–55 %, flat < 2.5) – target < 0.70 per frame.
  - render_par.sh: never name your own log `render_*.log` in the episode folder (the script greps those, set -e aborted the join). Use `render_par.txt`.
  - TikTok parts: a long title line ("ON A LIGHTHOUSE ISLAND", 22 chars) was cut off at fontsize 80 → parts.py now fits each title line into ~980 px. Always look at one frame of each part before delivering.

- 2026-12-08 ep.4 (Desert Ghost Town) – lessons, most of them now enforced by tools:
  - **Automatic framing QA (engine `frameQA`)**: every frame records Rook's head on screen (`HEADS`) and the visible tip card (`TIPBOX`). `render.cjs` prints `QA TIP CARD over the head: <scene> line n` and `QA HEAD out of frame` (half cut at an edge; fully outside is fine during camera moves). Target: **0 QA warnings in `stills` before the full render.** Tip card = screen x 1170–1870, y 120–390 → Rook's head at screen x < 1050 on tip lines.
  - **li = −1 bug (fixed in the engine)**: for ~0.4 s before the first line of a scene, `draw()` got li = −1 and drew its `else` branch (wrong set, Rook off screen). The engine now passes `max(0, li)` and a negative ltl.
  - **Held silences in the narration**: write `"text||1.8"` in script.py → tts.py adds 1.8 s of silence after the line (stored as `hold`). Use ≥ 3 for story_plan_check.
  - **`shared/sync_meta.py episodes/<ep>`**: copies changed `tips`/`steps` from script.py into timeline.json WITHOUT re-running TTS (refuses if a line's text changed). Tip/step indices shift when you cut lines – re-check them.
  - **`shared/life.js`**: birds, smoke, fire, drip, bubbles, sparks, flash moved out of ep.3 scenes.js – load it in film/covers/thumb.html after engine.js.
  - **Props drawn upright on a lying Rook** (scarf over the face): never call a standing-pose prop on `lie:1`; rotate it (`scarfLie`: translate to the feet, rotate −90°). Lying Rook: head is ~232·s LEFT of X → keep X ≥ 520 at z 1.3, and y ≈ 585 on a floor so the body stays above the caption band.
  - **bigNote** (handwritten notes): box sized to the lines, text 92 px (74 px for 3+ lines) – 62 px looked tiny in a huge box.
  - **Inserts on details** (footprints, a box): leave Rook out of the zoomed shot, else his head is cut off at the top.
  - **story_plan_check long format**: STORY.json is generated from timeline.json (one beat per scene, voice_s = line durations − holds). A scene may carry extra jobs with `"also": ["clock"]` (cold open with a "5 DAYS WATER" badge = hook + stakes + clock; SOS scene = reversal + reveal).
  - **Sound with earshot + orchestra**: `gen_sfx.sh` (earshot, ~2 min) → `sfx/*.wav` (git-ignored); sound.py loads them into the audio_kit Mix buses (BED/SFX) and renders the orchestra into MUS. The score normalised to RMS 0.1 must go in at ×0.35 (×1.6 gave 567 guard fixes, ×0.35 + `SFX*=0.55; BED*=0.4` → 120, median −4 dB). The first score with instruments like guitar/harmonica downloads FreePats (416 MB) automatically – credit FreePats in the description.
  - **Background check on the STILLS, before the full render:** `python3 ../shared/background_check.py episodes/<ep>/stills` (works on a folder now) – ep.4 lost a 35-min render because the smooth desert sky was 45 % "flat". Fix that worked: per-mood sky texture layers drawn in `sky()` (outlined cirrus streaks, a cloud bank on the horizon, more outlined clouds, distant birds; night = Milky Way band with dust lanes + bigger stars with glints; storm = wavy dust streaks) → 51 % → 11 %. Target ≤ 15 % on the stills, then render.
  - **The cloud container restarts every ~30 min on long nights** and kills a detached render (ep.4 lost two 35-min runs). Use **`bash shared/render_resume.sh episodes/<ep> 16 4`** for every full render: 16 chunks, 4 at a time, each finished chunk is kept (`chunks/k.done`); after a restart just start the same command again – only missing chunks are rendered, then everything is joined into video_only.mp4.

## Mandatory skill pass (user feedback 2026-11-30)
The user noticed that skills were skipped (empty backgrounds, lifeless scenes). Before writing scenes.js, go through: painted background per scene, ≥ 2 kinds of life (dust, rain, cat, mouse, walker, flicker, catEyes, steam…), Rook's expression + blinks/look, ≥ 2 shots per scene, lighting mood. `rook_gate.py` enforces it and `render.cjs full` refuses to render without it. Never use SKIP_GATE=1 for a new episode.

**Can the voice be understood?** `python3 video-studio/shared/voice_above_mix.py mix.wav narration.wav` lists every half second in which the voice is less than 6 dB above music and effects.
