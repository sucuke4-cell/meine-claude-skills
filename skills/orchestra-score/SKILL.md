---
name: orchestra-score
description: "Writes original music from REAL orchestra recordings (CC0 VSCO 2 CE samples via the MIT sampler of Lemo-Opuscar, wrapped in video-studio/shared/orchestra.py): strings, solo violin, cello, double bass, woodwinds, brass, timpani, gong, percussion — scored as events (time, instrument, pitch, duration, velocity, pan) and locked to the story beats. Recipes for horror (low drone + creeping high tremolo + heartbeat timpani + silence + stinger), heart (string pad + solo melody + pizzicato bass), adventure (spiccato ostinato + brass motif + build to a hit), plus mixing rules (low end, voice 10 dB above music). Use when a video needs music and no fitting real track exists in video-studio/music — approved by the user on 2026-12-06."
---

# Orchestra Score

**Status:** APPROVED by the user on 2026-12-06 after the listening test (out/hoertest_orchester.m4a: horror, heart, adventure): "du darfst mit Musik". Real-recording orchestra scores are allowed; pure numpy-synth genre imitations stay forbidden.

## Setup (new container)
The Default environment's setup script installs it in every new session (user request). Check `~/lemo-opuscar/core/audio/instruments/vsco2ce`; if missing run `bash tools/setup_video_tools.sh` (skills repo). Manual steps:
```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/lemomo-ai/lemo-opuscar.git ~/lemo-opuscar
cd ~/lemo-opuscar && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt && sh tools/fetch.sh instruments vsco2ce
```
(vsco2ce = 396 MB orchestra; optional `salamander` piano 218 MB, `vcsl`, `freepats`, `karoryfer`; all CC0 or CC BY — check `S.credits(names)` and put CC BY lines in the description.) Run scores with `~/lemo-opuscar/.venv/bin/python` or import `shared/orchestra.py` from make_audio.py when numpy/scipy/soxr/soundfile are installed.

## Writing a score
- Events: `(t, 'cellos', 'D3', dur, vel, pan)` or dicts with `attack` (string swell) / `release`. `S.seed(n)` first (deterministic). `S.room(x, size, mix)` for space.
- Instruments (vsco2ce): violins, violins_trem, violins_pizz, violins_spic, violin (solo), violas, cellos, cellos_pizz, cellos_spic, contrabass(_pizz), flute, clarinet, oboe, bassoon (+ _stac), trumpet(_mute), horn, trombone, tuba (+ _stac), timpani, bass_drum, snare (roll), crash, gong, tambourine, sleighbells…
- Keep transpositions within the sampled range (written ranges in ~/lemo-opuscar/core/audio/INSTRUMENTS.md §5).
- Lock to STORY.json: music enters, ducks and STOPS on beats; silence before the twist; the first sound after silence is a hit.

## Recipes (from the listening test, example_cues.py)
- **Horror:** contrabass + cellos drone on D, a second cello a minor second above (Eb) fading in; violins tremolo cluster A5–Bb5–D6 with slow attack; heartbeat on timpani (double hit, speeding up); sparse pizzicato; hard cut to silence 2 s; stinger = gong + bass drum + trombone D2 + horn Eb3 + high tremolo.
- **Heart:** D–Bm–G–A string pad (cellos/violas/violins with 0.6–0.8 s attack), pizzicato bass on the roots, solo violin melody starting after one bar; reverb size 0.7.
- **Adventure:** cellos spiccato ostinato at ~143 bpm eighths, violins spiccato above, timpani every bar, horn + trombone motif, snare roll into a full brass + crash hit.

## Mix rules
- Voice ≈ 10 dB above the music (our finish_mix bed setting) and duck under key foley.
- Low end: keep 20–120 Hz about −3 dB relative to the rest; no pad notes below MIDI 48 except the deliberate drone; basses need 2nd/3rd harmonics to be heard on phones.
- Instruments that belong to the world, not a generic piano+strings bed (film-director §2).
