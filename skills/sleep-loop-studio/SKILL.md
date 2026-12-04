---
name: sleep-loop-studio
description: "Makes the actual sleep / ambience videos for the user's sleep channel: one 16:9 cozy scene that follows the 3 golden rules (window rule: warm inside + raw weather outside; ONE story anchor like a sleeping cat, open book or steaming mug; ZERO people), turned into a SEAMLESS 20–30 s loop (locked camera, only micro motion: rain on glass, fire flicker, steam, a breathing cat — loop_kit.js), a 2-layer sound stack (loop-safe rain/fire/wind from ambience.py + a REAL licensed piano/jazz track), 3 thumbnail variants, and assembly to 1.5–3 h with sleep_assemble.sh (seam check, −24 LUFS, fades). Free path = our three.js pipeline; optional paid path = Higgsfield (ask first, credits). Use for every sleep/rain/fireplace/cozy jazz/fantasy ambience video; strategy + upload rules are in sleep-channel."
---

# Sleep Loop Studio (production)

Learned from the tutorial the user sent on 2026-12-02 (see skill **sleep-channel** for niche, title, upload settings). The creator's workflow = 4 "generations": **1 scene → 2 live loop → 3 sound stack → 4 thumbnail**, then assembly.

## Generation 1 — the scene (16:9)
Three golden rules (the creator's, they match what top sleep channels do):
1. **Window rule** — inside warm + safe, outside raw weather (rain, snow, storm, fog). The contrast is the product ("rain on window" alone = 338 K searches/month).
2. **One story anchor** — exactly one object that makes the room feel alive: sleeping cat, open book, folded blanket, steaming ceramic mug, record player. Not five.
3. **Zero people** — an empty room so the viewer projects themselves into it.
Look: warm firelight vs. cold blue-grey window light, deep shadows, defined raindrops on the glass, slow and dark — "viewers buy with their eyes".
The creator's prompt (for the paid AI path, or as a brief for our own build):
`Cozy rustic attic bedroom at night, heavy rain and water droplets streaming down large panoramic window, warm burning fireplace in the corner, soft blankets, steaming ceramic mug on wooden table, cinematic moody lighting, hyper-realistic interior, ultra cozy atmosphere, 16:9`
Make 2–3 variants and pick the best. Niche scene ideas: rain+fireplace attic/cabin, cozy night café with jazz (rain on the window, city lights, steaming coffee), fantasy worlds (quiet medieval village at night, forest path with lanterns, riverside canal) — always NEW per video (user rule: new places every time).

### Free path (default — our pipeline, no credits)
- Episode folder `episodes/sleep_<name>/`; landscape: `setupStage(TL, { W: 1920, H: 1080, vibrance: 0.15 })`, own `index.html` with `body { width: 1920px; height: 1080px }`, render with `LANDSCAPE=1 node shared/render.mjs episodes/sleep_<name> 30`.
- Build the room with skills **interiors** (room_kit, furniture), **fine-details** (wood, fabric, textures), **threejs-lighting** (firelight point light + cold window fill), **mood-skies** (night/rain sky behind the window), **creature-craft** (sleeping cat: `beast({kind:'cat'})` loaf pose), **cinematic-lens** (light grain, soft DOF on the foreground).
- No camera moves, no cuts, no captions, no badge, no sticker.
- **Theme videos (Christmas, Halloween, autumn …): put the theme into EVERY zone of the frame** — ceiling (fairy lights under the beams, each bulb twinkling with `pwave(t, n, off)`), window (candles, lanterns, a plant on the sill), wall/fireplace (wreath with bow, stockings), foreground table (advent wreath, cocoa with steam, cookies), story anchor dressed up (cat with Santa hat). sleep3 v1 had only tree + presents + stockings → user: "da fehlt noch die Weihnachtsstimmung, da muss viel mehr rein" (2026-12-04). Code: sleep3/scene.js `fairyLine()`, `candle2()`.

## Generation 2 — the live loop (seamless)
- Camera **locked**. Only micro elements move: raindrops sliding down the glass, fire flicker, steam from the mug, a breathing cat, a candle, slow fog outside.
- **Every motion must be periodic in the loop length L** → use `shared/loop_kit.js`: `LOOP.L = 24; ph(t)`, `pwave(t, n)` (n integer!), `pnoise(t, seed)` (loop-safe noise), `flicker(t)` for fire light, `dropPath(t, k)` for raindrops (fade in/out at the wrap), `breathe(t, n)` for the cat, `puff(t, i)` for steam. Never `Math.random()` per frame, never `t * speed` that is not a whole number of cycles per loop.
- Render exactly L seconds at 30 fps (frame L·30 is NOT rendered — it equals frame 0).
- `sleep_assemble.sh` checks the seam (first vs last frame) and stops if it jumps.
- Paid path (only after the user OKs credits): Higgsfield image (Nano Banana 2.1, 4K, 16:9, 2–3 variants) → Seedance 2.5 video with the SAME image in first + last frame slot, 30 s, 16:9, audio ON; run a cheap 480p draft first, check the end→start join, only then 1080p (a new prompt breaks the loop). Check prices with the Higgsfield cost tools first and tell the user the price.

## Generation 3 — the sound stack (2 layers)
- RAIN: use `shared/rain_synth.py` (skill real-rain) — approved by the user 2026-12-04; it replaced the cleaned Pixabay rain (sounded artificial).
1. **Ambience** (code is fine — it is texture, not a genre): `python3 shared/ambience.py bed.wav --len 120 --rain 1 --fire 0.5 [--wind 0.2] [--glass]` → loop-safe (end cross-faded into start), soft top end, no sudden loud pops.
2. **Music**: a REAL free track with a clear licence (Pixabay Music / YouTube Audio Library — the user downloads it, it goes to `video-studio/music/` + `LIZENZEN.md`). Rain + soft piano is the proven combo; cozy jazz for café scenes; fantasy/medieval harp/lute for fantasy worlds. ⚠ The tutorial says "let Claude code the piano" — **we don't**: user rule 2026-12-01 after the code-made "phonk" (music-library). Pick tracks that start and end softly (they loop end-to-start); 2–4 different tracks per 3 h video are better than one.
- **Real ambience recordings > code** (user 2026-12-02: code rain "not realistic", rain too loud). User downloads from Pixabay Sound Effects; `ambience.py out.wav --len 0 --real rain.mp3:1.0 fire.wav:0.6` makes a loop-safe bed. MIX: music is the MAIN layer, ambience ≈ 9 dB under it (sleep_assemble AMB_VOL=0.35, MUSIC_VOL=1.0).
- Recording has music in it (only version available)? **Do NOT use spectral masking** (HPSS / tonal-peak clipping) — it removed the music but sounded "like a headset/phone with water inside" (user, 2026-12-02). Use `shared/clean_ambience.py in.mp3 out.wav --kind rain|fire [--check]`: `--check` shows per band where music lives (rain + fire from Pixabay: music only below ~2.5 kHz, values 1–3 above = pure noise) → keep the REAL recording untouched above the cut (zero-phase high-pass) + a soft noise "body" below that follows the real loudness curve. Make short sources loop-safe first (`ambience.py rain_loop.wav --len 0 --real rain_clean.wav`) before mixing with longer ones, or the tiling clicks. Fire-heavy scene: AMB_VOL 0.6 (user: fire was inaudible at 0.35).
- Few tracks? Short pauses only (8 s, 4 s fade in / 7 s fade out): `-af "afade=t=in:d=4,afade=t=out:st=<len-7>:d=7,apad=pad_dur=8"`. ⚠ 45 s rain-only pauses (sleep1 v1) were ~18 dB quieter than the piano parts (short-term −42 vs −23 LUFS) → the piano coming back can wake people. Check after assembling: short-term LUFS 25–95 % within ~5 dB (ebur128 metadata).
- APPROVED MIX (user, sleep1 v2, 2026-12-02 "Hörprobe 7"): piano MUSIC_VOL 1.0 + real fire 1.0 + real rain 0.75 in the bed (user v3: "rain a little louder", was 0.6), bed AMB_VOL 0.6, master −24 LUFS. Start every rain+fireplace video from this.
- **NEW DEFAULT with rain_synth (user 2026-12-04, sleep3 v3: "Musik leiser, damit der Regen besser raussticht"):** rain in FRONT, piano behind → `AMB_VOL=1.0 MUSIC_VOL=0.55` (bed = rain_synth 1.0 + fire_clean 0.4). This replaces the music-main balance above.
- Master quiet and steady: **−24 LUFS**, no peaks (people sleep with it), 8 s fade in, 20 s fade out — done by sleep_assemble.sh.

## Generation 4 — thumbnail
Same scene from the loop (NOHUD still, 1280×720 or 1920×1080), warmer grade, richer fire, sharper rain; 2–4 words clean text ("FALL ASLEEP FAST", "DEEP SLEEP", "RAINY NIGHT"); 3 variants → compare next to the top videos of the keyword → pick (packaging-lab tools).

## Assembly
`shared/sleep_assemble.sh loop.mp4 bed.wav out/sleep_<name>.mp4 2.5 music/<track>.mp3`
- Video is stream-copied (fast, no re-encode); never commit the big file to git.
- **Delivery (learned with sleep1, 2026-12-02):** the chat file upload (SendUserFile) takes max **400 MiB**; the Google Drive connector only uploads content inline in the tool call → fine for text/docs (description as a Google Doc in folder "Cozy Nights Ambience"), impossible for a video. UPDATE same day: create_file also accepts a file reference `base64Content: "sha256:<sha256>:<absolute path>"` (with `disableConversionToGoogleType: true`) — works for files **≤ 10 MB** (covers, logo, banner, description) → upload those straight into the Drive folder; videos stay too big. Tell the user this BEFORE promising Drive delivery (sleep1: the user expected the video in Drive). Their way: download the chat file card → Share → Drive (folder "Cozy Nights Ambience"), or upload from the phone straight to YouTube. So for 1.5 h: encode the LOOP 2-pass at **470 kbit/s** (`-preset veryslow -tune film -b:v 470k -g 60`) + `AUDIO_BR=64k sleep_assemble.sh …` → ~350 MiB, rain still visible. crf 23 (1.8 Mbit/s) = 1.3 GB, too big to send. Keep the HQ loop (`out/<ep>_loop.mp4`) for later.
- Render time: 720 frames 1920×1080 ≈ 15 min (4 workers, ~1.2 s/frame); assembly 1.5 h ≈ 5 min.
- Then packaging + upload rules from **sleep-channel** (title formula, mid-rolls OFF, pre-roll ON, AI label YES).

## QA before delivery
- Seam check passes (≤ 3), watch 3 repeats of the join yourself (frames at L−1 s … L+1 s).
- No text, no faces, no flicker pumping (fire light ±15 % max), no bright flashes.
- Audio −24 LUFS ±1, no clicks at the loop point, music licence noted in the description.
