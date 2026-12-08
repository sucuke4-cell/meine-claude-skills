---
name: story-architect
description: "Designs the STORY before any script or scene exists, so the user's 60–90 s story Shorts feel like a real story people can't stop watching: one-sentence premise, a hero with a want and a wound, a bond worth losing, cause-and-effect beats (but/therefore, story spine), a beat sheet with seconds, a tension curve with peaks AND valleys, rule of three with a pattern break, plants and payoffs, who-knows-what (dread vs mystery), scene budget (one beat per 7–10 s), narration that gives facts not feelings, held silent beats, and a twist that is clear in one sentence. Writes episodes/EP/STORY.json and checks it with shared/story_plan_check.py. Use for EVERY new story before make_vo.py, when planning ideas, and whenever the user says a video has no tension, no real story, too much happening, or they stopped watching."
---

# Story Architect

Lesson that created this skill (scare1, 2026-12-06): the user stopped watching because "too much happens at once, no real story, no tension". scare1 had 11 scenes in 56 s (one every 5 s), Grandpa vanished in 7 s before we cared about him, the narrator *announced* everything ("That night, Jonah broke the rule"), the viewer never knew what counting DOES, and the twist (a beanie on a post, Mom counts ten) needed explaining. The pictures were fine; the story was a summary, not a story.

## Genre skills (ALWAYS load the matching one(s); write them in STORY.json "genre")
| genre | skill | the genre's engine |
|---|---|---|
| horror / creepy | `horror-dread` | known danger (dread), evidence not monster, silence, false calm |
| comedy / humor | `comedy-story` (+ `storytime-comedy` timing) | one comic game, heightened 3–5×, rest, topper |
| emotional / wholesome / sad | `heart-story` | one feeling, bond ritual, low point, the hero's choice, payoff |
| mystery / thriller / twist | `mystery-twist` | reveal first, 3 fair clues, 1 red herring, reframing reveal |
| adventure / action / survival | `adventure-stakes` | stakes, ticking clock, try–fail, reversal, set piece |
| 'In This Town' / what if / fantasy / sci-fi | `wonder-whatif` | one rule, its limit/price, deepen not widen, twist from the rule |
Most of the user's stories mix two (wonder + heart, wonder + horror, wonder + comedy): use both skills; story_plan_check.py then checks both genres.

Next to STORY.json write TREATMENT.md (skill **film-director**: three candidate structures, benchmark, shot list with reasons, sound table).

## Order of work (never skip)
1. **Ending image first.** Write the last 5 seconds: one image + one line. Everything else exists to make that image hit. [littlehouseofhorrors guide]
2. **Premise in one sentence:** "In <town>, <rule>, because <cost>. <Hero> must <break it> to <get what they want>." If you need two sentences, the idea is two ideas.
3. **The hero:** a want (concrete: find Grandpa), a wound or flaw (afraid, ignored, the new kid), and ONE bond the viewer sees on screen before it is threatened (a gift, a habit, a joke between them). No bond on screen = no fear of losing it.
4. **Story spine** (Kenn Adams, used at Pixar): Once upon a time … Every day … Until one day … Because of that … Because of that … Until finally … And ever since. Every beat must be caused by the one before: link beats with **"but" / "therefore"**, never "and then". Write the beats as a list and read the links aloud.
5. **Beat sheet with seconds** (then STORY.json, see below). Budget for 75–90 s:
   - 0–4 s hook (rule or stakes as text on frame 0, a moving/strange image)
   - 4–15 s the cost / world (show what the rule does; plant 1–2 details)
   - 15–28 s the bond + normal life (one warm beat; the viewer must like them)
   - 28–40 s inciting event (the bond is threatened; a question opens)
   - 40–65 s escalation: rule of three, each pass worse; one valley (false calm)
   - 65–80 s climax + twist (pays off a plant; reframes earlier beats)
   - 80–90 s final image held, the question to the viewer, end card
   For 60 s scale every block by 2/3. Escalation always gets the most time. [screenweaver table: 90 s = hook 5–10 / escalation 55–65 / payoff 15–20]
