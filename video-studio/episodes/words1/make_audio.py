"""Quietmoor soundtrack: quiet town ambience, word-counter ticks, finger taps, rain + thunder, footsteps, clock bell."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
SR = 48000
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
rng = np.random.default_rng(7); vs = lambda k: VO[k]["start"]
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
def tone(f, L, decay, harm=(1, 0.3, 0.1)):
    tt = np.arange(int(L * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm)) * np.exp(-tt * decay) * np.clip(tt / 0.003, 0, 1)
def noise(L, lo, hi, dec): x = bp(rng.standard_normal(int(L * SR)), lo, hi); return x * np.exp(-np.arange(len(x)) / SR * dec)
def chaching(at, g=1.0):
    add(noise(0.06, 2000, 8000, 60), at, 0.25 * g); add(noise(0.05, 1500, 6000, 70), at + 0.09, 0.2 * g)
    add(tone(2093, 0.9, 5, (1, 0.4, 0.2)), at + 0.16, 0.12 * g); add(tone(2637, 0.9, 5, (1, 0.4)), at + 0.18, 0.1 * g)
def clink(at, g=1.0): add(tone(3150 + rng.random() * 300, 0.25, 22, (1, 0.5, 0.2)), at, 0.08 * g); add(tone(4300, 0.15, 30, (1,)), at + 0.03, 0.05 * g)
def sparkle_up(at, step): add(tone(784 * 2 ** (step * 4 / 12), 0.5, 8, (1, 0.3)), at, 0.09); add(tone(1568 * 2 ** (step * 4 / 12), 0.4, 10, (1,)), at + 0.04, 0.05)
def whoosh(at, L=0.5, g=1.0): x = bp(rng.standard_normal(int(L * SR)), 400, 3000); add(x * np.sin(np.linspace(0, np.pi, len(x))) ** 2, at, 0.12 * g)
def hit(at): add(lp(rng.standard_normal(int(0.5 * SR)), 120) * np.exp(-np.arange(int(0.5 * SR)) / SR * 8) * 3, at, 0.35); add(noise(0.2, 800, 5000, 25), at, 0.15); add(tone(98, 0.8, 5, (1, 0.5)), at, 0.25)
def tick(at, g=1.0, f=2600): add(tone(f, 0.04, 90, (1,)), at, 0.05 * g)
def tap(at, g=1.0): add(lp(rng.standard_normal(int(0.06 * SR)), 1800) * np.exp(-np.arange(int(0.06 * SR)) / SR * 70), at, 0.5 * g); add(tone(420, 0.08, 50, (1, 0.4)), at, 0.12 * g)
def bark(at): x = bp(rng.standard_normal(int(0.16 * SR)), 300, 1400) * np.exp(-np.arange(int(0.16 * SR)) / SR * 18); add(x + tone(380, 0.16, 16, (1, 0.6, 0.3)) * 0.4, at, 0.22)
def thunder(at, L=2.6): x = lp(rng.standard_normal(int(L * SR)), 160) * 4; e = np.exp(-np.arange(len(x)) / SR * 1.4) * np.clip(np.arange(len(x)) / (0.05 * SR), 0, 1); add(x * e, at, 0.3)
def bell(at): add(tone(392, 3.5, 1.2, (1, 0.6, 0.35, 0.2, 0.1)), at, 0.08); add(tone(784 * 1.01, 2.5, 1.8, (1, 0.3)), at, 0.03)
ve = lambda k: VO[k]["start"] + VO[k]["dur"]
cues = [(0, "mystery"), (S[2]["start"], "warm"), (S[4]["start"], "tension"), (vs("smiled") - 0.1, "warm"), (S[6]["start"], "sad"),
        (S[7]["start"], "mystery"), (vs("addup") + 0.2, "hope"), (S[8]["start"], "action"), (S[9]["start"], "warm"), (vs("allnight") - 0.1, "hope"),
        (S[10]["start"], "sad"), (vs("proud") - 0.2, "silence"), (ve("proud") + 0.3, "hope"), (S[11]["start"], "warm"), (S[11]["end"] - 0.8, "silence")]
ve = lambda k: VO[k]["start"] + VO[k]["dur"]
cues = [(c[0], c[1]) for c in cues]
mix += render_music(cues, D) * 0.25
# town ambience (day scenes) — quiet: soft air + birds; night rain
day = [(0, S[4]["end"]), (S[11]["start"], S[11]["end"])]
for a, b in day:
    i0, i1 = int(a * SR), int(b * SR); L = i1 - i0; ramp = np.clip(np.minimum(np.arange(L), np.arange(L)[::-1]) / (0.3 * SR), 0, 1)
    mix[i0:i1] += lp(rng.standard_normal(L), 400) * ramp * 0.025
    k = a + 0.4
    while k < b - 0.4: add(tone(2600 + rng.random() * 1500, 0.08, 35, (1,)), k, 0.014); add(tone(2400 + rng.random() * 1300, 0.07, 35, (1,)), k + 0.09, 0.011); k += 1.3 + rng.random() * 1.8
i0, i1 = int(S[6]["start"] * SR), int(S[9]["start"] * SR); L = i1 - i0; mix[i0:i1] += hp(rng.standard_normal(L), 1200) * 0.035 * np.clip(np.arange(L) / (0.5 * SR), 0, 1)
i0, i1 = int(S[9]["start"] * SR), int(S[10]["start"] * SR); mix[i0:i1] += hp(rng.standard_normal(i1 - i0), 1500) * 0.012
# hook: the market lady's counter racing down, then a "boop" at zero
k = 0.05
while k < 3.25: tick(k, 1.0, 2400 + 600 * (k / 3.25)); k += max(0.04, 0.16 - k * 0.04)
add(tone(220, 0.35, 8, (1, 0.5)), 3.3, 0.18)
for i in range(3): bark(vs("dogs") + 0.35 + i * 0.32)
for i in range(7): tick(vs("rex") + 0.3 * (i + 1), 0.8, 2000)
taps = [vs("tap") + 1.4, vs("tap") + 2.6, vs("tap") + 2.85, vs("three") + 0.3, vs("three") + 0.55, vs("three") + 0.8, vs("oldway") + 1.9, vs("oldway") + 2.15, vs("oldway") + 2.4]
for x in taps: tap(x)
thunder(vs("doctor") + 2.2); thunder(S[8]["start"] + 3.4, 3.0)
add(bp(rng.standard_normal(int(0.5 * SR)), 300, 3000) * np.hanning(int(0.5 * SR)), vs("secret") + 0.4, 0.05)
for i in range(16): tick(vs("addup") + 0.2 + i * 0.1, 0.8, 1800 + i * 120)
for i in range(10): add(tone(900 + i * 140, 0.5, 6, (1, 0.3)), vs("addup") + 0.2 + i * 0.16, 0.03)
add(lp(rng.standard_normal(int(0.5 * SR)), 120) * np.exp(-np.arange(int(0.5 * SR)) / SR * 8) * 3, vs("addup") + 1.8, 0.3)
k = S[8]["start"] + 0.1
while k < S[8]["end"]: add(bp(rng.standard_normal(int(0.09 * SR)), 300, 2500) * np.exp(-np.arange(int(0.09 * SR)) / SR * 40), k, 0.12); k += 0.31
add(lp(rng.standard_normal(int(0.3 * SR)), 900) * np.exp(-np.arange(int(0.3 * SR)) / SR * 14), S[9]["start"] + 0.1, 0.35)
for i in range(3): bell(S[11]["start"] + 0.2 + i * 1.3)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
