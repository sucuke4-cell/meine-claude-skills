---
name: hook-lab
description: "Wins the first 2 seconds of the user's story Shorts, where 41 % of YouTube viewers swiped away (Studio 2026-11-29: 59 % watched, 41 % swiped): rules for frame 0 (motion, big text, the most colourful image, the strange rule said by 0.3 s), hook line formulas, re-hooks every 8–12 s, and hook_check.py which scores the first 3 seconds of the finished MP4 + timeline. Use when writing the first line, planning the first shot, after every encode, and when the swipe-away rate or 3-second retention is low."
---

# Hook lab — the first 2 seconds

## Data (user's channel, 2026-11-29)
YouTube 28 days: 6,640 views, **59.2 % watched / 40.8 % swiped**. Best: "The Piano Woke Up After 100 Years" (1,300), "In This Town, It Only Rains on People…" (1,240). Goal: ≥ 70 % watched.

## Frame 0 rules
1. **Start ON an action**, not on a calm establishing shot (no slow drone over a town first). Something moves in the first 0.3 s.
2. **The strange rule is on screen as big text on frame 0** and spoken from 0.0–0.3 s.
3. **Frame 0 is the most colourful, brightest image** of the video (hook_check compares it with the median) — dragon1 failed this (dark smoky street).
4. **A face or creature is big by 1.5 s** (≥ 25 % of the frame height), looking at the camera or at the danger.
5. **A cut or big move by 2 s.** dragonegg1 failed this: scene 1 was ONE 4.4 s shot. Plan it in scene.js: a `cuts()` change or a crash zoom at ≤ 1.8 s inside scene 1 (e.g. rule text on a wide shot 0–1.6 s → hard cut to the hero's face).

## Hook line formulas (pick 2, test both)
- Rule + exception: "In Emberfall, every kid gets a dragon… except Otto."
- Number that is wrong: "40 seats. 41 passengers."
- Direct threat / question to YOU: "Never bow to this river… unless you want to live."
- Mid-action: start at the most surprising moment, then "3 days earlier…".
- Visual question: an impossible image without explanation for 1 s (a dragon sitting on a roof that is breaking).

## Keep them watching: re-hooks
Every 8–12 s: a new question, a reveal, a counter ("DAY 30"), a sticker joke or a cut to a new place. No 6 s stretch without a change (pace_check flags long shots).

## Check
```bash
python3 shared/hook_check.py episodes/<ep> out/<ep>.mp4     # score /10 + fixes; build.sh runs it after the encode
./build.sh episodes/<ep> --preview                          # since 2026-11-30 the PREVIEW already runs hook_check + contrast_check — fix the first 2 s there, not after the full render
```
Test: write **2 hook variants** per video (ship-gate already asks for 3 hook lines); if a video stalls under 50 % watched, re-cut only the first 3 s with the other hook and repost the idea later.

Related: `ship-gate`, `story-shorts-playbook`, `short-form`, `performance-loop`, `comeback-engine`.

## Rescue a weak hook without a full re-render (snow1, 2026-12-03)
- snow1 scored 4/10: voice at 0.40 s, no text on frame 0, a still snowman, no cut by 2 s. Fix used: render only `RANGE="0-4.5"` again (head turns at once, a `T.S(..., { anim: 'none' })` rule line from frame 0, a zoomBlur cut at ~1.5 s) and re-encode with `trim=start=0.35` + `atrim=start=0.35` → the voice now starts at 0.05 s. hook_check reads the timeline, so it still reports the old voice start after a trim — check the MP4 itself.
- Better: never start a story with a gap before the first line (first gap ≤ 0.05) and run `--preview` + hook_check before the full render.
- Use `anim: 'none'` (or a straight pop) for the frame-0 rule text: an 'auto' entrance can start rotated/small on frame 0.
