---
name: story-voice
description: "Keeps the narration and dialogue of the user's animated story videos natural without breaking what makes Shorts work, and adds humor ONLY when the user asks for it. Part 1 (always): removes AI-story clichés ('little did they know', 'in a world where', 'a chill ran down', 'tapestry', 'testament to') while KEEPING hook fragments, rule-of-three rhythm, cliffhangers and the question to YOU. Part 2 (opt-in): before writing any new script, ask the user 'with humor or without?' and, if yes, which kind (a funny side character, a deadpan narrator line, a running gag, a twist on a pattern, a visual gag), placed so it never kills the tension. Use for every new video script, voice line or rewrite; human-speak is for descriptions/websites, this is for scripts."
---

# Story Voice — natural narration, humor only on request

Builds on `human-speak` (MIT, Nate Herk), adapted for **spoken story scripts**. human-speak is for written copy (descriptions, bios, websites). This skill is for what the narrator and the characters *say*.

## Step 0: ALWAYS ask about humor first (user rule, 2026-11-30)
Before writing a new script, ask the user in one short German question, e.g.:
> "Soll in dieses Video Humor rein? (nein / ein bisschen / viel) – und wenn ja, eher eine witzige Nebenfigur, ein trockener Erzähler-Satz oder ein lustiger Bild-Gag?"

- **No answer or "nein" → no humor.** The story stays exactly as it would be without this skill.
- Never add jokes on your own, even when they seem to fit. The user decides every time.
- Note the answer in the episode (comment at the top of make_vo.py: `# humor: none | light | strong (+ kind)`).

## Part 1: Natural narration (always, without changing the story)
**Keep these, they are Shorts techniques, not "AI slop":**
- Hook fragments: "Forty seats. But tonight… forty-one."
- Rule-of-three rhythm for tension: "Same coat. Same face. Same smile."
- A cliffhanger or twist line, and the closing question to YOU.
- Short, punchy sentences; ellipses as spoken pauses.

**Remove or replace these story clichés** (they make the narrator sound like a generic AI story):
| Cliché | Instead |
|---|---|
| "Little did they know…" / "Unbeknownst to her…" | say the fact: "She didn't know the dog was watching." |
| "In a world where…" / "In a land far away…" | name the place: "In Gullreach, the ferry…" |
| "A chill ran down her spine" / "Her heart pounded" | show it: an action or a sound ("She stopped counting.") |
| "It was a testament to…", "tapestry", "delve", "realm", "journey" (as filler) | the concrete thing |
| "Everything changed forever." / "Nothing would ever be the same." | the actual change: "The counter said forty-one." |
| "And that's when she realized…" (every time) | let the line show the realization once, then move on |
| A moral spelled out at the end ("And she learned that…") | end on the image or the question; at most one short line |

`story_check.py` flags these clichés (−0.5 each, max −1.5).

## Part 2: Humor (only when the user said yes)
Humor must not kill the tension. Put it **after** a scare or a reveal (relief) and never inside the hook or the final twist.

| Kind | How | Example (horror, light) |
|---|---|---|
| Funny side character | an animal or a minor character reacts "wrong" | the dog growls at the twins… then at a sandwich |
| Deadpan narrator line | one dry understatement after something big | "The man turned to fog. Tamsin decided she would not be cleaning that up." |
| Running gag | the same small thing 3×, the 3rd time it pays off | Odell never says numbers; at the end he says "…a lot of passengers." |
| Pattern twist (rule of three) | two normal items, the third absurd | "Same coat. Same face. Same terrible haircut." |
| Visual gag (no words) | something in the background the narrator ignores | the old man sleeps through the whole crisis |
| Character voice | `voice-emotion` 'sarcastic' / 'tired' for one line | "Great. Another one." |

- **Amount:** light = 1–2 moments per video; strong = 3–5 moments, but every scare beat stays.
- **Kids/teen audience:** no mean jokes about looks, bodies or real groups; laugh *with* characters.
- After adding humor, run `story_check.py` again. Hook ≤ 4 s and the twist must still be there.

## Checklist
- [ ] Asked the user about humor (and wrote the answer in make_vo.py).
- [ ] No story clichés (story_check), hook fragments and rhythm kept.
- [ ] If humor: placed after tension beats, never in the hook or the last twist; amount as the user chose.
- [ ] Descriptions/titles for the upload go through `human-speak` (not the script).

Related: `story-doctor`, `voice-emotion`, `story-idea-engine`, `human-speak`, `upload-launch`.

**User verdict 2026-12-30: the German voice (Piper + Chatterbox voice conversion) does NOT sound German to them. Do not use it for a finished video; a new way is a task for later, only when they ask. Words recognised correctly says nothing about the accent.**

**German voice in a new session:** `video-studio/setup_german.sh` (about two minutes, 3 GB, free) installs everything and makes a test line; the samples of our narrator and the crew1 cast lie in `video-studio/voice_refs/`. **Several takes:** `shared/best_take.py "text" de *.wav` finds swallowed or invented words. **New character:** `shared/voice_audition.py <folder> "sentence" girl` makes six voices, the user picks one.

**A voice like in a reference video:** `video-studio/shared/voice_match.py <video> <folder> [man|woman]` sorts our free voices by height, liveliness, brightness and tempo and writes the best three. For the kind of voice, never to imitate a real person.
