"""Foley + extra music moods (skill: sound-world). Pure numpy, deterministic (seed), 48 kHz mono float arrays.
In make_audio.py:   sys.path has ../../shared →  from foley import *   then  add(step('stone'), t, 0.3)  etc.
FOOTSTEPS by surface: step(surface, heavy=1, seed)  surface: wood | stone | grass | snow | gravel | water | metal | carpet
  steps(a, b, interval, surface, add)  → schedules a walk (alternating L/R, small variation)
OBJECTS: knock(n), door_creak(dur), door_slam(), wood_thud(), glass_clink(), coins(n), paper(), cloth(dur), zipper(), sword_clash(), bell(f), clock_tick()
NATURE: wind(dur, strength), fire_loop(dur), rain_loop(dur, heavy), water_lap(dur), crowd(dur, mood), forest_night(dur)
MAGIC/UI: whoosh(dur, up), magic_rise(dur), chime(n), boing(), pop(), heartbeat(n, bpm), riser(dur), impact(power)
MUSIC MOODS (beside music.render_music): playful(dur, seed), magic(dur, seed), spooky(dur, seed), medieval(dur, seed), epic(dur, seed)
  — call e.g.  mix[i:i+n] += medieval(12.0) * 0.2  for a section; key(x, semitones) transposes any music bed (vary the key per episode)."""
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000
def _r(seed): return np.random.default_rng(seed)
def _t(d): return np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(d, a=0.005, dec=8.0): t = _t(d); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * dec)
def tone(f, d, dec=4.0, harm=(1, 0.5, 0.25), a=0.003):
    t = _t(d); s = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm)); return s * env(d, a, dec)
def key(x, semis):  # transpose a music bed by resampling (tempo changes by the same small ratio)
    if not semis: return x
    r = 2 ** (semis / 12); a, b = 1000, int(round(1000 * r)); y = resample_poly(x, a, b); return y[:len(x)] if len(y) >= len(x) else np.pad(y, (0, len(x) - len(y)))

# ---------- footsteps ----------
SURF = {'wood': (90, 1800, 30, 0.9, 140), 'stone': (200, 4500, 55, 0.6, 0), 'grass': (300, 6000, 22, 0.35, 0), 'snow': (500, 7000, 14, 0.5, 0), 'gravel': (600, 8000, 18, 0.7, 0),
        'water': (300, 5000, 9, 0.8, 0), 'metal': (300, 6000, 40, 0.7, 520), 'carpet': (80, 900, 35, 0.4, 0)}
def step(surface='stone', heavy=1.0, seed=1):
    lo, hi, dec, g, ring = SURF.get(surface, SURF['stone']); r = _r(seed); d = 0.25 if surface in ('snow', 'gravel', 'water', 'grass') else 0.16
    s = bp(r.standard_normal(int(d * SR)), lo, hi) * env(d, 0.002, dec) * g
    s += lp(r.standard_normal(int(d * SR)), 220) * env(d, 0.002, 40) * 1.6 * heavy          # heel thump
    if surface in ('snow', 'gravel'): s *= 1 + 0.6 * (r.random(len(s)) > 0.93)              # crunch grains
    if surface == 'water': s += bp(r.standard_normal(len(s)), 800, 3000) * env(d, 0.02, 6) * 0.5
    if ring: s += tone(ring, d, 25, (1, 0.3)) * 0.15
    return s * 0.8
def steps(a, b, interval, surface, add, gain=0.25, seed=1):
    k = 0; t = a
    while t < b: add(step(surface, 1.0 - 0.15 * (k % 2), seed + k), t + (0.012 * ((k * 7) % 3)), gain); t += interval; k += 1
# ---------- objects ----------
def knock(n=3, seed=2):
    out = np.zeros(int((0.22 * n + 0.3) * SR))
    for i in range(n): s = lp(_r(seed + i).standard_normal(int(0.12 * SR)), 900) * env(0.12, 0.001, 45) * 2.2 + tone(180, 0.12, 40, (1,)) * 0.4; j = int(i * 0.22 * SR); out[j:j + len(s)] += s
    return out
