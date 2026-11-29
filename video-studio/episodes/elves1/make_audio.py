"""elves1 soundtrack: tiny hammer taps, cash-register dings, crowd murmur, midnight bells, creaking floorboard, dance jingle, sparkles."""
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
def tap(at, g=1.0): add(tone(1800 + rng.random() * 600, 0.06, 60, (1, 0.5)), at, 0.05 * g); add(noise(0.03, 2000, 7000, 90), at, 0.04 * g)
def taps(a, b, g=1.0):
    k = a
    while k < b: tap(k, g); k += 0.12 + rng.random() * 0.1
def ding(at): add(tone(2093, 0.8, 4, (1, 0.4)), at, 0.08); add(tone(2637, 0.7, 5, (1,)), at + 0.05, 0.05)
def creak(at): tt = np.arange(int(0.5 * SR)) / SR; add(np.sin(2 * np.pi * (180 + 120 * tt) * tt) * np.exp(-tt * 3) * (0.6 + 0.4 * np.sign(np.sin(tt * 90))), at, 0.06)
def murmur(a, b):
    L = int((b - a) * SR); x = bp(rng.standard_normal(L), 200, 900) * (0.6 + 0.4 * np.sin(np.arange(L) / SR * 3)); add(x * np.clip(np.minimum(np.arange(L), np.arange(L)[::-1]) / (0.3 * SR), 0, 1), a, 0.05)
def jingle(at):
    for i, f in enumerate([784, 988, 1175, 988, 1319, 1568]): add(tone(f, 0.3, 8, (1, 0.3)), at + i * 0.16, 0.06)
cues = [(0, "mystery"), (S[2]["start"], "sad"), (S[3]["start"], "hope"), (S[4]["start"], "warm"), (S[5]["start"], "mystery"), (S[6]["start"], "sad"),
        (S[7]["start"], "warm"), (S[8]["start"], "hope"), (S[9]["start"], "tension"), (vs("learned") + 1.4, "hope"), (S[10]["start"], "warm"), (S[11]["start"], "hope"), (S[11]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.2
taps(0, S[2]["start"]); taps(S[6]["start"] + 1.0, S[7]["start"], 0.6); taps(vs("learned"), S[10]["start"], 0.8)
sparkle(vs("morning") + 0.5); pop(vs("morning") + 1.5); ding(vs("sold") + 0.3); ding(vs("sold") + 1.0); pop(vs("sold") + 1.6); murmur(vs("sold") + 2.8, S[5]["start"])
for i in range(3): add(tone(196, 2.4, 1.6, (1, 0.6, 0.35)), vs("midnight") + i * 0.35, 0.08)
creak(vs("midnight") + 0.3); sparkle(vs("midnight") + 0.7); pop(vs("midnight") + 2.9); pop(vs("clo") if False else vs("last") + 2.2)
for k in np.arange(vs("sew") + 1.2, ve("sew"), 0.9): pop(k)
jingle(vs("find") + 0.2); jingle(vs("find") + 1.2); creak(vs("find") + 2.6); sparkle(vs("find") + 2.2)
pop(vs("learned")); pop(vs("learned") + 0.7); sparkle(vs("learned") + 1.4); sparkle(vs("note") + 0.3)
birds(S[4]["start"] + 4.0, S[5]["start"]); birds(S[11]["start"], S[11]["end"]); crickets(S[5]["start"] + 1.6, S[9]["start"])
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
