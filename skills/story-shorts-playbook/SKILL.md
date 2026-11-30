---
name: story-shorts-playbook
description: "Measured rules for viral narrated story shorts ('In this town…' rule stories, what-if stories, history/explainer cartoons): what hits do and weak videos don't — story structure, the 1.5-second hook, few places revisited, the player-camera default (wide lens, above head height, 2+ people in frame), shot-size mix, camera routes per sentence, cut rules, acting timing, face dosing, activity loops, comic stickers, captions, narrator speed, loudness and an automatic QA pass. Use when planning, scripting, staging, shooting or checking any of the user's story videos, and when a video feels flat, too close, dead or 'low effort'."
---

# Story Shorts Playbook (measured)

Adapted from two free MIT-licensed skills studied on 2026-11-28 (licences in `licenses/`): **roblox-in-this-town** (Heyo-freach; measured viral vs weak "In this town" shorts, Nov 2026) and **claude-animated-shorts** by Mr omi (three.js cartoon shorts, measured from 20 reference shorts). Their Roblox-Studio / Remotion specifics are translated into our three.js pipeline. Never copy anyone's story, characters, shots or channel name — only the measured craft.

**The story decides.** The same channel got 140 k likes for one story and 5.5 k for the next. The baseline below doesn't make a hit, but missing it can kill a good story.

## 1. Story (rule stories)
1. The rule in line 1, said as normal ("In this town, …"); "… except me" works very often.
2. How it works — one concrete example **with a number**.
3. Stakes — a small case and a huge case of the rule.
4. Town life under the rule (a habit, a legend).
5. "And me" — the hero's place in it.
6. A person we meet again, with **2–3 planted details** (name, item, habit) that return at the end.
7. Problem → **three tries that fail**, each bigger → last chance.
8. Big moment → **twist that flips the start** or reveals what the planted details meant.
- Length follows the story: hits 56–180 s, median ~100 s. 3.5–4.7 spoken words/s (estimate 3.7). Numbers as words in the script.
- Every sentence must be showable; if not, plan an insert (sign, phone, clock, calendar).
- End on a comment question that fits the rule (one hit: "type your name the way my town says it" → 35 k comments).
- Explainer/history variant (cartoon shorts): hook = paradox as fact (10–16 words) → setting in 1–2 lines → 3–6 escalation beats with short dialogue → one mystery beat → pivot word **"You see,"** → one mechanism via an everyday analogy → ironic payoff in the last 1–2 sentences, video ends on the last word.

## 2. Hook (first 3 s)
- A character **big, sharp and readable by 1.5 s** (11 of 12 hits, 0 of 5 weak videos) — ideally from frame 0, with the rule visible ON them (our HUD meter / split-flap does this).
- Clean frame, subject centred, nothing in front. Open medium (head 10–15 % of frame height) or close and pull back within ~1 s.
- Weak openings: empty place, dark frame, tiny people, an object, aerial with a tree in front.

## 3. Places and camera (biggest change for us)
- **Few places, revisited from new angles**: 49–83 % of cuts stay in the same place (weak videos: 18–33 %). 2–5 places per story.
- **Player-camera default** (`playerCam()` in camera_kit): FOV 55–70°, camera 2–6 m above head height looking down 15–30°, 9–16 m away, the place and its people in the picture. Our old habit — one face in close-up at eye level with a long lens — measured as "town feels dead".
- Shot mix per video: **45–55 % wide/full, 30–40 % medium, 10–15 % close-up, 5–10 % inserts**; two or more people in frame **40–60 %** of the time. Close-ups only for punchlines, shocks and the one key reaction per scene, max 1–1.5 s, never two in a row.
- Shot size by sentence: new place/scale/crowd → wide; body action/comedy → full; normal narration → medium two-shot; feeling → medium pushing in; punchline/twist → short close-up; named object → insert (0.5 s + 0.25 s per word on it).
- Route per place: one **station** per sentence (`stations()`), glide 1.5–3 s between them (speed never drops to zero mid-route), timed to the first word of the sentence. Blend the look-AT point, never the view direction.
- Every hold creeps in 0.15–0.35 %/frame (`creep()`); no static picture > 3 s unless stillness is the point. QA flags frozen spans ≥ 0.4 s.
- Shot length median 1.4–2.6 s; at least one visible change per sentence.
- Cut when: place/time changes; a punchline lands (cut/punch-in on the stressed word, 0–3 frames early, then hold ≥ 1 s); another character's reaction matters (0.8–1.5 s); an object must be read; the next framing needs > 90° turn or > 3× size change.
- 30° / 1.5× rule between shots of the same subject; keep the 180° line in a dialogue; cut during movement.
- No motion blur in our renders → pans between ~4°/s and a whip pan strobe. Turn slowly or whip (6–10 frames), never in between.
- Impacts: `kick()` — sign flips every frame, decays over 7 frames. Rolls/dutch tilts 4–5° for drama.
- **Camera never inside things**: run `safeCam(scene, head, cam)` on every station (tries 35/70/110° around the subject, then pulls in). Never < 1.2 m from a prop, never inside a head.
- Foreground props (door frame, counter edge, a shoulder ≤ 1/3 of the width) in ~1/3 of shots for depth.