6. **Scene budget:** one beat per scene, scenes 6–12 s. More than 1 new event per 8 s = "too much at once". Fewer, longer scenes with something changing INSIDE the scene (a head turns, a light dies, a sound stops).
7. **Tension curve:** give each beat a 1–10. It must rise in steps with at least one dip (relief, a joke-free warm moment, "it was just the cat") before the next, higher peak. Flat or monotone = broken. [Sudowrite]
8. **Rule of three:** pattern, pattern, break (same–same–different). The third pass is closer, quieter, and wrong in a new way.
9. **Plants and payoffs:** every payoff (twist, the thing that saves/dooms the hero) is shown earlier, once, casually; at most 2 plants in a Short. Nothing in the twist may be new information.
10. **Who knows what** (Christopher Golden): viewer knows + hero doesn't = dread (use it most: tell the cost early — Hitchcock's bomb under the table); hero knows + viewer doesn't = mystery (one beat max); nobody knows = the scariest final beat.
11. **Twist test:** say the twist in ONE sentence a 10-year-old understands. It must reframe at least one earlier image ("the tapping was Grandpa all along"). If it needs a narrator to explain it, rewrite it.

## Narration rules
- The narrator gives facts the hero has, never feelings or announcements ("That night, Jonah broke the rule" → show him counting). Max ~55 % of the runtime is voice; the rest is picture + sound.
- **Silent beats:** at least 3 held moments of 1.5–3 s with no voice (a look, a sound, a stillness) — that is where tension lives.
- Characters speak short, real lines that reveal want or fear; no lines that only explain the plot.
- Lines may be longer than the scene needs on paper: let a scene breathe after its last line (0.8–1.5 s) before cutting.

## STORY.json (write it before make_vo.py)
```json
{"genre": ["wonder", "heart"], "premise": "...", "ending_image": "...", "hero": {"name": "", "want": "", "wound": ""}, "bond": "...",
 "plants": [{"what": "", "beat": 2, "payoff_beat": 8}],
 "beats": [{"t": 0, "dur": 4, "what": "...", "link": "hook", "tension": 4, "voice_s": 2.5, "silent_s": 0}]}
```
`link` is "hook" for the first beat, then "but" or "therefore". Run `python3 shared/story_plan_check.py episodes/<ep>`; fix every ✗ before writing make_vo.py. Then the old story_check (story-doctor) still runs on the script.

## Common failures (check the plan against them)
- Summary instead of story: events listed, nothing dramatised. → fewer events, each shown with a reaction.
- The cost is never shown → no dread. → show/say what the rule does in the first 15 s.
- A loss before a bond → nobody cares. → warm beat first.
- Twist from nowhere or needing explanation. → plant it; one-sentence test.
- Every beat at the same intensity, no silence. → tension curve + silent beats.
- Too many names/places: ≤ 3 named characters, ≤ 3 locations.

Sources: thelittlehouseofhorrors.com short-form scare guide; screenweaver.ai short film for TikTok/Shorts; dabblewriter suspense in horror; crimereads (Christopher Golden on dread); sudowrite horror guide; Writer's Digest (King suspense: hint, callback, payoff); Kenn Adams' story spine (NPR 2026); rule of three (nofilmschool, Wikipedia); Hitchcock/Truffaut bomb theory.

## Clarity + curiosity (user feedback on scare1b, 2026-12-08) — checked by story_plan_check
- `retell`: ≤ 3 sentences, how a first-time viewer would retell it. Must be possible after ONE watch.
- `rule_shown`: beat index where the world rule's consequence is SHOWN (Shorts: by ~30 s).
- every beat except the last: `question` (what the viewer now wonders) + `answered_in` (later beat that answers it; max one stays open for the ending). ≥ 3 different questions.
- every beat: `act` 1/2/3 — short-film structure; act 1 ≤ 30 % of the runtime, act 3 ≥ 15 %.
- horror also needs `anticipation` (what the viewer knows/fears before the hero).
- Length: Shorts 45–125 s, target ~90 s (user: up to 2 min, usually 1:30).
