---
name: voice-emotion
description: "Emotion in the voices of the user's story videos: an optional 5th field per line in make_vo.py ('happy', 'excited', 'sad', 'scared', 'whisper', 'angry', 'shout', 'tired', 'mysterious', 'sarcastic') changes tempo, pitch, loudness and texture via shared/voice_fx.py (whisper = breath noise shaped like the voice, anger/shouting = soft grit, fear = tremble, sadness = slower, darker, a pause before). Use when writing every script line, and when the user says voices sound flat or all the same."
---

# Voice Emotion

```python
SCENES = [ (3, 0, [(0.15,"N","door","Something knocked.", 'mysterious'),
                   (0.2,"G","who","Who's there?!", 'scared')], 0.15) ]
```
- `make_vo.py` (fish1, puppet1, sesame1, tower1, holle1, garden1 and every copy) applies `EMO[emo]['speed']` to Kokoro and `perform()` to the audio. Lines without a 5th field stay neutral, as before.
- **Choose per line, not per character.** The same person whispers in the hut and shouts at the gate.
- **Contrast sells:** whisper before a scare, shout after a quiet line, a sad line slower with a pause before it.
- **Don't overdo it:** at most 2–3 emotional lines per video plus the narrator's mood shifts.
- **Demo:** the same sentence in 9 emotions is in the session scratchpad (stimmen_gefuehle.mp3).

## Hard rules after user feedback on "41 Aboard" (2026-11-30): "the characters talk but have no voice", "the voice sounds a bit different"
- **Every line equally loud.** After `perform()`, always run `s = level(s, -19.0)` (voice_fx). The old whisper preset left lines 10–14 dB under the narrator, and in the mix they disappeared. `shared/vo_check.py <ep>` runs in build.sh and FAILS any line > 3 dB under the median.
- **Whisper = breath on top of the voice, never instead of it** (`whisper=0.4`, was 0.85). The words must stay understandable.
- **The narrator never gets a timbre effect.** The user chose am_adam 0.82 +6 st and wants exactly that voice. For `spk == 'N'` use only `narrator_emo(emo)` (tempo 0.95–1.05) and skip `perform()`. Emotions (pitch, dark, air, whisper, tremble) are for the characters only.
- Template lines for make_vo.py:
  `from voice_fx import EMO, perform, level, narrator_emo`
  `speed=speed * ((narrator_emo(emo) if spk == 'N' else EMO[emo]['speed']) if emo else 1)`
  `if emo and spk != 'N': s = perform(s, sr, emo)` … `s = level(s, -19.0)`

## Lesson meme1 (2026-11-30)
- The `whisper` preset AND a pitched-down `am_michael` both made "kitty" sound like "carry" (final_check heard "nice carry"). If final_check misses a key word: change the voice (am_onyx worked) or the wording first, then the effect. "Hi-yah!" → heard "hiya" is fine (spelling only).

## Narrator check (2026-12-01): `shared/voice_check.py <ep>`
Measures every narrator line with librosa (free, ISC; `pip install librosa` once — build.sh runs it automatically when librosa is there) and compares with `video-studio/voice_ref.json` (reference = meme1, same narrator settings as dragonegg1 which the user liked; renew with `--save-ref`).
RED when one line is > 3.2 semitones or > 25 % brighter/darker than the others (a whisper/air/dark effect landed on the narrator — tested: whisper → +31…45 %, caught) or the whole episode is > 2.5 st / > 12 % brightness off the reference (wrong voice, speed or resampling). Natural intonation (±2.3 st, ±13 %) stays green. Never use librosa's pitch_shift/time_stretch on voices ("water in the microphone").

## Keep soft word onsets (gifts1 / pets1, 2026-12-03)
- make_vo trimmed silence with `|s| > 0.01` and 25 ms pre-roll → soft starts (sh, j, f, h) were cut: "She started over twice" became "…e started", "Just in case" became "in case" (final_check heard it). Use threshold 0.004 and 100 ms pre-roll (`a[0] - 2400` at 24 kHz). New episodes copy this from gifts1/thoughts1/snow1 make_vo.py.
- Correction (gifts1, later the same day): the "…e started" report was a FALSE alarm of final_check — Kokoro starts the wav right on the "Sh", and whisper on the isolated line and on the 2 s of the final mix both heard "She started over twice". Before changing a mix because final_check misses the first word, transcribe that line's wav and a 2 s cut of audio/final.wav. (The 0.004 / 100 ms trim is still safer and stays.)

## Lesson scare1 (2026-12-06): one-word whispers vanish
A whispered single word ("Eight.", "Nine.") was heard as "Thanks" / nothing, even alone and at −19 dB. Whisper only lines of 3+ words; say single counted words `scared` (soft, still voiced). Check one line alone with faster-whisper before the full build if a line is short and whispered.

## 2026-12-06: no synthetic noise in voices (user: "the voice makes weird noises" in scare1)
voice_fx no longer adds breath noise (whisper), a 9 Hz amplitude tremble (scared) or air hiss (sad/tired/mysterious). Those sounded like static and robot warble. Use `hushed` (= `whisper` now: slower, quieter, darker, less chest) and `scared` (a little faster and higher, no wobble). Show fear with short lines and pauses in the script instead. The old effects stay as `old_whisper` / `old_scared` and should not be used. Kid voices: keep the pitch shift moderate (rs 1000/1150 ≈ +2.4 st); 1000/1250 made Jonah sound sped-up and thin.

## VOICE LOCK for characters (scare1b, user 2026-12-08: "beim Opa hat sich die Stimme jedes Mal geändert")
Cause: per-line emotions shifted Grandpa's pitch (mysterious −1.5 st, happy +1 st) and the `hushed` thin filter removed his chest → three different men.
- `perform(s, sr, emo)` now has `same_voice=True` by default: pitch shift capped at ±0.3 st, no `thin`, dark/bright ≤ 0.15. Emotion comes from tempo, loudness, pauses and the WORDS. Use `same_voice=False` only for a deliberate change (possession, a voice behind glass, a transformed character) and say so in the plan.
- One Kokoro voice + one speed + one pitch per character for the whole episode (and the series: character-bible). Never pick a different base voice for "the scared version".
- Backup check after make_vo.py: `python3 shared/character_voice_check.py episodes/EP` (pitch per line within 3 st and brightness within 25 % of that character's median).
