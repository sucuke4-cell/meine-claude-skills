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

## Music for a GAME (learned on Rain Catcher, 2026-12-27)
The user heard the result and approved it ("Musik passt", 2026-12-27).
A film score plays once, game music plays for hours next to sounds that matter more.
- **One theme for the whole game.** Take the tune the user already approved and turn it: calm = major, half as many notes, thumb piano / harp / clarinet / flute; boss = the same tune in minor on horns + trombone; rage = 10 % faster, a half step higher, bells and organ, a slow heavy part in the middle; win = 4 s of the bright tune. It belongs together and it is less work.
- **Calm music ends.** ~90 s, then 50-90 s of only the world's own sound. An endless loop annoys.
- **Leave the sound of the world free.** Rain lives above 2.5 kHz: low-pass every plucked instrument for itself (kalimba 1.7 k, harp 2.2 k, pizzicato and flute 2.6 k); a softer top on the whole mix is not enough. Mix with the REAL loop of the game at the REAL volumes. Target: music 3-4 LU over the rain, and in 0.5 s windows above 2.5 kHz the rain is in front > 75 % of the time and never covered for more than 2 s.
- **Is the tune in front? Measure it.** Keep one track per instrument, compare the median of the tune with the rest without kick and bass. Before the check, solo clarinet and flute were 2-5 dB BELOW their strings, and nobody would have known from the loudness of the mix.
- **Seamless loop with an intro in ONE file:** render intro + loop + the first bars of the loop again; loop from (intro + 8 beats) to (that + loop length), so the tail of the intro is gone at both ends. Both ends must be the SAME performance: the random seed of a note comes from its place IN THE LOOP (crc32 of time, instrument, pitch), for drum hits too (`S.seed` before `S.hit`). With free random numbers the ends differed by -8 dB, with this by -80 dB. Roblox: `PlaybackRegionsEnabled`, `LoopRegion` (not yet tried in Studio).
- **Boss music leaves room:** a quiet part in the middle (pizzicato, marimba, clarinet) so attacks can be heard, music down to half for ~0.9 s at a warning, no dissonant hit at full force when the rage starts (it comes right after a quiet moment, 13 dB louder scares people).
- **Speed:** cache notes on disk, `uniform_filter1d` instead of `np.convolve` for envelopes (3 min became under 1 min), one process per piece with `OMP_NUM_THREADS=1`.
- **Many pieces at once (21 in one go):** write the notes as TEXT (`'G3:2 D4:1 Bb3:3 | ...'` + chord names per bar) and let a small arranger make bass, figures and drums out of the chords. A dry run without sound then checks in seconds: does every bar add up, is every note in the range of its instrument, which long notes rub a half step against the chord. Vault: `Games/RainCatcher/design/musik_v1/satz.py` + `stuecke.py`.
- **What makes pieces different is not the instrument:** give each one its own METER and pulse first (6/8 rope song, 7/8 cable, 12/8 hunt, waltz, swing, slow 4/4), then key, tune, lead instruments, and one idea nobody else has (a clock that strikes twelve, a bass that sinks, a heartbeat). A shared five-note head keeps them one family.
- **Tune in front, automatically:** keep the lead as its own track and lift it per part until it is 3.5 dB (calm music 4.5 dB) over the rest.
- **Tuning trap:** one overtone alone lies. A tuning check that took the strongest partial bent tubular bells by 30 cents and missed a xylophone that was 79 cents off. Strings and pipes: weighted middle of five overtones; bells use the 2nd, bars the 1st only; drums stay as recorded.
- Loop start only after the intro's gong has died (about 6.5 s), otherwise the two ends differ. The last intro bar needs a pulse that grows, or the first beat jumps out by 20 dB.
- `vcsl` (harp, marimba, tubular bells, toms, organ, glockenspiel; CC0) downloads itself on first use, 285 MB.