## 4. Staging and acting
- **Show it, then top it**: first show exactly what the sentence says, then push it further (a burger → a counter piled with burgers and a queue out the door). Never add story the script doesn't have.
- For each sentence pick the idea from: literal-and-over-the-top · the rule in daily life · contrast (calm voice over chaos) · the reaction (one screams, one keeps eating) · text in the world.
- Feelings toolbox: **funny** = exaggerated scale, deadpan face next to chaos (hold 1 s), running gag, stickers; **exciting** = countdown in the world, 2–4 s push-in, kick on impact; **mysterious** = reactions before the thing, the thing only in part, pull-back reveal; **eerie** = everyone stops at once, sound drops, all faces turn to camera; **warm** = golden light, slower moves, a small gesture, the one close-up.
- **Every place has its people doing the place's activity in a loop** (eat, queue, type, sweep, scroll a phone) — never idle crowds, never dancing extras, never running into the lens. Target 2+ people in frame 40–60 %.
- Characters face the camera ~45° when speaking/reacting; groups open in a horseshoe toward camera; look targets within 35° of the body direction.
- Reactions start 6–8 frames after the event, head first, body 3–6 frames later (`turnTo`, `take`). Anticipation 4–8 f, 10–20 % overshoot, settle 6–12 f, then a moving hold.
- Faces: calm talking face most of the time; **shock at most twice per video**; big expressions only at turning points; every main character has a default attitude face (bored, smug, calm smile). Faces available: smile, grin, beam, laugh, smug, stern, flat, bored, sad, cry, worried, scared, surprise, angry, determined, suspicious, sideeye, confused, sleepy, evil, love (+ talk + blink variants).
- Recurring hero option: one signature colour/piece in every video. Side roles readable from one item (chef hat, police cap, top hat).

## 5. Graphics, captions, sound
- Comic stickers on the words (`sticker()`): "???", "ZZZ", "!", "♥", "1 HOUR LATER", labels on doors. One at a time, 0.5–2 s, never over a face.
- Captions on every word: 1–3 small words in the lower third OR one big word mid-screen; stressed word yellow (we use one big word).
- Narrator lively, no pause > 0.8 s; -14 to -16 LUFS, true peak ≤ -1 dBFS **after** AAC encoding (normalise to TP -2.5), music 8–12 dB under the voice, SFX on every visible event.
- Low-effort signals to avoid: flicker, characters sliding, camera inside a tree/wall/person, a shoulder filling the frame, long turns over empty pavement, busy effects ("more detail is not better" — the authors' biggest lesson).

## 6. Workflow additions
1. Script → voice → word times → every event anchored to a word (we already do this via timeline.json).
2. **Plan place 1 → stills sheet → fix in one pass → render place 1** before the rest (saves re-renders).
3. Measure before rendering: per shot, how many people in frame, FOV, close-up share — compare with section 3 targets.
4. After the final encode run **`python3 video-studio/shared/qa.py out/<name>.mp4`** (black/white frames, frozen spans, 1-frame pops, loudness, true peak, length). Fix what it finds.
5. Sound-off test: in every shot, can a viewer tell what happens? Is there one moment per place worth showing a friend?

## Caption colour roles (from the herk-edit-kit playbook, MIT, 2026-11-30)
- Colour means something, always the whole word: **red** = danger / loss / the wrong way, **teal** = the key idea or rule, **green** = the fix / payoff / safety, **gold** = YOU and the series' magic word.
- Colour about 25–45 % of the meaningful words, never filler words. Keep one caption look for the whole video.
- Never place captions over a mouth. In close-ups, aim the camera below the face (`ly -0.6`) so the face sits above the caption line.
- Code: `import { roleHL } from '../../shared/story_kit.js'; const HL = roleHL({ key: /forty-one|41/i });` → `T.finish(t, C, { HL, … })`.