def door_creak(d=1.2, seed=3):
    t = _t(d); f = 420 + 160 * np.sin(t * 2.3) + 60 * np.sin(t * 7.1); ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.3 + np.sin(ph * 2) * 0.3; s = bp(s, 300, 3500) * (0.6 + 0.4 * np.sin(t * 31) ** 2) * np.minimum(1, t * 6) * np.minimum(1, (d - t) * 6); return s * 0.6
def door_slam(seed=4): return lp(_r(seed).standard_normal(int(0.6 * SR)), 300) * env(0.6, 0.002, 9) * 2.5 + bp(_r(seed + 1).standard_normal(int(0.6 * SR)), 1000, 4000) * env(0.6, 0.001, 30) * 0.6
def wood_thud(seed=5): return lp(_r(seed).standard_normal(int(0.3 * SR)), 500) * env(0.3, 0.001, 22) * 2.0
def glass_clink(seed=6): return sum(tone(f, 0.8, 7, (1, 0.2)) for f in (2630, 3950, 5210)) * 0.25
def coins(n=6, seed=7):
    r = _r(seed); out = np.zeros(int((0.08 * n + 0.6) * SR))
    for i in range(n): s = sum(tone(f * (0.95 + 0.1 * r.random()), 0.4, 14, (1, 0.3)) for f in (3200, 4700)) * 0.2; j = int((i * 0.07 + r.random() * 0.03) * SR); out[j:j + len(s)] += s
    return out
def paper(d=0.5, seed=8): return bp(_r(seed).standard_normal(int(d * SR)), 1500, 9000) * (0.4 + 0.6 * np.abs(np.sin(_t(d) * 23))) * env(d, 0.02, 3) * 0.4
def cloth(d=0.4, seed=9): return bp(_r(seed).standard_normal(int(d * SR)), 400, 3000) * np.sin(np.pi * _t(d) / d) * 0.3
def sword_clash(seed=10): return (sum(tone(f, 1.2, 4.5, (1, 0.4, 0.2)) for f in (1870, 2930, 4410)) * 0.25 + bp(_r(seed).standard_normal(int(1.2 * SR)), 2000, 9000) * env(1.2, 0.001, 30))
def bell(f=880, d=2.5): return tone(f, d, 1.6, (1, 0.6, 0.35, 0.2, 0.1)) * 0.4
def clock_tick(seed=11): return bp(_r(seed).standard_normal(int(0.04 * SR)), 2000, 6000) * env(0.04, 0.0005, 120) * 0.8
# ---------- nature ----------
def wind(d, strength=1.0, seed=12):
    t = _t(d); g = 0.5 + 0.5 * np.sin(t * 0.7) * np.sin(t * 0.23 + 1); n = _r(seed).standard_normal(len(t)); return (bp(n, 200, 900 + 600 * strength) * g + bp(n, 1500, 4000) * g * 0.15 * strength) * 0.5 * strength
def fire_loop(d, seed=13):
    r = _r(seed); s = lp(r.standard_normal(int(d * SR)), 600) * 0.15
    for k in range(int(d * 14)): c = bp(r.standard_normal(int(0.03 * SR)), 1500, 7000) * env(0.03, 0.0005, 90) * (0.3 + r.random() * 0.7); j = int(r.random() * (len(s) - len(c))); s[j:j + len(c)] += c
    return s * 0.7
def _water_kit(seed):
    """2026-12-05 user: rain/water "makes weird noises". Filtered noise = hiss with a metallic comb. Now built from single drops +
    bubble plinks (rook2d/shared/audio_kit.py v6, same physics as rain_synth.py). Same SR (48 kHz), same loudness as before."""
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rook2d', 'shared'))
    import audio_kit; return audio_kit, np.random.default_rng(seed)
