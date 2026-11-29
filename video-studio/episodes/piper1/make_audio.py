"""piper1 soundtrack: flute tune (silence where music is banned), drums + tambourines in the cavern and parade, the town singing."""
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
def flute(f, L, at, g=1.0):
    tt = np.arange(int(L * SR)) / SR; vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt) * np.clip(tt / 0.3, 0, 1)
    x = np.sin(2 * np.pi * f * np.cumsum(vib) / SR) + 0.15 * np.sin(4 * np.pi * f * np.cumsum(vib) / SR) + 0.02 * rng.standard_normal(len(tt))
    add(x * np.clip(tt / 0.05, 0, 1) * np.clip((L - tt) / 0.08, 0, 1), at, 0.06 * g)
TUNE = [(659, .4), (784, .4), (880, .8), (784, .4), (659, .4), (587, .8), (523, .4), (587, .4), (659, .4), (784, .4), (659, 1.2)]
def tune(a, b, g=1.0, rate=1.0):
    k = a; i = 0
    while k < b: f, L = TUNE[i % len(TUNE)]; L /= rate; flute(f, min(L, b - k), k, g); k += L; i += 1
def drum(at, g=1.0): add(lp(rng.standard_normal(int(0.25 * SR)), 200) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14) * 2, at, 0.22 * g); add(tone(90, 0.3, 10, (1,)), at, 0.15 * g)
def jangle(at, g=1.0): add(noise(0.15, 4000, 9000, 20), at, 0.06 * g)
def choir(a, b, g=1.0):
    L = int((b - a) * SR); tt = np.arange(L) / SR; x = sum(np.sin(2 * np.pi * f * tt) * (1 + 0.3 * np.sin(2 * np.pi * 0.7 * tt + f)) for f in (262, 330, 392, 523)) / 4
    add(bp(x + 0.05 * rng.standard_normal(L), 200, 3000) * np.clip(tt / 0.6, 0, 1) * np.clip((b - a - tt) / 0.6, 0, 1), a, 0.08 * g)
cues = [(0, "mystery"), (S[2]["start"], "sad"), (S[3]["start"], "tension"), (S[4]["start"], "silence"), (S[5]["start"], "mystery"), (vs("feels"), "tension"),
        (S[6]["start"], "dread"), (S[7]["start"], "silence"), (S[9]["start"], "silence"), (S[10]["start"], "warm"), (S[10]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.18
tune(S[2]["start"], S[3]["start"], 0.7); tune(S[4]["start"], S[5]["start"] + 0.5, 1.0); tune(vs("feels") + 1.6, S[6]["start"], 0.5)
tune(S[7]["start"], S[9]["start"], 1.0, 1.3); tune(S[9]["start"], S[10]["end"] - 0.6, 1.1, 1.3)
for k in np.arange(S[7]["start"], S[9]["start"], 0.46): drum(k, 0.8); jangle(k + 0.23, 0.8)
for k in np.arange(S[9]["start"], S[10]["end"] - 0.6, 0.46): drum(k, 1.0); jangle(k + 0.23)
choir(vs("sang") - 0.2, S[10]["end"] - 0.6, 1.0)
crickets(0, S[2]["start"]); crickets(S[3]["start"], S[7]["start"]); owl(vs("tonight") + 2.4); birds(S[9]["start"], S[10]["end"])
for k in np.arange(vs("tonight") + 0.8, vs("tonight") + 2.4, 0.5): add(lp(rng.standard_normal(int(0.2 * SR)), 300) * 2 * np.exp(-np.arange(int(0.2 * SR)) / SR * 18), k, 0.18)
for k in np.arange(S[6]["start"], S[7]["start"], 0.42): step(k, 0.6)
pop(vs("tonight") + 2.0); pop(0.3); sparkle(vs("instead") + 0.1); sparkle(vs("sang") + 0.3)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
