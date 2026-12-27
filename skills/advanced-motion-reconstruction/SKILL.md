---
name: advanced-motion-reconstruction
description: Copies an animation from a reference video as closely as possible onto Roblox R6 and R15 (or another block creature). Fits a textured 3D rig to every video frame, from one or more camera views, then smooths, builds seamless loops, pins feet, measures the result against the video and exports to Blender and Roblox (.rbxmx). Use when the user has a video of a movement, combat move, moveset or boss attack and wants the same motion, or when a rebuilt animation looks stiff, slides, flips or does not match its reference.
---
# Advanced Motion Reconstruction
Goal: the motion of the video, not a similar one. Rule: **measure -> build -> lay beside the video -> correct.** Never claim an accuracy that was not measured.

## Order
1. **Watch and time it** - [references/01-video-analysis-and-calibration.md](references/01-video-analysis-and-calibration.md): cuts, views, key HUD, contacts, camera from floor lines.
2. **Fit every frame** - [references/02-pose-fitting.md](references/02-pose-fitting.md): `scripts/solver.py` + `scripts/mv_track.py` (one body, chase camera + small front camera), `scripts/track.py` / `guided.py` (two full views).
3. **Clean, loop, pin feet** - [references/03-cleaning-mechanics-contacts.md](references/03-cleaning-mechanics-contacts.md): `clean.py`, `mvclean.py`, `mvloops.py`, `footlock.py`.
4. **R6 and R15, Blender, Roblox** - [references/04-roblox-blender-retarget.md](references/04-roblox-blender-retarget.md): `r6conv.py`, `export_rbx.py`, `build_blend.py`.
5. **Check** - [references/05-qa-and-errors.md](references/05-qa-and-errors.md): `qa_kick.py`, `feet.py`, `smoothness.py`, comparison videos (`kickvid.py`, `mvvid.py`).
6. **Whole movesets** (walk, run, jump, dash, climb, fly) - [references/06-whole-movesets.md](references/06-whole-movesets.md): order of all scripts, repairs, loops, flight height, hidden mistakes. Read it before any long video.
7. **Very close** - [references/07-second-measurement.md](references/07-second-measurement.md): every camera per frame, shadow as third view, smoothing by picture cost, build without spoiling. Use it when the first rebuild looks right but is not close enough.
8. **Same place** - [references/08-rebuild-the-place.md](references/08-rebuild-the-place.md): floor lines as GPS, second camera on the same map, the set rebuilt, last polish directly on the picture. Use it when the video shows a floor with marks.
9. **Stuck?** - [references/09-when-the-fit-is-blind.md](references/09-when-the-fit-is-blind.md): what to check when the fit stays bad (what it can see, wrong valleys, shot presets of the second camera, light, loop choice, head from the nose).
10. **Two views do not agree?** They may be two recordings with their own stutter - [references/10-two-recordings-and-effects.md](references/10-two-recordings-and-effects.md): real time per frame (`jointtime3.py`), contacts at the true pivot, the opponent as own clip.
11. **Effects last** - same file, part 4: `vfx3.py` reads the finished body motion (foot path = slash trail). The move must look strong without them.
12. **Numbers are green but it still looks off?** - [references/11-turned-parts-and-light-arcs.md](references/11-turned-parts-and-light-arcs.md): turned parts (`qa_rot.py`, `qa_rotpic.py`), hidden pelvis, small knee twist, standing light arcs (`ringfit.py`), spark spread.

Plan with [templates/clip_spec.md](templates/clip_spec.md), report with [templates/qa_report.md](templates/qa_report.md).

## Rules
- Original video = only truth. An older rebuild is for finding mistakes, never a second reference.
- Look for what the camera cannot see: limbs inside the body (`penet.py`), feet that slide outside the stance list (`slidecheck.py`), wrong height in the air.
- Test on about 60 frames before a long run. Save after each step, keep old versions.
- Body first, without effects. Hidden or guessed parts are named in the report.
- Work in a test project. Nothing goes into the main game or gets published without the user's yes.
- Reference videos of other people stay private (not in public repos).

## Setup
Python 3.11+ with `numpy scipy opencv-python-headless numba pillow matplotlib`; for `.blend` files `bpy` (own Python, no numba needed); ffmpeg. Run scripts from a work folder with `ref/ frames/ fit/ mv/ out/ deliver/`. Quick proof that the maths works: `python tests/selftest.py`.

## Other videos and creatures
Change three things: the boxes in `rig.py`, the colours in `cls2.py`/`fit.py`, the cameras. Without coloured faces the fit still works on silhouettes and part colours, but left/right and twists get less certain (EXPERIMENTAL).

## This is the public copy
Made by `scripts/public_copy.py` from the private vault `AI-Roblox-Games/.claude/skills/advanced-motion-reconstruction/`. Change the skill there, then run that script again. Only the vault has the measured example data (`examples/`) and the one-off scripts of the first job.