def rain_loop(d, heavy=0.6, seed=14):
    ak, r = _water_kit(seed); m = ak.Mix(d+0.1); m.rng = r; m.rain(0, d, 1.0, inten=0.5+0.8*heavy); x = m.BED[:int(d*SR)]
    return x/(np.sqrt(np.mean(x**2))+1e-12)*0.10*heavy
def water_lap(d, seed=15):
    ak, r = _water_kit(seed); m = ak.Mix(d+0.1); m.rng = r; m.surf(0, d, 1.0, period=3.2); x = m.BED[:int(d*SR)]
    return x/(np.sqrt(np.mean(x**2))+1e-12)*0.042
def crowd(d, mood='happy', seed=16):
    r = _r(seed); t = _t(d); s = np.zeros(len(t))
    for v in range(10): f0 = 140 + r.random() * 160; ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.08 * np.sin(t * (3 + r.random() * 4) + v))) / SR; s += bp(np.sign(np.sin(ph)) * 0.2, 300, 2500) * (0.5 + 0.5 * np.sin(t * (2 + r.random() * 3) + v * 2)) ** 2
    if mood == 'cheer': s *= 1.6; s += bp(r.standard_normal(len(t)), 1000, 6000) * 0.12
    return lp(s, 3500) * 0.12
def forest_night(d, seed=17):
    r = _r(seed); s = wind(d, 0.4, seed) * 0.5
    for k in range(int(d * 3)): ch = sum(tone(4300 + r.random() * 600, 0.05, 60, (1,)) for _ in range(1)) * 0.06; j = int(r.random() * (len(s) - len(ch))); s[j:j + len(ch)] += ch   # crickets
    return s
# ---------- magic / ui ----------
def whoosh(d=0.6, up=True, seed=18): t = _t(d); n = _r(seed).standard_normal(len(t)); f = np.linspace(400, 3500, len(t)) if up else np.linspace(3500, 400, len(t)); return bp(n, 300, 5000) * np.sin(np.pi * t / d) ** 2 * 0.5 * (0.5 + 0.5 * f / 3500)
def magic_rise(d=1.5): t = _t(d); f = 600 * 2 ** (t / d * 1.5); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + 0.4 * np.sin(ph * 2.01)) * np.minimum(1, t / d * 2) * np.exp(-np.maximum(0, t - d * 0.8) * 10) * 0.15 + sum(tone(1567 * (1 + i * 0.26), d, 2, (1,)) for i in range(3)) * 0.04
def chime(n=4, base=1047):
    out = np.zeros(int((0.09 * n + 1.4) * SR))
    for i in range(n): s = tone(base * 2 ** ([0, 4, 7, 12, 16][i % 5] / 12), 1.3, 3, (1, 0.3)) * 0.12; j = int(i * 0.09 * SR); out[j:j + len(s)] += s
    return out
def boing(): t = _t(0.5); f = 180 * (1 + 2.2 * t) * (1 + 0.12 * np.sin(t * 60)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.4
def pop(): a = tone(880, 0.12, 30, (1, 0.4)) * 0.3; b = bp(_r(19).standard_normal(int(0.05 * SR)), 2000, 6000) * env(0.05, 0.001, 60) * 0.3; a[:len(b)] += b; return a
def heartbeat(n=3, bpm=70):
    per = 60 / bpm; out = np.zeros(int((per * n + 0.4) * SR)); beat = lp(_r(20).standard_normal(int(0.12 * SR)), 120) * env(0.12, 0.002, 25) * 3
    for i in range(n):
        for off, g in ((0, 1.0), (0.28, 0.7)): j = int((i * per + off) * SR); out[j:j + len(beat)] += beat * g
    return out
def riser(d=2.0, seed=21): t = _t(d); n = _r(seed).standard_normal(len(t)); return bp(n, 500, 6000) * (t / d) ** 2 * 0.35 + np.sin(2 * np.pi * np.cumsum(200 * 2 ** (t / d * 2)) / SR) * (t / d) ** 2 * 0.1
def impact(power=1.0, seed=22): return lp(_r(seed).standard_normal(int(1.5 * SR)), 140) * env(1.5, 0.002, 3.5) * 2.4 * power + bp(_r(seed + 1).standard_normal(int(1.5 * SR)), 800, 6000) * env(1.5, 0.001, 18) * 0.6 * power

# ---------- extra music moods ----------
def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def _seq(d, bpm, pattern, inst, gain, root=60, seed=1):
    out = np.zeros(int(d * SR)); beat = 60 / bpm; t = 0.0; k = 0
    while t < d:
        n = pattern[k % len(pattern)]
        if n is not None:
            s = inst(_hz(root + n)) * gain; j = int(t * SR); m = min(len(out) - j, len(s))
            if m > 0: out[j:j + m] += s[:m]
        t += beat / 2; k += 1
    return out
def _pluck(f): d = 0.6; t = _t(d); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 7)
def _bellish(f): return tone(f, 1.6, 2.5, (1, 0.25, 0.4))
def _pad(f, d):
    t = _t(d); s = sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 3)) + sum(np.sin(2 * np.pi * f * 1.003 * k * t) / k for k in (1, 2))
    return lp(s, 1400) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8) * 0.12
