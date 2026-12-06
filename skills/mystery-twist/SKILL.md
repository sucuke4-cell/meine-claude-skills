---
name: mystery-twist
description: "Mystery, thriller and big-twist stories for the user's Shorts: start from the reveal and work back, fair play (the viewer sees every clue the hero sees), 3 clues visible but not emphasised (dramatic focus elsewhere), one plausible red herring, a question opened in the hook and answered last, a reveal that reframes earlier shots so viewers rewatch, and comment bait from 'did you spot it?'. Plans the genre beats in STORY.json (genre mystery) for story_plan_check.py. Use with story-architect for whodunits, 'something is off in this town' stories, secrets, twists and puzzle stories, and when the user says a twist was obvious or confusing."
---

# Mystery Twist

Use with **story-architect**, **cuts-and-camera** (clue framing), **hook-lab**.

## 1. Reveal first
Write the reveal in one sentence, then the 3 clues that make it inevitable, then the red herring that points elsewhere, then the story around them.

## 2. Fair play
Every clue the hero uses is on screen before the reveal. Hiding information the hero knows is cheating — viewers feel tricked, not surprised.

## 3. Plant clues in plain sight
- Clue visible, attention elsewhere: in the background while someone talks, in a cutaway that seems to be about something else, in a line said as a joke.
- 3 clues, spaced (early, middle, late). The last clue lands just before the reveal.
- Comment bait: one clue small enough that most miss it ("Did you spot the second shadow at 0:12?").

## 4. One red herring
Plausible enough to be a story, not plausible enough to be THE answer. Exactly one in a Short; more makes it noise.

## 5. The question
Open a clear question in the hook (Who keeps leaving the notes?), keep it open; smaller questions may open and close in between (nested loops: the first one opened closes last).

## 6. The reveal
- In the last 25 %, shown, not explained by the narrator. Then a quick flash-back montage (1–2 s) of the 3 clues — the "oh!" moment and a reason to rewatch.
- Surprising but inevitable: if a test viewer guesses it at 30 %, hide a clue better; if nobody can connect it after the montage, a clue is missing.

## Beat template 60–90 s
hook question (0–4) → normal + clue 1 (4–20) → complication + red herring (20–40) → clue 2, pressure rises (40–55) → clue 3 + false solution (55–65) → reveal + clue montage (65–80) → final image + "did you spot it?" (80–90).

## STORY.json extras (genre "mystery")
`"reveal"`, ≥ 3 plants that are clues (`"clue": true`), optional role `red_herring`, role `reveal` in the last 30 %.

Sources: Writer's Digest (planting clues, red herrings), CrimeReads (magician's contract), Dabble (red herrings), Kill Zone (misdirection), Social Media Examiner (nested curiosity loops).
