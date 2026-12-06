---
name: story-doctor
description: "Checks every story script BEFORE the scene is built (shared/story_check.py): hook ≤ 4 s with a strange rule or stakes, 30–50 s length (story-architect allows up to 90 s when the story needs it), ≤ 3 names, at least 3 escalation beats, a twist in the last third, an emotional payoff, a final question to YOU — and compares hook, moral and ending question with all earlier episodes so a series never repeats itself. Gives a score /10 and concrete rewrites. Use after make_vo.py for every new episode, and when the user says stories feel the same, boring or weak."
---

# Story Doctor

1. Write `make_vo.py`, run it, then run `python3 shared/story_check.py episodes/<ep>`.
2. Score ≥ 7 means build. Below 7, rewrite the flagged lines first (it is cheap now and expensive after rendering).

**What it checks (and why)**
- **Hook ≤ 4 s and ≤ 16 words**, containing a rule/stakes word: the swipe decision happens in 1–2 s.
- **30–50 s duration and ≥ 200 words/min.**
- **Max 3 names:** viewers can't track more.
- **3 rising beats (escalation):** every beat is bigger or worse than the last.
- **A turn:** but / turns out / wasn't / actually / truth.
- **An emotional payoff word.**
- **Last line is a question that says YOU:** it drives comments.
- **Repetition across the series:** the ending question or moral is > 60 % similar to an earlier episode, or sentence openings repeat.
- **Template tip:** when most episodes open with "In this world…", it suggests a cold open now and then (start mid-action, a sound, a question).

**Story recipe (for the ideas stage)**
- **Line 1:** strange rule + cost.
- **Lines 2–3:** the hero and what they want.
- **3 rising beats.**
- **The turn:** the rule meant something else.
- **The feeling.**
- **The moral in ≤ 8 words.**
- **A personal question.**

## Logic checks found while writing "41 Aboard" as one video (2026-11-30)
- **Count logic:** when the story has a number that changes (passengers, days, coins, lives), write the number after EVERY event in a small table before recording. One person vanishes and one fake person leaves → the counter must go 41 → 40 → 39 → 40 (when the vanished one returns), not straight back to 40. The user notices these gaps.
- **Words must match the picture:** "every seat was full" is wrong if two passengers stand on deck. Say "seat by seat" instead.
- A whole multi-part story in ONE video is fine at 60–120 s: run `story_check.py <ep> --long`. Every act needs its own small payoff (the empty reflection, the scarf, the dog, the wave), not only a cliffhanger.

## Fixes 2026-12-01 (found on the meme videos)
- Possessives are one name: "Leo's" no longer counts as a second name "Leos".
- Humor scripts (make_vo.py docstring says `humor: strong/light`) may run slower (target ≥ 170 words/min instead of 200): the joke NEEDS a 0.8–1.5 s pause after the absurd line (skill `storytime-comedy`).
- Known false positive left: event names in capitals ("Great Dragon Race") count as several names — ignore that note.
