---
name: series-engine
description: "Turns one strong premise into a binge-able multi-episode story series for the user's animated videos and keeps every episode consistent: a series bible (hero, place with hard numbers, the unbreakable rule, counter like 'Day 7'), a brief per episode generated from what already happened (series.py: recap, the cliffhanger to answer, facts that must stay true, open threads), second-person immersive narration, and animated map/diagram/fact cards plus a typewriter counter (info_card.js) that make the place feel real. Use when planning a series, 'Part 2/3…', a survival or mystery story with many episodes, when the user wants more videos from one idea, or when a place needs a map or a number shown on screen."
---

# Series Engine — one idea, 20 episodes, never inconsistent

Tools: `video-studio/shared/series.py`, `video-studio/shared/info_card.js`. Series live in `video-studio/series/<slug>/` (bible.md + state.json).

## Why (study of a faceless-AI channel tutorial, watched in full 2026-11-29; principles only, nothing copied)
- The creator plans **one topic as 20+ episodes** (a "60 days" survival premise) instead of one-off videos. A series = viewers come back for the next part, and each part sells the playlist.
- He keeps **one chat per series** and sends **the same episode prompt with a new number** each time, NOT "continue". That is what keeps facts consistent. series.py does the same, but with a written state instead of chat memory.
- The finished episode opens with **second-person narration with hard numbers**: where you are, how big it is, what you are, what just went wrong, all in 15 seconds. **Diagram cards** (a floor plan with levels and a count) make the place feel real.
- He says the idea is ~65 % of success and the script decides whether people stay. Every episode therefore gets story-doctor + story_check.

## Workflow
1. **Pick a premise that can carry many episodes** (story-idea-engine): a place with layers (levels, rooms, islands, floors), a rule that escalates, a visible counter (days, nights, floors, lanterns left). Test: can you list 10 different problems in this world in 2 minutes? If not, choose another premise.
2. `python3 shared/series.py new <slug> --title "…" --premise "…" --episodes 12 --counter Night --hero "…" --place "…"` → fill `bible.md`: the rule/threat, the place with **numbers** (60 lanterns, 3 levels, 412 steps), the hero's fixed look (character-bible / cast json), tone.
3. For every episode: `python3 shared/series.py prompt <slug> <n>` → write the script from that brief (never from memory) → story_check.py → `series.py log <slug> <n> --summary … --cliff … --facts "a;b" --opened … --closed …`.
4. Build the episode with story-video-studio as usual. Same narrator voice, same counter card and same thumbnail template in every part.
5. One **playlist per series** (upload-launch). Title pattern: "<hook> (Part n)" or a series name + number.

## Episode shape (Short 60–90 s; long-form = 3–5 of these chained)
| Time | Beat |
|---|---|
| 0–2 s | `counterCard` "NIGHT 7 · LANTERN 12" + the danger in one line |
| 2–15 s | Answer last episode's cliffhanger, then second-person set-up with numbers ("You are the lamplighter. Sixty lanterns. One is dark.") |
| middle | One new problem → one clever action → one cost. New location detail or object every episode |
| place change | `infoCard` map/diagram, 2.5–4 s, narration keeps going over it |
| last 3 s | New cliffhanger + "Part n+1" |

**Second person ("you") or a narrator?** "You" pulls people in for survival, horror and mystery series. Fairy tales and comedy keep the narrator (am_adam). Never mix the two inside one series.

## info_card.js (tested)
```js
import { infoCard, counterCard } from '../../shared/info_card.js';
const map = infoCard({ t0: 12, dur: 3.5, theme: 'paper', title: 'WILLOW DAM', sub: '3 LEVELS · 1 STAIRWELL',
  boxes: [{x:25,y:6,w:46,h:16,label:'L1',slots:8}, {x:25,y:28,w:46,h:16,label:'L2',slots:8}, {x:25,y:50,w:46,h:16,label:'L3',hot:true,slots:8}],
  lines: [[71,14,80,14],[71,58,80,58]], labels: [{x:81,y:15,text:'STAIRS'}, {x:81,y:59,text:'YOU',hot:true}],
  route: [[71,14],[76,14],[76,58],[71,58]], big: '412 STEPS DOWN' });
const day = counterCard({ t0: 0.2, dur: 2.2, text: 'NIGHT 7 · LANTERN 12' });
// frame loop: map.update(t); day.update(t);
```
- Themes: `paper` (printed plan), `blueprint`, `dark` (glow). `pos:'corner'` = a small card while the scene keeps playing.
- Lines draw themselves, labels fade in one after another, the route marches and the big number pops at the end. Everything is a pure function of `t`, so render workers stay identical.
- Keep it simple: at most 3–6 boxes and 1 big number, readable at phone size. Use it when the place changes or when a number matters, never more than once every 20 s.
- Coordinates are 0–100. Route lines go around labels, not through them.

## Checklist
- [ ] Premise passes the 10-problems test; bible.md has numbers and one unbreakable rule.
- [ ] Episode written from `series.py prompt`, opens by answering the last cliffhanger, ends on a new one.
- [ ] Facts and the counter match state.json; the hero's look matches the cast json.
- [ ] Episode logged with `series.py log`. Playlist and "Part n" are in the title/description.
- [ ] New characters and town per *series* (the user's rule). Inside one series the cast stays the same.

Related: `story-idea-engine`, `story-doctor`, `character-bible`, `upload-launch`, `packaging-lab`, `compilation-maker` (a finished series = one long video).

## Lessons from building 41 Aboard Part 1 (aboard1, 2026-11-30)
- **Scaled sets:** the ferry is built in real metres inside a group scaled ×1.6. Use one helper `W(x, y, z)` that scales ALL three axes and applies the set's rotation. A block head sits at `4.6 × avatarScale` world units = `4.6 × scale / 1.6` local units. Camera heights that forget the scale end up above the heads ("same face" showed only caps).
- **Captions sit at ~y 1200 px.** In close-ups, aim below the face (`cu(..., { ly: -0.6 … -0.7 })`) so the face stays above the caption.
- **A coloured point light next to a small prop tints it** (the red display glow turned the clicker pink). Keep such glows ≤ 0.4.
- **Phone/walkie talk pose:** `armLx: -1.45, armLz: 0.75` + `grip(..., { kind: 'palm', hand: 'L' })` and the close-up from `ang ≈ -0.15`. `armLx -2.0` lifts the hand above the head, out of frame.
- **Info cards must end before the next close-up** of the same corner (the deck-plan card hid the clicker).
- **Shape + ExtrudeGeometry rotated -90° on x:** shape y becomes -z, so draw the bow at negative y.
- **Recurring prop with a number** (counter, clock, day board): one canvas texture per value, cached, swapped per frame (`digits(n)`). It stays deterministic and needs no redraw.
- Horror endings may end on fear/distrust instead of a warm payoff (story_check.py now accepts afraid/alone/trust/…).
