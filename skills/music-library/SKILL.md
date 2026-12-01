---
name: music-library
description: "Better music for the user's story videos: picks the music mood per beat (music.render_music moods + foley beds incl. the new spooky_comedy for horror with humor), keeps the bed about 11 dB under the voice (mixdown.py), and — when the user wants real tracks — uses only free tracks with a clear license (YouTube Audio Library, Pixabay Music) that the user downloads and sends, stored with their license note in video-studio/music/. Use when writing make_audio.py and when the user says the music is boring, too simple or the wrong mood."
---

# Music Library

## 1. Built-in (always free, no license questions)
- `music.render_music(cues, D)` moods: mystery, tension, action, sad, otherworld, dread, climax, warm, hope, silence.
- `foley` beds: playful, magic, spooky, medieval, epic, **spooky_comedy** (tiptoe pizzicato + music box) for horror with humor, `phonk` (mog1, 2026-12-01). ⚠ USER FEEDBACK 2026-12-01: "that was definitely not phonk" — the code-made phonk does NOT sound like the real genre. Never call it phonk again; for genre music (phonk, Bollywood, trap …) use a real free track the user downloads (Pixabay Music / YouTube Audio Library) or a TikTok in-app sound at upload, and say so honestly in the plan.
- Pick by beat: hook = mystery/dread, set-up = tension, scare = silence → hit, funny beat = spooky_comedy for 2–6 s, ending = warm or dread (twist).
- Transpose with `foley.key(x, semis)` so each episode sounds a little different; series keep one key (looks/<name>.json → music.key).

## 2. Real tracks (only if the user wants them)
- Sources: **YouTube Audio Library** (in YouTube Studio → Audio library; check "Attribution not required"), **Pixabay Music** (Pixabay Content License). Check the license page every time: terms change.
- The user downloads on the phone and sends the file. Store it as `video-studio/music/<mood>-<name>.mp3` with a `.txt` next to it: source URL, license, date, attribution text (if needed → into the description).
- Never use songs from TikTok/YouTube videos, film soundtracks or anything without a stated license (Content ID claims, muted videos).

## 3. Mix
- Bed ≈ 11 dB under the voice, ducked under speech, no fade on the last word → `mixdown.finish_mix`.
- Silence before a big scare (0.3–0.6 s) makes the hit land. Music stops for the final question.

Related: `sound-world`, `voice-emotion`, `story-voice` (humor), `channel-look`.
