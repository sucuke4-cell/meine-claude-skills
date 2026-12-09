---
name: horror-dread
description: "Makes the user's horror/creepy story Shorts actually scary while staying TikTok/YouTube safe (no blood, no violence on screen): dread over shock (Hitchcock's bomb under the table — tell the viewer the danger early), evidence instead of the monster, 'wrong' details in normal scenes, the rule-of-three loop where one detail changes, false calm before the last scare, silence choreography (remove an expected sound, then the beat), camera for dread (slow push-in, long hold, empty frame, off-screen space, the thing in the background the hero doesn't see), clear readable twists and a lingering last image. Use together with story-architect for every horror, creepy, mystery or 'town rule' story, and when the user says a horror video isn't scary or has no tension."
---

# Horror Dread

Use with **story-architect** (structure) and **sound-design** (earshot sounds). Lesson from scare1 (2026-12-06): pretty night shots and a twist are not horror; tension needs TIME, a known danger and silence.

## 1. The danger must be known (dread), not sprung (shock)
- State the cost of breaking the rule in the first 15 s, through a character who believes it ("Every one of them was somebody who counted"). From then on every count is a bomb ticking under the table.
- A jump scare is the release of built dread, used ONCE near the end — never the whole video.
- Keep the threat partly unexplained: show the rule and its effect, never the mechanism.

## 2. Show evidence, not the monster
- Something that should not move has moved (a head turned since the last shot; one more scarecrow than before).
- A familiar thing behaves wrong: a habit of a lost person (Grandpa's three taps) coming from the wrong place.
- A sound without a source (knocking, straw rustling behind the camera).
- Fragments: a hand at the window, a shadow on the curtain, a silhouette in the fog — hold it, never orbit around it.

## 3. The loop: same, same, different
Repeat one shot setup three times (same framing, same line rhythm). Change ONE detail each time, the third time closer and quieter. The viewer starts scanning the frame — that is attention you've earned.

## 4. Pressure curve
- Build → small release (false alarm, a warm moment, morning light) → build higher. A short needs 2 peaks: a middle scare and the final one.
- **False calm** right before the last beat: a quiet line, a normal sound back, the hero relaxes. Then the twist.

## 5. Silence choreography (with sound-design / earshot)
- Establish a bed (wind, crickets, a clock, a heartbeat), then **remove it** before the key moment: the gap makes viewers expect something.
- Hold 1.5–3 s of near-silence with picture only, then ONE sound (a tap, a creak), not a loud boom.
- A ticking object (watch, clock) that STOPS is a perfect beat.
- No music unless a real fitting track exists (user rule); never loud stings over speech.

## 6. Camera for dread (with cuts-and-camera, cinematic-lens)
- Slow push-in on a face or a window over 3–5 s; long holds instead of fast cuts in the build; fast cuts only in the climax.
- Leave negative space: an empty doorway, a dark window behind the hero — the viewer watches it.
- Background threat: the danger in the back of the frame, in focus range but small, while the hero faces us (viewer knows, hero doesn't).
- POV through glass/windows and from low angles; keep night READABLE (moon key light, warm windows; creature-craft brightness rules).

## 7. Platform-safe scare toolbox (no blood, no violence)
Turning heads, something closer each time, a knock from inside, a familiar voice from the wrong place, a reflection that doesn't match, a light going out, the count being one more, the hero discovering a change on himself (straw at the sleeve), an empty spot where someone stood. Kids in danger: imply, never show harm.

## 8. Endings
- Lingering last image, 2–3 s, no explanation, then the question ("How many did YOU count?") and end card.
- One thread stays open (who is the next one?). The twist itself must still be clear in one sentence.

## 9. Voices in horror
- No synthetic whisper noise, tremble or breath hiss (sounded like "weird noises" to the user). Fear = slower, shorter lines, pauses, and the clean `hushed` / `scared` modes in voice_fx (see voice-emotion).
- Leave space around lines: horror narration is slower than comedy (narrator speed 0.9–0.95, gaps 0.5–1.2 s).

## 10. Lessons scare1b (user feedback 2026-12-08) — clarity and "what happens next?"
The user had to watch scare1b several times to understand it, and felt no tension: "nothing made me wonder what happens next". Wind ran under the whole video and Grandpa's voice changed every line.
- **Understand on the first watch.** Show the rule's consequence on screen early (`rule_shown`, by ~30 s): we SEE what happens to someone who counts. Do not hide the core logic in one whispered line. Write `retell` (≤ 3 plain sentences a first-time viewer could say); if it needs "wait, so…", the plot is too hidden.
- **The viewer must always be guessing.** Every beat ends on one open question (`question`) and pays an earlier one off (`answered_in`). Classic engines: a countdown the viewer can count along with; the viewer knows the danger before the hero (`anticipation`, Hitchcock's bomb); a choice where both options are bad; a rule that is about to be broken by accident.
- **Build it like a short film:** act 1 setup ≤ 30 % (who, rule, cost, bond), act 2 rising complications where each answer opens a worse question, act 3 climax + twist + final image. Target ~90 s, up to 2 min when the story needs it.
- **Escalate with information, not only with louder scares:** each act-2 beat should change what the viewer believes (new clue, a rule detail, a lie exposed).
- Ambience beds only while their source is on screen — `mixdown.ambience_check()` fails a bed audible > 35 % of the runtime. Silence is the horror bed.
- Character voices stay locked (voice-emotion → VOICE LOCK).

### lights1 lesson (2026-12-09): no long black screens
A 2.6 s hard black after the twist ("click" → black, wrong whistle over it) failed film_gate (RED: empty flat frames, frozen span) and qa
(118 near-black frames). Keep the sound beat, but give the eye something that tells the story: lights1 cut to the signature overhead
ring with no. 13 now dark (only 15 and 17 still burning), slightly tinted. Dips to black between scenes: half ≤ 0.2 s.
