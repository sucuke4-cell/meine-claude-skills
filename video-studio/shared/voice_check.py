#!/usr/bin/env python3
"""voice_check.py <episode> [--save-ref] [--speaker N] — does the NARRATOR sound like he always does? (skill: voice-emotion, 2026-12-01)
User feedback 2026-11-30 ("41 Aboard"): the narrator voice "sounded a bit different" — emotion effects had changed the chosen voice
(am_adam 0.82 +6 semitones). This check measures every narrator line (the per-line wavs in <episode>/audio/, before the mix) with
librosa (ISC licence; installed on demand: pip install librosa) and compares it with the stored reference profile
video-studio/voice_ref.json (made once from a video the user liked, with --save-ref).

Per line: median pitch (pyin, semitones), brightness (median spectral centroid), loudness (RMS dB) and speaking speed (onsets per second).
 ✗ RED    a line is > 3.2 semitones or > 25 % brighter/darker than the episode median (an effect on the narrator), or the whole
          episode is > 2.5 st / > 12 % brightness away from the reference (wrong voice, speed or resampling)
 ! YELLOW speed > 25 % away from the reference
Calibrated 2026-12-01 on meme1–3: natural line-to-line spread ±2.3 st pitch, ±13 % brightness; episode medians within 1.5 st and 0.5 %
brightness. Effects on a narrator line measured: whisper +45 % brightness (caught), excited +3.6 st (caught), sad/mysterious −0.5…−1.4 st
(too small to tell from normal intonation — make_vo.py's narrator_emo() keeps those off the narrator anyway).
Exit 2 on RED (build.sh only reports it). Characters are not checked (their emotions are allowed to change their voice)."""
import json, os, sys
import numpy as np
try:
    import librosa
except ImportError:
    sys.exit('voice_check: librosa missing → pip install librosa (free, ~300 MB with numba); skipped')
import soundfile as sf
ep = sys.argv[1].rstrip('/'); spk = sys.argv[sys.argv.index('--speaker') + 1] if '--speaker' in sys.argv else 'N'
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(root, 'voice_ref.json')
TL = json.load(open(os.path.join(ep, 'timeline.json'))); lines = [(k, v) for k, v in TL['vo'].items() if v['spk'] == spk]
if not lines: sys.exit(f'voice_check: no lines for speaker {spk}')
st = lambda f: 12 * np.log2(f / 440.0) + 69   # Hz → MIDI semitones
rows = []
for key, v in lines:
    if not v.get('file'): continue                      # song / music slots (fries1) have no voice file
    y, sr = sf.read(os.path.join(ep, v['file'])); y = y.mean(1) if y.ndim > 1 else y; y = y.astype(np.float32)
    f0, voiced, _ = librosa.pyin(y, fmin=70, fmax=600, sr=sr, frame_length=2048)
    f0 = f0[voiced & ~np.isnan(f0)]
    if len(f0) < 5: continue
    cen = float(np.median(librosa.feature.spectral_centroid(y=y, sr=sr)))
    rms = float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9))
    ons = len(librosa.onset.onset_detect(y=y, sr=sr)) / max(0.3, len(y) / sr)
    rows.append({'line': key, 'pitch_st': float(np.median(st(f0))), 'pitch_hz': float(np.median(f0)), 'bright_hz': cen, 'rms_db': rms, 'rate': ons})
P = {k: float(np.median([r[k] for r in rows])) for k in ('pitch_st', 'pitch_hz', 'bright_hz', 'rms_db', 'rate')}
print(f"VOICE CHECK {ep} speaker {spk}: {len(rows)} lines · pitch {P['pitch_hz']:.0f} Hz ({P['pitch_st']:.1f} st) · brightness {P['bright_hz']:.0f} Hz · speed {P['rate']:.2f} onsets/s · loudness {P['rms_db']:.1f} dB")
if '--save-ref' in sys.argv:
    json.dump({'speaker': spk, 'from': os.path.basename(ep), **P}, open(REF, 'w'), indent=1); print(f'  reference saved → {REF}'); sys.exit(0)
red, yellow = [], []
for r in rows:
    if abs(r['pitch_st'] - P['pitch_st']) > 3.2: red.append(f"line '{r['line']}' pitch {r['pitch_hz']:.0f} Hz is {r['pitch_st'] - P['pitch_st']:+.1f} st from the other lines — an effect changed the narrator?")
    if abs(r['bright_hz'] / P['bright_hz'] - 1) > 0.25: red.append(f"line '{r['line']}' sounds {r['bright_hz'] / P['bright_hz'] - 1:+.0%} brighter/darker than the other lines — whisper/air/dark effect on the narrator?")
if os.path.exists(REF):
    R = json.load(open(REF)); dp = P['pitch_st'] - R['pitch_st']
    if abs(dp) > 2.5: red.append(f"narrator pitch {P['pitch_hz']:.0f} Hz is {dp:+.1f} semitones from the reference ({R['pitch_hz']:.0f} Hz, {R['from']}) — check voice / speed / resampling in make_vo.py")
    rb = P['bright_hz'] / R['bright_hz'] - 1
    if abs(rb) > 0.12: red.append(f"narrator brightness {rb:+.0%} vs the reference ({R['from']}) — a timbre effect on all lines?")
    rr = P['rate'] / R['rate'] - 1
    if abs(rr) > 0.25: yellow.append(f"speed {rr:+.0%} vs the reference ({R['from']})")
else: yellow.append('no reference yet → run once with --save-ref on a video the user liked')
for m in red: print('  ✗ RED   ', m)
for m in yellow: print('  ! YELLOW', m)
print('  RESULT:', 'RED — the narrator sounds different' if red else 'YELLOW — listen to it' if yellow else 'OK — same narrator as the reference'); sys.exit(2 if red else 0)