def playful(d, seed=1): return _seq(d, 132, [0, None, 7, None, 4, 7, None, 12, 9, None, 7, None, 4, None, 2, None], _pluck, 0.18, 67) + _seq(d, 132, [0, None, None, None, 7, None, None, None], lambda f: tone(f / 4, 0.4, 8, (1, 0.3)), 0.25, 55)
def magic(d, seed=2): return _seq(d, 96, [0, 4, 7, 11, 14, 11, 7, 4], _bellish, 0.07, 72) + _pad(_hz(60), d) + _pad(_hz(67), d) * 0.7
def spooky(d, seed=3):
    det = lambda f: tone(f, 1.4, 2.4, (1, 0.3)) * 0.6 + tone(f * 1.03, 1.4, 2.4, (1,)) * 0.4
    return _seq(d, 70, [0, None, 3, None, 6, None, 3, None, 0, None, -1, None, 3, None, None, None], det, 0.1, 72) + _pad(_hz(36), d) * 1.4
def medieval(d, seed=4): return _seq(d, 110, [0, 2, 3, 5, 7, 5, 3, 2, 0, None, 3, None, 2, None, -2, None], _pluck, 0.16, 62) + _pad(_hz(50), d) * 0.8 + _seq(d, 110, [0, None, None, None, None, None, None, None], lambda f: tone(f / 2, 0.9, 3, (1, 0.5)), 0.2, 50)
def epic(d, seed=5):
    drum = lambda f: lp(_r(seed).standard_normal(int(0.6 * SR)), 160) * env(0.6, 0.002, 6) * 2
    return _seq(d, 88, [0, None, 0, 0, None, 0, None, None], drum, 0.35, 40) + _pad(_hz(48), d) * 1.6 + _pad(_hz(55), d) * 1.2 + _seq(d, 88, [12, None, None, None, 14, None, 15, None, 14, None, None, None, 10, None, None, None], _bellish, 0.05, 60)

# ---------- variation (herk-edit-kit playbook, MIT): repeated sounds must not sound like a loop ----------
def variant(sig, i, pitch=0.04, gain_db=1.5):
    """Return copy i of a repeated SFX (clicks, steps, taps): pitch ±4 % and gain ±1.5 dB, deterministic per i."""
    r = np.random.default_rng(1000 + i); p = 1 + (r.random() * 2 - 1) * pitch; g = 10 ** ((r.random() * 2 - 1) * gain_db / 20)
    a, b = 1000, int(round(1000 * p)); return resample_poly(sig, a, b) * g


