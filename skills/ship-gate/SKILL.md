---
name: ship-gate
description: "Final go/no-go check before the user uploads a story Short or long video: 8 gates scored PASS/FAIL (title trigger, thumbnail adds, first 2 seconds, promise kept, rising stakes with a payoff, only-us element, proven format, would we watch it) plus an 'own contribution' check against YouTube's inauthentic/mass-produced content rule, with a SHIP / FIX / KILL verdict and one concrete fix per failed gate. Adapted from youtuber-skills (MIT, CloudYeti) for animated story Shorts. Use after the render and QA, before upload-launch, and whenever the user asks if a video is ready or good enough."
---

# Ship Gate — SHIP, FIX or KILL

Adapted from `youtube-virality-gate` in youtuber-skills (MIT License, © 2026 CloudYeti) and rewritten for code-animated story Shorts. Order: render → qa.py / glitch_check / bright_check → **ship-gate** → upload-launch.

## Input
Title, thumbnail (cover still), the first 5 seconds of narration plus what is on screen, the length, and the series name if any.

## Gates
| # | Gate | PASS when | FAIL looks like |
|---|---|---|---|
| 1 | Title trigger | the title opens a gap or a stake: a strange rule, a number that is wrong, a cost | "The Ferry Story", "A Spooky Night" |
| 2 | Thumbnail adds | the cover shows something the title does NOT say (the counter reading 41, the empty reflection) | the cover text repeats the title |
| 3 | First 2 seconds | the strange rule or the danger is on screen and in the voice by 0:02, no intro, no logo | "Once upon a time, in a small town…" before anything happens |
| 4 | Promise kept | the video delivers exactly what the title/cover promise | the title promises a monster, the video only hints at it |
| 5 | Stakes rise | ≥ 3 escalation beats, a payoff or new question every 10–15 s, a twist in the last third (story_check) | flat middle, the same beat twice |
| 6 | Only us | something a viewer cannot get from 50 other story channels: our own world rule, our own characters, a visual idea (map card, counter, living water) | a retold public-domain tale with no new angle |
| 7 | Format proven | the format has an outlier (≥ 3× channel average) in this or a neighbouring niche (story-idea-engine → outliers) | an untested format with no reference |
| 8 | We'd watch it | we would watch it to the end ourselves and would share it | "we need to upload something today" |

**Shorts:** score gates 1–6 and 8 (7 is a bonus). 7/7 = SHIP, 5–6 = FIX, ≤ 4 = KILL.
**Long-form / compilations:** all 8 gates. 8 = SHIP, 6–7 = FIX, ≤ 5 = KILL.

## Own-contribution check (mandatory, YouTube's inauthentic content rule)
Since July 2025, YouTube's monetisation policy treats **mass-produced, repetitive, templated videos without added value** as "inauthentic content". Such channels can lose monetisation. If this video shares its template, voice or structure with ≥ 3 recent uploads (true for every series), write down in one line **what is new in this one**: a new world rule, a new location, a new twist or a new visual. A blank answer is an automatic **FIX**, never SHIP. Check YouTube's current policy wording before relying on details.

## Rules
- Every FAIL gets exactly one fix written as a command with the exact change ("Open on the counter clicking from 40 to 41, cut the harbour establishing shot").
- Don't soften a KILL. A weak video costs more than a skipped upload: it teaches the algorithm that the channel is weak. The fix for a KILL is usually a new hook or a new premise (story-idea-engine), not more polish.
- Gate 2 and 3 move the ceiling most: fix them first.
- Explain the verdict to the user in simple German; titles and on-screen text stay English.

## Output
```markdown
## Ship gate: "<title>" (Short, 58 s)
| # | Gate | Result | Fix |
|---|---|---|---|
| 1 | Title trigger | PASS | |
| 2 | Thumbnail adds | FAIL | Drop "41 ABOARD" from the cover; show the red 0041 display huge next to her face |
…
New in this episode: the reflection with an empty seat (first mirror scare in the series)
Verdict: FIX (6/7) — do first: gate 2
```

Related: `story-doctor` (gate 5), `packaging-lab` (gates 1–2), `story-idea-engine` (gate 7, outliers), `upload-launch` (next step), `performance-loop` (did the verdict hold?).

## Hook variants (A/B the first 2 seconds)
Write **3 hooks** for every video (different first line + first shot): a rule ("Every night one lantern goes out…"), a number ("40 seats. 41 passengers."), a direct question/threat ("Don't bow to the river."). Score each against gates 1–3 and build the best one. If two are equally strong, make a second version that differs only in the first 3 s (`make_vo` hook line + scene 1) and post them on different platforms (TikTok vs YouTube Shorts). After 48 h, compare the 3-second retention in performance-loop and keep the winner's pattern.
