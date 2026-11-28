"""Smile Tax soundtrack: score per beat, cash-register cha-chings, coin clinks, meter-up sparkles, whooshes, stamp hits, street + kitchen ambience."""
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
cues = [(0, "mystery"), (S[2]["start"], "warm"), (vs("tin") - 0.1, "sad"), (S[4]["start"], "tension"), (S[5]["start"], "sad"),
        (S[6]["start"], "mystery"), (vs("inside"), "otherworld"), (S[7]["start"], "sad"), (S[8]["start"], "warm"),
        (vs("up") - 0.2, "hope"), (S[10]["start"], "hope"), (S[11]["start"], "warm"), (vs("paying") - 0.1, "mystery"), (S[12]["start"], "hope"), (S[12]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.26
# ambience: street (outside scenes) and kitchen room tone
outside = [(0, S[2]["end"]), (S[3]["start"], vs("never") - 0.05), (S[4]["start"], S[4]["end"]), (S[10]["start"], vs("free") - 0.05), (S[11]["start"], S[12]["end"])]
for a, b in outside:
    i0, i1 = int(a * SR), int(b * SR); L = i1 - i0; ramp = np.clip(np.minimum(np.arange(L), np.arange(L)[::-1]) / (0.3 * SR), 0, 1)
    mix[i0:i1] += lp(rng.standard_normal(L), 300) * ramp * 0.03
    k = a + 0.5
    while k < b - 0.4: add(tone(2400 + rng.random() * 1600, 0.09, 35, (1,)), k, 0.012); add(tone(2200 + rng.random() * 1400, 0.08, 35, (1,)), k + 0.1, 0.01); k += 1.8 + rng.random() * 2.2
i0, i1 = int(vs("never") * SR), int(S[10]["start"] * SR); mix[i0:i1] += lp(rng.standard_normal(i1 - i0), 200) * 0.02
# hook: smile -> cha-ching, coin flies off
chaching(vs("hook") + 1.9)
# Sterling taunt whoosh, speed lines
whoosh(vs("tinboy") + 1.4, 0.5)
# jar slides out, glint, $365 stamp
add(bp(rng.standard_normal(int(0.9 * SR)), 600, 3000) * np.hanning(int(0.9 * SR)), vs("sink") + 0.5, 0.05)
for i in range(6): clink(vs("sink") + 0.6 + i * 0.13, 0.5)
for i in range(10): add(tone(1400 + i * 120, 0.5, 6, (1, 0.3)), vs("inside") + 0.4 + i * 0.06, 0.025)
hit(vs("inside") + 2.0)
# flashback: one coin into the jar each loop
k = S[7]["start"] + 0.72 * 1.6
while k < vs("saved") - 0.1: clink(k, 1.2); k += 1.6
# mom's smiles: each one costs a dollar
add(tone(1047, 1.4, 2, (1, 0.3)), S[8]["start"] + 0.2, 0.04); add(tone(1319, 1.4, 2, (1, 0.3)), S[8]["start"] + 0.35, 0.03)
for i in range(3): chaching(vs("again") + 0.6 + 0.7 * i, 0.6)
# Pip's meter goes UP
whoosh(vs("up") + 0.2, 0.6, 1.3)
for i in range(4): sparkle_up(vs("up") + 0.4 + i * 0.35, i)
hit(vs("free") + 0.9)
for i in range(4): sparkle_up(vs("sunset") + 1.2 + i * 0.4, i % 3)
for i in range(5): chaching(vs("paying") + 0.4 + i * 0.5, 0.35)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
