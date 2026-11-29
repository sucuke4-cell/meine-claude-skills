"""rider1 soundtrack: hooves, doors, midnight bells, ground rumble, sparkles from the sack, whistle + barks, crickets/owls, morning birds."""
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
def hooves(a, b, rate=0.11, g=1.0):
    k = a
    while k < b: [add(lp(rng.standard_normal(int(0.05 * SR)), 500) * np.exp(-np.arange(int(0.05 * SR)) / SR * 70), k + o, 0.35 * g) for o in (0, 0.05)]; k += rate * 4
def bell(at, g=1.0): add(tone(196, 3.0, 1.2, (1, 0.6, 0.4, 0.25)), at, 0.18 * g); add(tone(293.7, 2.2, 1.6, (1, 0.3)), at, 0.08 * g)
def door(at): add(lp(rng.standard_normal(int(0.25 * SR)), 300) * np.exp(-np.arange(int(0.25 * SR)) / SR * 18) * 3, at, 0.25); add(noise(0.06, 800, 3000, 50), at, 0.1)
def whistle(at): tt = np.arange(int(1.0 * SR)) / SR; f = 1400 + 500 * np.sin(np.minimum(tt, 0.5) * 6); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(tt / 0.05, 0, 1) * np.exp(-np.maximum(0, tt - 0.6) * 8), at, 0.07)
def bark(at): add(tone(520, 0.12, 18, (1, 0.6, 0.4)), at, 0.1); add(noise(0.08, 600, 2500, 30), at, 0.06)
cues = [(0, "action"), (S[2]["start"], "tension"), (S[3]["start"], "mystery"), (S[4]["start"], "warm"), (S[5]["start"], "mystery"), (vs("shake"), "dread"),
        (vs("sack"), "otherworld"), (vs("every"), "mystery"), (S[8]["start"], "tension"), (vs("whistle") + 1.2, "hope"), (S[9]["start"], "warm"), (S[10]["start"], "hope"), (S[10]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.2
hooves(0, S[2]["start"], 0.1); hooves(vs("takes"), S[3]["start"], 0.13, 0.5); hooves(vs("shake") + 0.5, vs("shake") + 1.8, 0.1, 1.2)
for i in range(3): door(vs("lock") + 0.3 + i * 0.45)
for i in range(4): bell(vs("bells") + 0.05 + i * 0.9, 1 - i * 0.15)
add(lp(rng.standard_normal(int(1.6 * SR)), 90) * 3 * np.sin(np.linspace(0, np.pi, int(1.6 * SR))), vs("shake"), 0.35)   # ground rumble
add(tone(150, 1.2, 2, (1, 0.5, 0.3)), vs("shake") + 1.6, 0.12)                                                              # horse neigh (low)
add(noise(0.6, 300, 1500, 3), vs("sack") + 0.4, 0.08); sparkle(vs("sack") + 0.7); sparkle(vs("sack") + 2.6)
whistle(vs("whistle") + 0.4); bark(vs("whistle") + 1.4); bark(vs("whistle") + 1.75); sparkle(vs("whistle") + 2.2)
crickets(0, S[9]["start"]); owl(vs("kai") + 0.4); owl(vs("bells") + 3.0); birds(S[9]["start"], S[10]["end"])
for k in np.arange(vs("bells"), vs("shake"), 0.45): step(k, 0.5)
pop(vs("last") + 0.2); pop(vs("last") + 1.7); pop(vs("kai") + 0.3); pop(vs("note"))
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
