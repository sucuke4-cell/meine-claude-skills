---
name: horror-film-studio
description: "Animated-film look for the user's horror stories (planned own horror channel): Blender Cycles with real light, real faces with expressions and mouth shapes, strand hair, cloth, rainy streets, furnished house, peephole view - free, no blocks. Kit video-studio/film3d (char_kit, cast, set, shots, post). Use for new horror episodes, for voice1 (paused after the preview stills), and whenever the user wants film-quality characters or houses instead of the block style."
---

# Horror Film Studio

Built for **voice1** on 2026-12-22. Reference pictures: `video-studio/film3d/preview/` (Eli, Mom, house, hall, peephole, last image).
**Status:** still pictures only. Not built or tested yet: body animation, lip-sync from audio, walking, batch rendering of frames.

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
Ideas to get faster, NOT tested yet: render the empty room once per locked shot and only the character per frame; 12 pictures per second for still moments; cheaper hair shader; fewer hairs in wide shots; 60 s stories with few locations.
A cloud container can be shut down when idle: render in short blocks and save finished frames outside the container before the next block.

## Known weak points
Mom's hairline is too straight; the neighbour's open door is too dark in the peephole; headlights through the window above the door are missing in the last image; clothes have few folds.

Licences: Blender Studio human base meshes and Poly Haven assets, both CC0.