# ---------- horror-comedy bed (skill: music-library): sneaky pizzicato walk + music box, minor key ----------
def spooky_comedy(d, seed=6):
    """Tiptoe pizzicato bass + plinky music box: scary but silly. For horror stories with humor."""
    bass = _seq(d, 104, [0, None, 7, None, 3, None, 7, None, 0, None, 8, None, 7, None, 3, None], _pluck, 0.16, 45, seed)
    box = _seq(d, 104, [12, None, None, 15, None, 14, None, None, 12, None, 11, None, 12, None, None, None], _bellish, 0.05, 72, seed + 1)
    return bass + box


# ---------- phonk-style bed (mog1, 2026-12-01): the "mogging edit" sound, built from scratch (no samples, no songs) ----------
def _cowbell(f):
    """Short metallic cowbell-ish lead (two detuned square-ish partials, fast decay) — the signature phonk melody colour."""
    d = 0.32; t = _t(d); sq = lambda x: np.tanh(4 * np.sin(x))
    return bp(sq(2 * np.pi * f * t) + 0.7 * sq(2 * np.pi * f * 1.48 * t), 500, 4200) * np.exp(-t * 11) * 0.5
def _808(f, d=0.5):
    """Distorted 808 with a downward pitch glide."""
    t = _t(d); ph = 2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 30))) / SR
    return np.tanh(2.2 * np.sin(ph)) * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
def phonk(d, bpm=128, root=49, seed=7, intensity=1.0):
    """Drift-phonk bed: cowbell riff (minor), sliding distorted 808, clap on 2+4, rattling hats. intensity 0..1 adds hats/clap
    (use a low value under narration, 1.0 for the stare-down). Mix it ≥ 11 dB under the voice (finish_mix does that)."""
    riff = [12, None, 12, 15, None, 12, 10, None, 12, None, 12, 15, None, 17, 15, None]
    out = _seq(d, bpm, riff, _cowbell, 0.32, root + 24, seed)
    out += _seq(d, bpm, [0, None, None, None, None, None, 0, None, -2, None, None, None, 3, None, None, None], lambda f: _808(f), 0.42, root - 12, seed)
    if intensity > 0.3:
        clap = lambda f: bp(_r(seed).standard_normal(int(0.18 * SR)), 900, 5000) * env(0.18, 0.002, 18)
        out += _seq(d, bpm, [None, None, None, None, 0, None, None, None] * 2, clap, 0.22 * intensity, 60, seed)
        hat = lambda f: hp(_r(seed + 3).standard_normal(int(0.05 * SR)), 7000) * env(0.05, 0.001, 60)
        out += _seq(d, bpm * 2, [0, 0, 0, None, 0, 0, 0, 0], hat, 0.10 * intensity, 60, seed)
    return out


# ---------- real tracks from video-studio/music/ (user downloads, free licence; see music/LIZENZEN.md) ----------
# 2026-12-01: the user said the code-made "phonk" was not phonk → genre music comes from real tracks.
_TRACKS = {}
def music_track(name, d, offset=0.0, loop=True, fade=0.4):
    """Return d seconds (48 kHz mono) of music/<name>.mp3 starting at `offset` s in the track; loops with a 1 s crossfade if too short.
    Typical use in make_audio.py:  ph = music_track('pixabay_sub_clair_phonk_606923', D)  then  mix += ph * region(a, b) * 0.3"""
    import os, subprocess
    if name not in _TRACKS:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'music', name + ('' if name.endswith('.mp3') else '.mp3'))
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).astype(np.float64); _TRACKS[name] = x / (np.abs(x).max() + 1e-9) * 0.9
    x = _TRACKS[name]; n = int(d * SR); i0 = int(offset * SR) % len(x); cf = int(1.0 * SR)
    out = x[i0:i0 + n].copy()
    while loop and len(out) < n:   # append the track again with a 1 s equal-power crossfade
        k = min(cf, len(out)); r = np.linspace(0, 1, k); out[-k:] = out[-k:] * np.sqrt(1 - r) + x[:k] * np.sqrt(r); out = np.concatenate([out, x[k:]])
    out = np.pad(out[:n], (0, max(0, n - len(out)))); f = int(fade * SR); out[:f] *= np.linspace(0, 1, f); return out
