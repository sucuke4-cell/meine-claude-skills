---
name: real-rain
description: "Makes rain in the user's three.js videos look REAL instead of thin lines and grey dots (user 2026-12-03: 'so echt wie möglich, soll an echten Regen erinnern'): rain ON THE GLASS as a post pass where every drop is a tiny lens (refracts the frame, dark rim, highlight), big drops slide in stick-slip jerks and leave clear trails through fogged glass, beads in pixel sizes; rain OUTSIDE as tapered additive streaks in 3 depth layers that only shine where a light hits them; splashes on sills/puddles; all loop-safe (loop_kit). Use for every rainy window, sleep video, storm or rainy street scene (rain_kit.js)."
---

# Real Rain — `video-studio/shared/rain_kit.js`

## Why it looked fake before (sleep1)
- Grey sprite dots on the glass and 1-px uniform lines outside. Real rain is mostly LIGHT: you see it where it catches a lamp, and drops on glass are lenses that show the world behind them bent and upside-down.

## Recipe (sleep2 "Rainy Cabin", 2026-12-03)
1. **Something bright behind the glass** — a lamp post in a misty clearing, a lit street, a moon-lit fog. A black wall of trees right behind the window = the drops have nothing to refract (they show as white sparkles only). Clear the area in front of the window (`|x| < 4.5 && z > −22` free of trees), fog light blue-grey (0x7a909e, 6 → 30), lamp + soft halo sprite visible through a pane.
2. **Outside rain** `rainStreaks({ count, box, len, trips, slant, light, lightR, base })` → 3 layers: near (1400, len 0.35–0.7, lit by the lamp, base 0.06), mid (1800, base 0.04), far (1500, base 0.035). Tapered: vertex colours black at the top → bright at the bottom, additive. `trips` = whole falls per loop (integers) → seamless. `update(u)` every frame with `u = ph(t)`.
3. **Glass** `glassRainPass({ W, H, fog, density, slide })` → `composer.addPass()`. Every frame `setPanes(rects)` with `paneRect(camera, 4 world corners)` per pane (skip the mullions so no drops sit on wood) and `update(u)`.
   - Sizes are in PIXELS: beads cells 4.5 / 9 / 19 px, sliding drops 5.6 × 7 px, trails 3 px wide, 70 px long, one column every ~34 px. (Pane-relative sizes gave 2-px drops on small on-screen panes = invisible.)
   - fog 0.5–0.65: the glass is slightly misted (blur + cold tint) except in the trails behind sliding drops.
4. **Splashes** `splashes({ area: {x0,x1,y,z0,z1}, count })` on the outside sill and puddles.
5. Camera close enough that the window is ~1/3 of the frame width (sleep2: camera (−1.15, 1.42, 3.1)).

## Rain SOUND — `video-studio/shared/rain_synth.py` (2026-12-04)
- User: the rain "sounded overdone/artificial". Cause: the low "body" in clean_ambience.py was smooth filtered noise = TV hiss. Real rain is GRAINY: thousands of single drops.
- Physics (NASA rain acoustics, Minnaert): each drop on water = impact click + a bubble tone (damped sine, small bubble = high pitch, pitch rises slightly). Indoors behind glass: mid/high taps rounded by the glazing (LP ~5–6 kHz), single clear ticks on the window, a distant wash, slow gust swells.
- rain_synth.py layers: wash (2–4k micro-impacts/s × short noise grains, LP 5.5k) · window ticks (65/s, 2.5–6 kHz, 1–3 ms) · puddle plinks (13/s Minnaert chirps 1.2–4 kHz) · eave drips (~1/s, 500–1100 Hz) · gusts (23/41/67 s swells) · small cabin reverb. Loop-safe (6 s cross-fade). 60 s render ≈ 10 s.
- Spectrum check (60 s): 100–500 Hz ≈ 500–2000 Hz ≥ 2–5 kHz, > 5 kHz −20 dB (indoor, warm). Let the user choose by ear: pure synth vs synth + a little of a real recording (HP 2.5 kHz).
- APPROVED by the user 2026-12-04 ("wow, gefällt mir wirklich sehr"): pure rain_synth.py (180 s bed) under the music, AMB_VOL 0.8, MUSIC_VOL 1.0 → use this as the default rain sound for all sleep videos instead of cleaned recordings.

## Compression (delivery ≤ 400 MiB for 1.5 h = ~600 kbit/s total)
- Thousands of 1-px streaks that move every frame are the WORST case for video codecs: at 470 kbit/s H.264 (and even 560 kbit/s HEVC) the rain vanished into mush (sleep2 v1: 1400 + 1800 + 1500 streaks).
- Fix that also looks MORE real: fewer, longer, clearer streaks that only shine near the lamp (near 800 / mid 700 / far 400, base 0.015–0.03, lightR 3–4). Unlit rain was invisible in the dark anyway.
- Compare a 1:1 crop of the window HQ vs. delivery encode before assembling; HEVC (libx265, `-tag:v hvc1`, 2-pass) keeps more detail than H.264 at the same size and YouTube accepts it.

## Pitfalls
- GLSL lives in JS template strings → `code_guard.py` now also checks shader lines for code after a `//` (a comment swallowed `vec3 lens = …` → black frame).
- Additive rain over a bright sky washes out: keep `base` low, let the lamp (`light`, `lightR`) make the bright streaks.
- Real recorded rain AUDIO is separate: `clean_ambience.py` + `ambience.py --real` (sleep-loop-studio).
