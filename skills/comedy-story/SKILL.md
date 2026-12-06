---
name: comedy-story
description: "The STORY side of the user's humor Shorts (storytime-comedy covers timing and editing): base reality first, ONE comic game (the single unusual pattern) found by 15 s, heightening it 3–5 times with each step bigger and at varied intervals, a hero whose flaw drives the jokes, real stakes so the laughs matter, misdirection, one callback, resting the game before the final topper, and an ending that pays off the setup with a twist. Plans the genre-specific beats in STORY.json (genre comedy) for story_plan_check.py. Use with story-architect for every funny / light-humor / meme-story video and when the user says a comedy isn't funny or falls flat."
---

# Comedy Story

Use with **story-architect** (structure) + **storytime-comedy** (timing: snap/hold, reaction close-ups, 0.8–1.5 s silence after jokes) + **story-voice** (humor only when the user asked for it; always ask none/light/strong first).

## 1. Base reality, then the game
- First 5–10 s: who, where, what they want — normal and believable. Comedy needs a straight world to bend.
- **The game** = ONE specific unusual pattern (the cat always sits on whatever you need; Grandma takes every scam call literally). Name it in one sentence in STORY.json (`"game": "..."`). Two games = no game.

## 2. Heighten
- Play the game 3–5 times in 60–90 s. Each time BIGGER than the last, more absurd but still logical inside the game.
- Vary the gap between heightens (not every 10 s on the beat) so it stays surprising.
- Use "same, same, different": two plays set the pattern, the third twists it.

## 3. Stakes and the flaw
- The laughs need a want that matters to the hero (win the contest, impress the crush, hide the broken vase). Without stakes the jokes are a list.
- The hero's flaw (stubborn, show-off, too honest) causes the escalation — the hero makes it worse by trying to fix it.

## 4. Misdirection and callback
- Set the viewer up to expect one thing, deliver another (the expected word replaced by the true one). Plant the setup clearly; keep the punch on the last word/beat.
- ONE callback near the end to an early joke or object — more than one feels repetitive.

## 5. Rest, then top
- After the biggest heighten, rest the game for a beat (a quiet normal moment), then the final topper / reversal (the game turns on the hero, or the victim wins).
- End on the laugh + a short held reaction (≥ 0.9 s), then the question to the viewer.

## 6. Beat template 60–75 s
hook with the absurd rule/situation (0–4) → base reality + want (4–12) → game revealed (12–20) → heighten 1, 2, 3 (20–50) → rest (50–55) → topper/twist + callback (55–68) → held reaction + question.

## STORY.json extras (genre "comedy")
`"game"`, roles `game`, `heighten` (≥ 3), `rest`, `topper`. Silent holds count as reaction pauses (≥ 3). Voice may fill up to 70 %.

Sources: scriptmag (game of the scene), chuffah.substack (sketch and game), Comedy Bizarre (heightening, resting the game), nofilmschool (sketch like SNL), Final Draft sketch tips.
