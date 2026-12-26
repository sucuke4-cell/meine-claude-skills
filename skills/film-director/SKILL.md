---
name: film-director
description: "Directs every video like a small film studio, for ANY project (story Shorts, explainers, tech channel, sleep loops, brand films, new channels): a treatment before any code (three candidate structures and the chosen one with the reason, one or two benchmark works with 'learn / don't take', a shot list where every shot has a reason, a second-by-second beat sheet, a cue map, a sound table), sound as half the film (every visible action has a sound, three layers, at least two real silences, two sound-bridges J/L-cut), pace variety (one acceleration, one breath; reading-time rules for captions and titles), camera grammar (≥ 4 different moves, one signature shot, transitions made from the world itself, subject ≥ 1/3 of the frame at key moments), performance rules, a review loop and ONE fix round, and 'not the last episode again'. Use together with story-architect at the start of every new video or new project, and whenever a video feels flat, samey or amateur."
---

# Film Director

Ideas learned from the Lemo-Opuscar guides (lemomo-ai/lemo-opuscar, docs CC BY-NC 4.0) and rewritten here in my own words and adapted to our pipeline; nothing is copied. Install of the library itself: skill **opuscar-styles**.

## 1. Treatment before code (episodes/<ep>/TREATMENT.md, next to STORY.json)
1. **Three candidate structures**, 2–3 lines each (a journey, a countdown, a before/after, a list that turns, a loop …). Choose one and say why. The first idea is usually the cliché.
2. **Benchmark:** 1–2 real works (films, ads, games, top channels) that set the bar for THIS topic. Write what to learn (pacing, framing, colour logic, sound shape) and what not to take (characters, designs, melodies, shots, logos).
3. **Shot list:** per shot framing (wide/full/medium/close/insert), angle, move (push, pull, pan, track, crane, orbit), duration and **why**.
4. **Beat sheet** second by second (from STORY.json).
5. **Cue map:** where every cut, key action and sound hit lands; music sections if there is music.
6. **Sound table:** per section the ambience bed, the main foley and the music state (none / enters / ducks / stops).

## 2. Sound is half the film
- Every visible action has a sound matched to its material (wood, paper, metal, cloth, snow).
- Three layers: ambience, foley, music (or deliberate no-music). Duck music under voices and key foley.
- At least **two real silences** before the turn or the emotional peak; the first sound after a silence is one of the most important sounds of the film.
- At least **two sound bridges**: the next scene's sound starts before the cut (J-cut) or the last scene's sound runs over it (L-cut).
- Avoid the generic "piano + strings" bed: choose instruments that belong to the world (see orchestra-score).

## 3. Rhythm
- One even speed = failed. Plan one clear acceleration (or slow-down) and at least one breath (a long take, a held pause).
- One action, one sound, one cut — but don't cut on every beat; leave time to see.
- Reading time: caption on screen ≥ 1.8 s and ≥ spoken line + 0.6 s; on-screen text holds ≈ letters ÷ 15 + 1.5 s after it has appeared; a title card ≥ 4 s; gags and fails need time to be understood. Faster = fewer words per screen, not cutting before people finish reading.

## 4. Camera
- At least **four different camera moves** per video and real changes of framing.
- **One signature shot** people remember (a long take, a scale reveal, a transition made from the world: a door, a snowball, a shadow).
- Transitions as one consistent grammar inside the world, not default fades everywhere.
- At key moments the subject fills ≥ 1/3 of the frame height, readable silhouette.
- Any effect that follows a subject (zoom, iris, spotlight, sticker) uses ONE world→screen function (our story_kit toScreen), never hand-typed screen positions.

## 5. Performance
- Anticipation → action → follow-through on every meaningful move; characters change emotion, they don't slide.
- Blend poses with easing; never switch a pose inside an `if` (except a deliberate one-frame comic pop).
- Props sit between the palms; rolling objects turn by distance ÷ radius.
- Check every face at final size, especially the eyebrows: worried and angry are one flip apart.
- Raised arms: shoulder rotation order abduction then flexion, or the arms cross into an X; let the shoulder rise when the arm lifts.

## 6. Review loop, then ONE fix round
1. Contact sheet every 1–2 s, two full passes; 0.2 s strips of every key action (falls, hand-overs, hits).
2. On the final file: loudness (ebur128), blackdetect, speech-to-text on the final mix.
3. Watch it once at full speed with sound.
4. Fix everything found in ONE round, check again; anything bigger is told to the user in one line. After delivery only change what the user asks.

## 7. Not the last episode again
Before building, compare with the previous video of the channel: structure, opening, signature shot, camera path, sound/score shape, ending. At least **4 of 6 must differ**.

## 8. Most common failures
Subject too small or at the frame edge; too dark or the same colour on the same colour; captions over the subject; gags too fast; blank frames in transitions; a tracking effect that loses the subject after the camera moves.

## 9. 3D look notes
Soft area lights plus a low-intensity HDRI read more real than bright ambient light; render key stills at 2× and downsample for crisp edges.

## 10. Rights
References teach grammar only. No existing characters, brands, logos, melodies or shots unless the user owns them. Credits list every third-party asset with source and licence.

## 11. Lessons (scare1b, 2026-12-07)
- **Insert stage:** for close-ups of small objects (a watch, a letter, a key) build a big copy far away from the set (own palm/table, own lights) and cut to it. Turn the camera fill and bloom down there (`camFill: 0`, low bloom, lift 1.0), or the close object blows out to white.
- **Repeated frame:** one locked window/door frame that returns 3× (each time a bit closer, one thing different) builds dread better than new locations.
- **Reverse through glass:** film the hero from where the threat will stand (outside the window). Keep curtains/frames out of the face (curtain open ≥ 0.8).
- **Two-shot on a porch:** check posts/pillars between the camera and the midpoint of the two people; remove the prop or move the camera.
- **From plan to code:** write the beat sheet as the mark table of `film-scene-kit` (`video-studio/scene_kit`). Picture, light and sound then read the same times, and its check runs before the first render.
