"""sesame1 soundtrack: stone door rumbles + a slam, sparkles on the magic words, stolen bells, footsteps, cart, crowd cheer, crickets at night."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
SR = 48000
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
rng = np.random.default_rng(5); vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
def tone(f, L, decay, harm=(1, 0.3, 0.1)):
    tt = np.arange(int(L * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm)) * np.exp(-tt * decay) * np.clip(tt / 0.003, 0, 1)
def noise(L, lo, hi, dec): x = bp(rng.standard_normal(int(L * SR)), lo, hi); return x * np.exp(-np.arange(len(x)) / SR * dec)
def pop(at): add(tone(880, 0.12, 30, (1, 0.4)), at, 0.06); add(noise(0.05, 2000, 6000, 60), at, 0.05)
def sparkle(at): [add(tone(f, 1.2, 3, (1, 0.3)), at + i * 0.07, 0.045) for i, f in enumerate([1047, 1319, 1568, 2093])]
def crackle(a, b, g=1.0):
    k = a
    while k < b: add(noise(0.03, 1500, 7000, 120), k, (0.05 + 0.08 * rng.random()) * g); k += 0.04 + rng.random() * 0.22
    L = int((b - a) * SR); add(lp(rng.standard_normal(L), 300) * 0.25, a, 0.05 * g)
def birds(a, b):
    k = a + 0.3
    while k < b - 0.4: add(tone(2600 + rng.random() * 1500, 0.08, 35, (1,)), k, 0.012); add(tone(2400 + rng.random() * 1300, 0.07, 35, (1,)), k + 0.09, 0.009); k += 1.3 + rng.random() * 1.6
def crickets(a, b):
    k = a
    while k < b: add(tone(4400, 0.05, 40, (1,)) * np.sin(np.linspace(0, np.pi, int(0.05 * SR))), k, 0.012); k += 0.09 + (0.3 if rng.random() < 0.2 else 0)
def owl(at): add(tone(392, 0.35, 5, (1, 0.2)), at, 0.06); add(tone(370, 0.5, 4, (1, 0.2)), at + 0.45, 0.06)
def step(at, g=1.0): add(lp(rng.standard_normal(int(0.08 * SR)), 900) * np.exp(-np.arange(int(0.08 * SR)) / SR * 50), at, 0.18 * g); add(noise(0.05, 2000, 5000, 60), at, 0.03 * g)
cues = [(0, "mystery"), (S[2]["start"], "tension"), (S[3]["start"], "mystery"), (S[4]["start"], "warm"), (vs("open2") - 0.6, "dread"),
        (S[6]["start"], "tension"), (S[7]["start"], "hope"), (S[8]["start"], "warm"), (S[9]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.2
def rumble(at, dur=1.4, g=0.35):  # stone door grinding open/shut
    L = int(dur * SR); tt = np.arange(L) / SR; add(lp(rng.standard_normal(L), 220) * (0.6 + 0.4 * np.sin(tt * 37)) * np.minimum(1, tt * 4) * np.minimum(1, (dur - tt) * 4) * 2, at, g)
rumble(0.8, 1.6); rumble(vs("open1") + 0.8, 1.0); rumble(vs("open2") + 0.6, 0.9); rumble(vs("open3") + 0.3, 0.7)
slam = vs("shut") + 1.4; rumble(slam, 0.3, 0.4); add(lp(rng.standard_normal(int(1.0 * SR)), 130) * np.exp(-np.arange(int(1.0 * SR)) / SR * 4) * 2.4, slam + 0.3, 0.4)
for k in (0.9, vs("open1") + 1.0, vs("open2") + 0.7, vs("open3") + 0.4): sparkle(k)
for k in (vs("inside") + 0.6, vs("inside") + 1.4): add(tone(1320, 1.0, 4, (1, 0.5)), k, 0.05)   # a stolen bell rings
for k in np.arange(S[2]["start"], S[2]["start"] + 2.6, 0.4): step(k, 0.8)
for k in np.arange(S[7]["start"], S[7]["end"], 0.32): step(k, 0.6); add(noise(0.08, 200, 900, 20), k + 0.1, 0.04)  # cart rolling
cheer_at = S[8]["start"]; add(noise(1.6, 400, 3000, 1.2), cheer_at + 0.2, 0.12)                    # crowd cheer
birds(S[4]["start"], vs("open2") - 0.6); birds(S[7]["start"], S[8]["start"] + 1.7); birds(S[9]["start"], S[9]["end"]); crickets(vs("open2") - 0.6, S[5]["start"])
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
