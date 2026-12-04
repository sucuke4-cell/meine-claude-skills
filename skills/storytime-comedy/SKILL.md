---
name: storytime-comedy
description: "Comedy timing for the user's humor Shorts, from MEASURED storytime-animation channels (huashu-art-motion study, MIT): snap → hold rhythm (cut every ~1.5–2.5 s, ~70 % still frames, pose changes in 0.1 s with a 7 % squash), the joke = cut to a big reaction close-up on a plain dark background + 0.8–1.5 s of silence, punchline wide shot with a tiny hero, hold ≥ 0.9 s after the punchline; film_gate.py (slideshow / empty-middle / blue-purple check), breakdown.py (measure a reference video: cuts, shot lengths, still share, beat grid, keyframes) and 4 public-domain painter looks (oil, pointillism, impression, fresco). Use for every script with humor 'a bit' or 'strong', when a joke does not land, when the user sends a reference video to study, and before upload."
---

# Storytime comedy (2026-12-01)

Measured by huashu-art-motion (MIT, © alchaincyf) on storytime-animation channels — we use their **numbers and rules**, never their characters, channels' looks or jokes (user rule: never copy creators). Tools rebuilt in our pipeline: `shared/film_gate.py`, `shared/breakdown.py`, style modes `oil / pointillism / impression / fresco` in `shared/style_kit.js`.

## 1. Rhythm: snap → hold
| Measure | Storytime channel | Our meme1 (for comparison) |
|---|---|---|
| average shot length | 2.4 s (median 1.9 s, middle half 1.0–3.1 s) | 1.5 s |
| completely still frames | ~70 % | 67 % |
| a still hold | 0.4–0.7 s | — |
| a pose change | 0.1 s (3 frames) | — |
- One sentence ≈ one shot. Cut **between** sentences (in the breath), never in the middle of a word; caption and cut change on the same frame.
- Characters **snap** to the next pose in 0.1 s (`E.out`), body squashes 7 % and springs back (~0.35 s, `motion-presets` SPRING.snappy), then HOLD. Constant floating/drifting reads "too soft, too slow".
- Background calmer than the character (less saturation/contrast, thinner lines) so the eye stays on the face.

## 2. Where the laugh comes from
1. **Smash cut to the reaction close-up**: after the absurd line, cut to the face filling the frame on a plain dark background (≈ `#3D405B` + vignette), first frame already there, zoom 1.22 → 1 with a spring, 2 frames of 55 % white flash, a low "thump".
2. **Give the face silence**: 0.8–1.5 s with NO voice after the absurd line (crickets are fine). Talking straight on kills the joke. Only one or two tiny details move (sweat drop, slow blink, eyebrows drop).
3. **Contrast cut**: from a close-up straight to a very WIDE shot where the hero is tiny (helpless = funny).
4. **Jump-in**: same camera, cut to ~2× closer on "he realised" / "he repeated it".
5. **Hold ≥ 0.9 s after the punchline** so the laugh (and the sound tail) can land.
6. A number or word on screen lands on the SAME frame as the spoken syllable + a hit sound + a short shake.
In scripts (story-voice): leave a real pause after the absurd line — in make_vo give the next line a gap of 0.8–1.5 s.

## 3. Checks
```bash
python3 shared/film_gate.py out/<ep>.mp4          # RED = fix before upload: almost no fast motion (slideshow), empty flat frames mid-video, blue/purple "AI gradient" look
python3 shared/breakdown.py ref.mp4 out/ref_breakdown   # measure a reference video: cuts, shot lengths, ASL, still share, beat grid, keyframes + contact sheets
```
Our meme videos 2026-12-01: meme1 YELLOW (fast-motion 0.043), meme2 GREEN (0.101), meme3 YELLOW (0.057) → more snappy pose changes and hits (impact-fx) in quiet stretches.

## 4. Painter looks (public domain only)
`T.finish(t, C, { sty: 'oil' | 'pointillism' | 'impression' | 'fresco', styAmt: 1 })` — oil = Van Gogh-like swirling impasto, pointillism = Seurat-like dots, impression = Monet-like dabs, fresco = Egyptian wall painting. For dreams, flashbacks, "he stepped into a painting", museum stories. Never imitate living artists, studios or channels (Ghibli, Shinkai, Kusama, Rick & Morty, Kurzgesagt …). Test sheet: `episodes/_artlooks`.

Related: `story-voice`, `pace-and-polish`, `cuts-and-camera`, `impact-fx`, `motion-presets`, `video-reference-analyst`, `hook-lab`.

## Quiet confession scenes still need motion (thoughts1, 2026-12-03)
- The emotional middle (Otis's thoughts, 12 s on one seated character) made film_gate RED (fast-motion 0.000). Keep it quiet but alive: a slow push-in (~15 % over the shot), one cut to the listener ≥ 0.8 s, small body changes (look out the window, put the lunch down) every 2–3 s.

## The zoom-out reveal (mars1, 2026-12-04)
Everything that gives the twist away (house, fence, lawn) goes into ONE group that is hidden until the reveal; a fake far terrain in the fake
material fills the horizon. Keep cameras low and close until the line "then the camera zoomed out", then one long pull-back crane.
