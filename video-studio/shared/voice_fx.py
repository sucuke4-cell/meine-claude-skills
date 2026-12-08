"""Emotion in the voice (skill: voice-emotion). Kokoro voices read every line the same way → shape each line per emotion.
In make_vo.py a segment may get a 5th field:  (gap, spk, key, text, 'angry')
  from voice_fx import EMO, perform
  speed *= EMO[emo]['speed']   (before k.create)      s = perform(s, sr, emo)   (after pitch, before polish)
Emotions: neutral, happy, excited, sad, scared, whisper, angry, shout, tired, mysterious, sarcastic
What each does (all deterministic):
  speed    tempo of the TTS (panic/excited faster, sad/tired slower)
  pitch    extra semitones via resampling (happy/excited up, sad/tired/mysterious down)
  gain     loudness (whisper quiet, shout loud)
  whisper  replaces the voiced tone by breath noise shaped like the voice (envelope-follower × band noise) + a little original
  grit     soft saturation for anger/shouting; tremble = fast amplitude wobble for fear/crying; air = breath noise mixed in
  lead     extra silence before the line (dramatic pause) — make_vo adds it to the gap
"""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
EMO = {
  # 2026-12-06 (scare1, user: "the voice makes weird noises"): no synthetic noise any more — the 9 Hz tremble, the
  # breath-noise whisper and the air hiss sounded like static/robot warble. Emotion now = tempo, a small pitch shift,
  # tone colour (dark/bright) and pauses only. The old effects stay available as 'old_whisper' / 'old_scared'.
  'neutral':    dict(speed=1.00, pitch=0.0, gain=1.0),
  'happy':      dict(speed=1.06, pitch=1.0, gain=1.05, bright=0.3),
  'excited':    dict(speed=1.14, pitch=1.6, gain=1.12, bright=0.4),
  'sad':        dict(speed=0.88, pitch=-1.0, gain=0.85, dark=0.3, lead=0.15),
  'scared':     dict(speed=1.04, pitch=0.6, gain=0.9, dark=0.1),
  'hushed':     dict(speed=0.92, pitch=0.0, gain=0.8, dark=0.35, thin=1),          # quiet, close, intimate — the clean "whisper"
  'whisper':    dict(speed=0.92, pitch=0.0, gain=0.8, dark=0.35, thin=1),          # = hushed (old noise whisper removed)
  'angry':      dict(speed=1.05, pitch=-0.6, gain=1.2, grit=0.35, bright=0.2),
  'shout':      dict(speed=1.04, pitch=1.2, gain=1.35, grit=0.5, bright=0.4),
  'tired':      dict(speed=0.84, pitch=-1.3, gain=0.85, dark=0.4),
  'mysterious': dict(speed=0.9, pitch=-1.5, gain=0.92, dark=0.25, lead=0.2),
  'sarcastic':  dict(speed=0.93, pitch=-0.4, gain=1.0),
  'old_whisper': dict(speed=0.94, pitch=0.0, gain=0.75, whisper=0.4),
  'old_scared':  dict(speed=1.12, pitch=0.8, gain=0.9, tremble=0.18, air=0.05),
}
def _bp(x, sr, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
def _env(x, sr, ms=12):
    n = max(1, int(sr * ms / 1000)); k = np.ones(n) / n; return np.convolve(np.abs(x), k, 'same')
# 2026-12-08 (scare1b, user: "Opas Stimme hat sich jedes Mal geändert"): mysterious −1.5 st, happy +1 st, hushed thin/dark
# made ONE character sound like three people. same_voice=True (default) = VOICE LOCK: pitch shift max ±0.3 st, no 'thin',
# dark/bright max 0.15. Emotion then comes from tempo, loudness and pauses — the person stays recognisable.
# Check every episode with: python3 shared/character_voice_check.py episodes/EP (backup check; the lock is the real fix).
VOICE_LOCK = dict(pitch=0.3, tone=0.15)
def perform(s, sr, emo='neutral', seed=7, same_voice=True):
    e = dict(EMO.get(emo or 'neutral', EMO['neutral'])); rng = np.random.default_rng(seed); s = s.astype(np.float64)
    if same_voice:
        if e.get('pitch'): e['pitch'] = max(-VOICE_LOCK['pitch'], min(VOICE_LOCK['pitch'], e['pitch']))
        e.pop('thin', None)
        for k in ('dark', 'bright'):
            if e.get(k): e[k] = min(e[k], VOICE_LOCK['tone'])
    if e.get('pitch'):  # resample: up = higher + shorter; the tempo shift is small at ±1.5 st and fits the emotion
        r = 2 ** (e['pitch'] / 12); a, b = 1000, int(round(1000 * r)); s = resample_poly(s, a, b)
    if e.get('whisper'):
        env = _env(s, sr, 15); noise = _bp(rng.standard_normal(len(s)), sr, 1200, 7000); noise *= env / (np.abs(noise).mean() + 1e-9) * 0.5
        s = s * (1 - e['whisper']) + noise * e['whisper'] + _bp(s, sr, 2500, 7000) * 0.4 * e['whisper']
    if e.get('air'): s = s + _bp(rng.standard_normal(len(s)), sr, 3000, 9000) * _env(s, sr, 20) * e['air'] * 4
    if e.get('tremble'): t = np.arange(len(s)) / sr; s = s * (1 - e['tremble'] * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)))
    if e.get('grit'): g = 1 + e['grit'] * 6; s = np.tanh(s * g) / np.tanh(g) * np.max(np.abs(s))
    if e.get('bright'): s = s + _bp(s, sr, 2500, 7500) * e['bright']
    if e.get('dark'): s = s - _bp(s, sr, 3000, 9000) * e['dark']
    if e.get('thin'): s = sosfilt(butter(2, 180, 'high', fs=sr, output='sos'), s)   # less chest = sounds closer/quieter, without noise
    s = s * e.get('gain', 1.0); pk = np.max(np.abs(s)) + 1e-9
    if pk > 0.98: s = s * 0.98 / pk
    if e.get('lead'): s = np.concatenate([np.zeros(int(sr * e['lead'])), s])
    return s.astype(np.float32)


# ---------- loudness: every line the same level after the effects (aboard_full lesson: whispered lines were 10-14 dB too quiet → "no voice") ----------
def level(s, target_db=-19.0):
    """Scale a voice line so its voiced RMS sits at target_db (dBFS). Use on EVERY line after perform()."""
    s = np.asarray(s, dtype=np.float64); v = s[np.abs(s) > 0.02 * (np.max(np.abs(s)) + 1e-9)]
    rms = np.sqrt(np.mean(v ** 2)) + 1e-9; s = s * (10 ** (target_db / 20) / rms)
    pk = np.max(np.abs(s)); return s * (0.98 / pk) if pk > 0.98 else s

def narrator_emo(emo):
    """The narrator keeps the user's chosen voice: only a small tempo change, no pitch/dark/air/whisper."""
    e = EMO.get(emo or 'neutral', EMO['neutral']); return max(0.95, min(1.05, e.get('speed', 1.0)))
