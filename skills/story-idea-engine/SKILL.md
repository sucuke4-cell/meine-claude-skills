---
name: story-idea-engine
description: "Invents fresh, surprising story ideas for the user's short animated 'In This Town' / 'What if' videos that nobody else has done yet: uses idea generators (hidden price, visible feeling, reversed rule, object with a rule, swap, countdown), checks every idea against a list of already-used and competitor ideas, scores hook, visual symbol, twist and comment-power, and outputs ready story seeds. Use when the user wants new video/story ideas, a better or more original idea, 'something nobody thought of', or before starting a new episode."
---

# Story Idea Engine

Make ideas that feel NEW but are instantly understood in 2 seconds. Output in English (content), explanations to the user in simple German.

## 1. Generators (combine 1 rule + 1 heart)
**Rule generators (the hook):**
- **Hidden price** — something free costs something (smiles cost $1, words are limited, hugs cost time).
- **Feeling made visible** — an invisible thing becomes a number, colour, size or object (worth as a price tag, loneliness as streetlights following you, worry as growing hair).
- **Reversed world** — flip who has power (kids run the bank, pets elect the mayor, the old get younger).
- **Object with a rule** — an everyday object behaves by one law (shoes walk where you're needed, doors open somewhere random, mirrors show tomorrow).
- **Forced swap** — once a year / when X happens you swap (families, bodies, voices).
- **Countdown/limit** — a number goes down that everyone can see (100 words a day, days to your best day).
**Heart generators (the twist that makes people comment):**
- **Secret sacrifice** — the cold/poor/strange one was secretly giving (mom saving smiles).
- **Rule loophole** — the rule works differently than everyone thought (a given smile is free; $0 means priceless).
- **Perspective flip** — the "villain" has a sad reason; the winner is the loneliest.
- **Small hero** — the weakest person changes the whole town at the end.

## 2. Freshness check (MUST pass)
Reject or change an idea if it matches one of these (already used by us or by competitors):
- Ours: Red Door, shadow clocks out at 9 PM, window drawings, lighthouse, visible energy/battery, friendship strings, temple of lie-detecting eyes, every smile costs $1.
- Competitors (In This Town / what-if channels): living on a giant animal, rich above the clouds, can never stop moving, touching the ground costs money, monster moves only in the dark, paid for being unlucky/embarrassed, golden ticket in cereal, one person hunted for days, poor people invisible, backrooms, two pills, train that never stops, everyone a ninja, entering books, bunkers, monster afraid of pets, forbidden word, sky turns red, screen time controls weather, doomscrolling legs, living in 2D, mammoths, different era each day, opposite sizes, floor turns to lava, midnight ice cream truck, living inside a TV, sleepwalking town, lying turns to stone, stealing land, don't look at the moon, something different rains each day.
Same RULE = reject. Same theme with a clearly new rule + twist = ok.

## 3. Score (each 0–2, keep ideas with ≥ 8 of 10)
1. **3-word hook** — understandable without explanation ("smiles cost money")?
2. **Visual symbol** — can it be SHOWN (meter, colour, size, object) every few seconds?
3. **Emotional twist** — does the end flip the meaning (sacrifice / loophole / flip)?
4. **Comment power** — does it end with a question viewers can answer about themselves?
5. **Buildable** — doable with block avatars + three.js + Blender props in one town + 1–2 interiors, ≤ 90 s, no Part 2 needed.

## 4. Output format (give 3, recommend 1)
```
"In This Town, <rule>… <2 emojis>"
Rule & symbol:  … (what the HUD meter / visual shows)
Hero & want:    … (new name, new look, new town name)
Twist:          …
Last line:      "<question to the viewer>?"
Score:          hook x/2 · visual x/2 · twist x/2 · comments x/2 · build x/2
```
Then hand the chosen idea to `bmad-forge-idea` (optional) and to `story-video-studio`.

## 5. Idea bank
See `references/idea-bank.md` — 30 pre-checked seeds. Mark a seed as USED there when a video is made from it.

## Where to mine fresh sparks (researched 2026-11-29)
Take ONE strange fact or old motif and build a brand-new world around it; never retell a creator's story.
| Source | What it gives | Use |
|---|---|---|
| Strange-law lists (Fodor's, Listverse, World Nomads, Far & Wide) | a rule that sounds unreal | flip or exaggerate it into the opening rule |
| "History facts that sound fake" lists (All That's Interesting, Ranker, Bored Panda) | absurd true events | keep it light; skip real tragedies with deaths |
| Public-domain folklore (Gutenberg Aesop/Grimm, Pitt folktexts index, Wikipedia creature lists) | old creatures and morals | modern town + new characters; morals make great twists |
| r/WritingPrompts (top posts) | high-concept "what if" patterns; dialogue openers do well | use the pattern, not the prompt text |
| Atlas Obscura | odd places and local customs | a place-based rule ("a building split by a border") |
| TikTok trend reports (TikTok Next 2026) | formats: microdramas, multi-part series, curiosity series | make some ideas SERIES with parts |
Seeds 31–48 in references/idea-bank.md come from this research.
