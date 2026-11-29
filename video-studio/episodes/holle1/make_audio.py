"""holle1 soundtrack: falling whoosh, oven crackle, loaf pops, cloud shake + sparkle, gold coins tinkling, tar splats, birds in the sky meadow."""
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
cues = [(0, "mystery"), (S[2]["start"], "tension"), (S[3]["start"], "warm"), (S[4]["start"], "warm"), (vs("snowed"), "hope"), (S[5]["start"], "hope"),
        (S[6]["start"], "mystery"), (S[7]["start"], "dread"), (S[8]["start"], "warm"), (S[9]["start"], "warm"), (S[9]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.2
fallT = vs("fell") + 1.8; L = int(1.2 * SR); tt = np.arange(L) / SR; add(np.sin(2 * np.pi * np.cumsum(900 - tt * 600) / SR) * np.exp(-tt * 1.5) * 0.5 + noise(1.2, 300, 3000, 1.5) * 0.6, fallT - 0.2, 0.18)   # falling whoosh
add(lp(rng.standard_normal(int(0.4 * SR)), 300) * 1.5, vs("fell") + 0.8, 0.15)   # bucket splash/clonk
L = int((vs("loaves") - vs("burning") + 0.4) * SR); add(noise(L / SR, 1500, 6000, 0) * 0.5, vs("burning") - 0.2, 0.06)   # oven crackle hiss
for i in range(4): pop(vs("loaves") + 0.1 + i * 0.3)
sh = vs("snowed") - 0.2; add(noise(0.6, 500, 4000, 4), sh, 0.12); sparkle(sh + 0.5)
for k in np.arange(vs("gold") + 1.4, S[6]["start"], 0.09): add(tone(1800 + (k * 997 % 1) * 1500, 0.15, 25, (1, 0.3)), k, 0.018)   # gold coins tinkling
tar0 = vs("tar") + 0.6
for k in np.arange(tar0, vs("ew") + 0.6, 0.11): add(lp(rng.standard_normal(int(0.08 * SR)), 250) * np.exp(-np.arange(int(0.08 * SR)) / SR * 40) * 2, k, 0.12)   # tar splats
add(noise(0.4, 300, 2000, 6), vs("tess") + 0.3, 0.12)                                                 # Tess jumps in
for k in np.arange(vs("tess") + 1.0, vs("notmy") - 0.3, 0.42): step(k, 0.7)
birds(S[3]["start"], S[5]["start"]); birds(S[8]["start"], S[9]["start"]); sparkle(vs("gold") + 1.4); sparkle(S[1]["start"] + 1.7)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
