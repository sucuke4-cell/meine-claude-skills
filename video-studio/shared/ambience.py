#!/usr/bin/env python3
"""ambience.py — loop-safe ambience beds for sleep videos (skill sleep-loop-studio, 2026-12-02). Free, offline, no licence questions.
Ambience (rain, fire, wind, cafe murmur) is texture, not genre music, so code is fine here. MUSIC (piano, jazz) = real free tracks
from video-studio/music/ (user rule 2026-12-01), never code-made "piano".

Usage:  python3 shared/ambience.py out.wav --len 120 --rain 1.0 --fire 0.5 --wind 0.2 [--glass] [--seed 3]
REAL recordings (preferred — user feedback 2026-12-02: code rain "not realistic"):
        python3 shared/ambience.py out.wav --real music/sfx_rain.mp3:1.0 music/sfx_fire.mp3:0.5 [--len 0 = length of the longest file]
        → each recording is looped/cut to the same length, mixed with its gain, and made loop-safe (4 s crossfade end→start).
The file loops seamlessly: the last 4 s are cross-faded into the start, so `ffmpeg -stream_loop` can repeat it for hours.
"""
import argparse, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR = 44100
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)

def rain(n, r, glass=False):
    bed = lp(hp(r.standard_normal(n), 400), 9000) * 0.25       # steady hiss
    bed *= 1 + 0.15 * np.sin(np.linspace(0, 2 * np.pi * 3, n))                                     # slow swell (3 per loop → seamless)
    drops = np.zeros(n); k = int(n / SR * (60 if glass else 140))
    for i in r.integers(0, n - 2000, k):                                                           # single drops: short bright ticks
        L = int(r.uniform(200, 900)); e = np.exp(-np.linspace(0, 8, L)) * r.uniform(0.2, 1)
        drops[i:i + L] += e * r.standard_normal(L)
    drops = bp(drops, 1500 if glass else 800, 7000)
    return bed + drops * (0.9 if glass else 0.5)

def fire(n, r):
    roar = lp(r.standard_normal(n), 300) * 0.5 * (1 + 0.3 * np.sin(np.linspace(0, 2 * np.pi * 5, n)))
    cr = np.zeros(n)
    for i in r.integers(0, n - 4000, int(n / SR * 9)):                                             # crackles + pops
        L = int(r.uniform(80, 600)); cr[i:i + L] += r.standard_normal(L) * np.exp(-np.linspace(0, 6, L)) * r.uniform(0.3, 1.5)
    return roar + hp(cr, 1200) * 0.8

def wind(n, r):
    w = bp(r.standard_normal(n), 150, 900); env = 0.6 + 0.4 * np.sin(np.linspace(0, 2 * np.pi * 2, n) + 1)
    return w * env * 0.6

def main():
    a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--len', type=float, default=120)
    for k in ('rain', 'fire', 'wind'): a.add_argument('--' + k, type=float, default=0)
    a.add_argument('--real', nargs='*', default=[], help='file:gain real recordings (mp3/wav) instead of code ambience')
    a.add_argument('--glass', action='store_true', help='rain heard through a window (fewer, brighter drops)'); a.add_argument('--seed', type=int, default=3)
    o = a.parse_args(); r = np.random.default_rng(o.seed); XF = 4 * SR; n = int(o.len * SR) + XF if o.len > 0 else 0
    if o.real:
        import subprocess
        def load(f):
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
            return np.frombuffer(raw, np.float32).astype(np.float64)
        srcs = [(load(x.rsplit(':', 1)[0]), float(x.rsplit(':', 1)[1]) if ':' in x else 1.0) for x in o.real]
        if o.len <= 0: n = max(len(a_) for a_, _ in srcs)
        mix = np.zeros(n)
        for a_, g in srcs:
            a_ = a_ / (np.sqrt(np.mean(a_ ** 2)) + 1e-9) * 0.1                                          # same loudness per layer, then gain
            mix += g * np.tile(a_, int(np.ceil(n / len(a_))))[:n]
    else:
        mix = np.zeros(n)
    if o.rain and not o.real: mix += o.rain * rain(n, r, o.glass)
    if o.fire and not o.real: mix += o.fire * fire(n, r)
    if o.wind and not o.real: mix += o.wind * wind(n, r)
    # seamless: fade the extra tail into the head (equal-power), then cut the tail off
    f = np.sin(np.linspace(0, np.pi / 2, XF)); body = mix[:n - XF].copy(); body[:XF] = body[:XF] * f + mix[n - XF:] * f[::-1]
    body = body if o.real else lp(body, 12000, 1)                                                                       # soft top: sleep audio must not hiss
    body = body / (np.max(np.abs(body)) + 1e-9) * 0.5
    sf.write(o.out, np.stack([body, np.roll(body, 331)], 1).astype(np.float32), SR)                 # tiny offset → stereo width
    print('wrote', o.out, f'{len(body) / SR:.0f} s loop-safe')

if __name__ == '__main__': main()
