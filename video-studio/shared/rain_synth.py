#!/usr/bin/env python3
"""rain_synth.py — physically based RAIN SOUND for sleep videos (skill real-rain, 2026-12-04).
User: the old rain "sounded overdone / artificial" (filtered noise body). Research (NASA rain acoustics, Minnaert bubbles, field-recording notes):
  * rain is not smooth noise but THOUSANDS of single drops → a grainy texture (Poisson impulses × tiny click kernels), never plain filtered noise
  * every drop on water = impact click + a short bubble tone ("plink", damped sine whose pitch rises slightly; small bubble = high pitch)
  * heard from inside, behind glass: mid/high taps rounded and damped (low-pass ~5–6 kHz), a few clear ticks on the window, distant wash
  * intensity breathes with gusts (slow 20–60 s swells) — never perfectly steady
Layers (all random-but-seeded, then the end is cross-faded into the start → loop-safe):
  wash    dense far rain on roof/forest: 2–4k micro-impacts/s convolved with short noise grains, warm (LP 5.5k), slightly muffled
  window  40–90 taps/s on the glass: 1–3 ms damped tick 2.5–6 kHz + click, rounded by the glazing, random pan
  puddle  8–18 bubble plinks/s outside: Minnaert chirp 1.2–4 kHz rising 10–20 %, decay 4–14 ms, muffled
  drips   eave/gutter drips 0.6–1.6/s: lower plink 500–1100 Hz, 25–45 ms, louder, irregular
  room    short cabin reverb (0.35 s exponential noise IR) mixed low
Usage: python3 shared/rain_synth.py out.wav --len 120 [--intensity 1.0] [--window 1.0] [--puddle 0.6] [--drips 0.5] [--seed 7]
"""
import argparse, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, fftconvolve

SR = 44100
def lp(x, f, o=4): return sosfiltfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfiltfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfiltfilt(butter(o, [a, b], 'bandpass', fs=SR, output='sos'), x)

def gust_env(n, r, depth=0.35):                      # slow swells: sum of a few very slow sines with random phases
    t = np.arange(n) / SR; e = np.ones(n)
    for per in (23, 41, 67): e += depth / 3 * np.sin(2 * np.pi * t / per + r.uniform(0, 6.28))
    return np.clip(e, 0.4, 1.6)

def poisson_train(n, rate_env, r, amp_sigma=0.8):    # impulses with lognormal amplitudes, density follows rate_env (events/s)
    p = np.clip(rate_env / SR, 0, 1); hits = r.random(n) < p
    x = np.zeros(n); x[hits] = r.lognormal(0, amp_sigma, hits.sum()) * r.choice([-1, 1], hits.sum()); return x

def wash(n, r, inten, env):
    out = np.zeros(n)
    for k, (lo, hi, L) in enumerate([(700, 3500, 0.004), (1500, 6000, 0.002), (300, 1500, 0.006)]):   # three grain sizes
        kern = bp(r.standard_normal(int(L * SR) + 64), lo, hi) * np.exp(-np.linspace(0, 7, int(L * SR) + 64))
        train = poisson_train(n, env * inten * [1400, 1800, 600][k], r, 0.7)
        out += fftconvolve(train, kern, mode='same') * [1.0, 0.7, 0.9][k]
    return lp(hp(out, 120), 5500)

def tick(r, f, dur):                                   # glass tap: damped sine + tiny click
    m = int(dur * SR); t = np.arange(m) / SR; s = np.sin(2 * np.pi * f * t + r.uniform(0, 6.28)) * np.exp(-t / (dur / 5))
    s[:24] += r.standard_normal(24) * np.linspace(1, 0, 24) * 0.8; return s

def plink(r, f0, tau, rise):                           # Minnaert bubble: damped sine, pitch rising during the decay
    m = int(tau * 6 * SR); t = np.arange(m) / SR; f = f0 * (1 + rise * t / (tau * 6)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / tau) * np.minimum(1, t * SR / 20)

def scatter(n, r, rate_env, make, pan_spread=0.8):    # place single events (stereo, random pan)
    L = np.zeros(n); R = np.zeros(n); i = 0
    while True:
        i += int(r.exponential(SR / max(1e-3, rate_env[min(i, n - 1)])));
        if i >= n: break
        s = make() * r.lognormal(0, 0.55); pan = np.clip(0.5 + r.normal(0, pan_spread / 2.5), 0, 1); e = min(n, i + len(s))
        L[i:e] += s[:e - i] * np.cos(pan * np.pi / 2); R[i:e] += s[:e - i] * np.sin(pan * np.pi / 2)
    return L, R

def main():
    a = argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('--len', type=float, default=120)
    for k, d in (('intensity', 1.0), ('window', 1.0), ('puddle', 0.6), ('drips', 0.5)): a.add_argument('--' + k, type=float, default=d)
    a.add_argument('--seed', type=int, default=7); o = a.parse_args()
    r = np.random.default_rng(o.seed); XF = 6 * SR; n = int(o.len * SR) + XF; env = gust_env(n, r)
    w1 = wash(n, r, o.intensity, env); w2 = wash(n, np.random.default_rng(o.seed + 50), o.intensity, env)              # decorrelated L/R wash
    tl, tr = scatter(n, r, env * 65 * o.intensity, lambda: tick(r, r.uniform(2500, 6000), r.uniform(0.0012, 0.003)))
    tl, tr = lp(tl, 6000), lp(tr, 6000)                                                                                 # rounded by the glazing
    pl, pr = scatter(n, r, env * 13, lambda: plink(r, r.uniform(1200, 4000), r.uniform(0.004, 0.014), r.uniform(0.1, 0.2)))
    pl, pr = lp(pl, 3200), lp(pr, 3200)                                                                                 # outside, muffled by walls
    dl, dr = scatter(n, r, np.full(n, 1.0), lambda: plink(r, r.uniform(500, 1100), r.uniform(0.025, 0.045), r.uniform(0.05, 0.12)), 0.4)
    def norm(x): return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)
    L = norm(w1) * 1.0 + norm(tl) * 0.33 * o.window + norm(pl) * 0.18 * o.puddle + norm(dl) * 0.22 * o.drips
    R = norm(w2) * 1.0 + norm(tr) * 0.33 * o.window + norm(pr) * 0.18 * o.puddle + norm(dr) * 0.22 * o.drips
    ir_n = int(0.35 * SR); ir = r.standard_normal(ir_n) * np.exp(-np.linspace(0, 8, ir_n)); ir = lp(ir, 4000); ir /= np.sqrt(np.sum(ir ** 2))
    L = L + 0.25 * fftconvolve(L, ir, mode='full')[:n]; R = R + 0.25 * fftconvolve(R, ir[::-1] * 0 + np.roll(ir, 37), mode='full')[:n]   # small cabin room
    f = np.sin(np.linspace(0, np.pi / 2, XF))
    def loop(x): b = x[:n - XF].copy(); b[:XF] = b[:XF] * f + x[n - XF:] * f[::-1]; return b
    L, R = loop(L), loop(R); peak = max(np.max(np.abs(L)), np.max(np.abs(R))); st = np.stack([L, R], 1) / peak * 0.6
    sf.write(o.out, st.astype(np.float32), SR); print('wrote', o.out, f'{len(L) / SR:.0f} s loop-safe rain')

if __name__ == '__main__': main()
