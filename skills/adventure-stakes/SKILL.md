---
name: adventure-stakes
description: "Adventure, action, survival and challenge stories for the user's Shorts: clear stakes (what is won, what is lost, how soon), a ticking clock set by 20 s, try–fail cycles (the hero fails at least once and learns), escalating obstacles where each solution creates the next problem, a reversal before the final push, set pieces that show the place, and emotion under the action so it isn't noise. Plans the genre beats in STORY.json (genre adventure) for story_plan_check.py. Use with story-architect for chases, quests, survival (Rook Survives too), races, rescues and challenge stories, and when the user says the action is boring or meaningless."
---

# Adventure Stakes

Use with **story-architect**, **motion-director**, **impact-fx**, **cuts-and-camera**, **big-worlds**.

## 1. Stakes = want + loss + how bad + how soon
Say them early and concretely (the dragon egg hatches at sunrise; if the bridge falls the village is cut off). Write them in STORY.json `"stakes"`.

## 2. Ticking clock by 20 s
A deadline the viewer can track: a countdown, the sun going down, a rising tide, a fuse. Show it again at each escalation (it gets shorter). Clocks can be emotional too (before Mom gets home).

## 3. Try → fail → learn
At least two attempts. The first fails (and makes things worse), the hero learns something, the next attempt uses it. Heroes who just succeed are boring; failure creates investment.

## 4. Escalate by cause and effect
Each solution creates the next problem ("therefore"): crossing the river → the map gets wet → they're lost. Always bigger, closer, faster.

## 5. Reversal before the final push
A moment where everything flips (the friend was the one who needed saving; the shortcut leads back to the start), then the final attempt using everything planted.

## 6. Set pieces and emotion
One memorable place-based set piece (rope bridge, falling ice, collapsing tower) instead of generic running. Under every action beat keep the emotional question (will they trust each other?) — action without it is noise.

## Beat template 60–90 s
hook in motion + stakes (0–5) → the goal and the clock (5–18) → try 1 fails (18–32) → learn + try 2, a new problem (32–50) → reversal (50–60) → final push set piece (60–78) → win/loss with a cost + question (78–90).

## STORY.json extras (genre "adventure")
`"stakes"`, role `clock` by 20 s, ≥ 2 beats with role `try` of which at least one has `"fails": true`, role `reversal`.

Sources: Celtx (raising stakes), nofilmschool (action screenplay, race against time, building tension, Indiana Jones lessons), Final Draft (always be escalating, ticking clock), Clay Stafford (ticking clock momentum).
