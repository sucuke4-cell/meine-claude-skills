---
name: horror-film-studio
description: "Animated-film look for the user's horror stories (planned own horror channel): Blender Cycles with real light, real faces with expressions and mouth shapes, strand hair, cloth, rainy streets, furnished house, peephole view - free, no blocks. Kit video-studio/film3d (char_kit, cast, set, shots, post). Use for new horror episodes, for voice1, and whenever the user wants film-quality characters or houses instead of the block style."
---

# Horror Film Studio

Built for **voice1** on 2026-12-22. Reference pictures: `video-studio/film3d/preview/` (Eli, Mom, house, hall, peephole, last image).
**Status 2026-12-23:** stills, body animation, lip-sync, mixing and cutting work (16 s preview of voice1). Not built yet: walking characters, voice1 beats 2-9.

## Rules from the user
- Show preview stills first and wait for the OK. Paused work is only continued when the user says so.
- Easy to understand on the first watch, no humor unless chosen, no blood or violence, never show the creature.
- Nothing that costs money or credits without asking. A copied voice reuses the identical audio file.
- A render of many hours is a decision for the user: say the estimate BEFORE building.

## Start
```bash
bash video-studio/film3d/setup.sh        # once per session: Blender module + CC0 assets, about 2 GB
cd /home/user/v1work && bv/bin/python /home/user/meine-claude-skills/video-studio/film3d/shots_voice1.py eli 0.4 0.4 24
```
Arguments: shot, size (1 = 1080x1920), hair amount, samples. Pictures land in `out/`.

## New episode
1. Story with `story-architect` + `horror-dread`, treatment with `film-director`.
2. New characters: copy `cast_voice1.py`. Change `make_prop` (body and head size), the `*_sculpt` function (eyes, nose, jaw), colours, clothes (`garment`, `patch`, `buttons`, `trim`) and hair (`grow`/`fill`/`strands`). Check with `test_cast.py <name> .4 front,fear,blink,full`.
3. New place: reuse the builders in `set_voice1.py` (`box`, `model`, `slat_door`, `hall`, `porch`, `house_shell`, `street`, `rain`, `night`, `wet`).
4. One `if which == ...` block per shot: place, pose (`rot`, `arms_down`), `set_face`, `look`, lights, `camera`, `go`.

## What made it look like film
- One warm lamp against blue moonlight; small area lights close to the face, a weak cool rim (a strong rim turns brown hair grey).
- Fear = `wide .85, browInUp .7, frown .3, jaw .16`, eyes looking past the camera, head level. Head down + eyes up looks sleepy.
- Lens 40-47 mm with f/2 for faces, 26-31 mm for rooms. Bloom .25 for faces, more washes the skin out.
- Puddles (`wet`) that mirror a lit door; clouds with torn bright edges; thin rain (radius .0007) instead of thick lines.
- The missing slat at eye height frames the eyes. Keep the clue (dry doormat) inside the peephole picture.

## Render time (measured, 4 CPU cores)
| What | Time |
|---|---|
| Test still 0.4 size, 24 samples, two at once | 15-40 s |
| Final still 720x1280, 48-80 samples, two at once | 1.5-4.5 min |
| Film frame, close-up with hair, 540x960, 12 samples | 18 s |
A 93 s film at 24 fps is about 2,230 frames: roughly 11 h at 540x960, up to about 20 h at 720x1280 (estimate, not tested).
Tested and used: box render + 12 fps with in-betweens (see below). Not tested: cheaper hair shader, fewer hairs in wide shots.
Measured with box render + in-betweens (720x1280, 12 samples, two at once): 6-7 min per film second with characters.
A cloud container can be shut down when idle: render in short blocks and save finished frames outside the container before the next block.

## Animated film (film_voice1.py + film_cut.py)
```bash
cd /home/user/v1work && ./f.sh a3 .6667 12 2           # one shot: size, samples, every 2nd frame (12 fps)
./f.sh a3 .6667 12 2 .9,1.2                            # only test stills at these seconds of the shot
bv/bin/python $R/film_cut.py need a3,b2                # finds frames the in-betweens cannot do -> extra.json; run f.sh again
bv/bin/python $R/film_cut.py out/preview.mp4 a1,a2,a3  # in-betweens to 24 fps, grain, bloom, zoom, rain, captions, sound
```
Copy `film3d/f.sh` into the work folder first. `$R` = the film3d folder.
- **Locked camera per shot.** The first frame is rendered whole, later frames only the box with the moving people. The camera "move" is a slow digital zoom in the cut.
- **Order: test stills at the extreme poses first** (eyes at the limit, mouth open, hand on target), then the whole shot, then a strip of the finished video. All bugs below were only found in the strip and cost a second render.
- Eyes: turn the HEAD to the target; the eyeball only does the rest (clamp yaw .33, up .22). More shows mostly white and looks like a comic eye roll.
- Blink: the eyeball sinks back while the lid closes, or white stays visible at the corners.
- Backlight from the front door turns brown hair white when seen from behind: `inside(moon=.10)` and the warm lamp on the camera side.
- Mouth: jaw values from the audio need about x1.5 to be readable on a phone.
- Hands: `hand()` for the palm direction, `tip()` to bring a fingertip to a point.
- Do not change a shot's box between two runs with half-finished frames; `Shot.fit` repairs one pixel of difference.

## Whole film: lessons from voice1 (102 s, finished 2026-12-23)
- Real time: about 7.5 h on 4 cores for 45 shots (8 of them stills). Use a queue that skips finished frames (`queue_voice1.sh`), so a restart costs nothing.
- **Order of checks:** `strip.py out.png shot,shot 8` per block while it renders, `need` + extra frames, cut, then 1 frame per second of the whole film. Smears in fast arms and blinks before the `need` step are normal, judge them only after it.
- Hand over the mouth: palm target about 3 cm in front of the lips and `press` on the mouth, or the lips poke through the hand.
- After the cut run bright_check: these night sets came out at luma 53 (min 60). `export.sh` lifts the shadows with a curve and limits the peaks. film_gate.py needs too much memory for 100 s here (killed); measure at 180 px as a stream instead.
- Filter strings with spaces (curves) must be quoted as "$F"; unquoted they broke the export without a visible error. Check file time and brightness of the new file.
- Cover: one still at full size (`f.sh shot 1.0 64 2 <second>`, about 10 min), then `cover_voice1.py`.

## Known weak points
Clothes have few folds; pyjama top and trousers look a bit like clay; headlights through the window above the door are missing in the last still.

Licences: Blender Studio human base meshes and Poly Haven assets, both CC0.
