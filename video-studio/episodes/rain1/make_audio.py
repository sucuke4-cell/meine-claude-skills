"""Sunnybrook soundtrack: personal rain hiss, thunder, school laughter, ice-cream splat, truck, chimes when the rain stops."""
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
ve = lambda k: VO[k]["start"] + VO[k]["dur"]
def rainhiss(a, b, g=1.0):
    i0, i1 = int(a * SR), int(b * SR); L = i1 - i0
    if L <= 0: return
    x = bp(rng.standard_normal(L), 1500, 7000) + 0.4 * bp(rng.standard_normal(L), 300, 1200); ramp = np.clip(np.minimum(np.arange(L), np.arange(L)[::-1]) / (0.25 * SR), 0, 1); mix[i0:i1] += x * ramp * 0.045 * g
def thunder(at, L=2.4, g=1.0): x = lp(rng.standard_normal(int(L * SR)), 150) * 4; e = np.exp(-np.arange(len(x)) / SR * 1.5) * np.clip(np.arange(len(x)) / (0.03 * SR), 0, 1); add(x * e, at, 0.3 * g); add(noise(0.12, 1000, 6000, 20), at, 0.25 * g)
def chime(at): [add(tone(f, 1.8, 2, (1, 0.3)), at + i * 0.09, 0.05) for i, f in enumerate([784, 988, 1175, 1568])]
def laugh(at, n=6):
    for i in range(n): f = 260 + rng.random() * 200; add(tone(f, 0.12, 14, (1, 0.5, 0.25)) * (0.6 + 0.4 * rng.random()), at + i * 0.16 + rng.random() * 0.05, 0.05)
def pop(at): add(tone(880, 0.12, 30, (1, 0.4)), at, 0.06); add(noise(0.05, 2000, 6000, 60), at, 0.05)
S4, S11 = S[4]["start"], S[11]["start"]
cues = [(0, "sad"), (S[2]["start"], "warm"), (vs("storm"), "tension"), (S[3]["start"], "warm"), (vs("hale"), "sad"), (S4, "warm"), (S[5]["start"], "sad"),
        (S[6]["start"], "tension"), (vs("bed"), "sad"), (S[8]["start"], "sad"), (vs("stopped") - 0.1, "hope"), (S[9]["start"], "mystery"), (vs("biggest"), "dread"),
        (vs("howlong") - 0.2, "sad"), (S[10]["start"], "hope"), (S11, "warm"), (vs("sun") + 0.4, "hope"), (S[12]["start"], "warm"), (S[12]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.24
# street / school ambience with birds (outdoor day scenes)
for a, b in [(0, S[4]["start"]), (S4, S[5]["start"]), (S[5]["start"], vs("bed") - 0.05), (S[7]["start"], S[9]["start"]), (S11, S[12]["end"])]:
    k = a + 0.3
    while k < b - 0.4: add(tone(2600 + rng.random() * 1500, 0.08, 35, (1,)), k, 0.012); add(tone(2400 + rng.random() * 1300, 0.07, 35, (1,)), k + 0.09, 0.009); k += 1.5 + rng.random() * 1.8
# personal rain sounds
rainhiss(0, S[2]["start"]); rainhiss(vs("drizzle") + 1.3, vs("storm"), 0.4); rainhiss(vs("storm"), S[3]["start"], 1.4); rainhiss(vs("hale"), S[3]["end"], 0.8)
rainhiss(vs("started"), S[6]["end"], 1.0); rainhiss(S[7]["start"], vs("stopped") + 1.2, 0.9); rainhiss(vs("alone") + 0.6, S[10]["start"], 1.6); rainhiss(S[10]["start"], vs("walked") + 1.6, 1.0); rainhiss(S11, vs("sun") + 2.0, 0.7)
thunder(vs("storm") + 1.2); thunder(vs("smile") + 1.5, 2.0, 0.9); thunder(vs("biggest") + 0.8, 3.0, 1.2); thunder(vs("biggest") + 3.4, 2.4, 0.7)
# ice cream splat, truck, laughter, cheers
add(lp(rng.standard_normal(int(0.15 * SR)), 900) * np.exp(-np.arange(int(0.15 * SR)) / SR * 30), vs("drizzle") + 1.15, 0.35)
tGo = vs("moved") + 1.9; x = lp(rng.standard_normal(int(3.5 * SR)), 180) * (0.5 + 0.5 * np.sin(np.arange(int(3.5 * SR)) / SR * 2 * np.pi * 28)); add(x * np.linspace(1, 0.1, len(x)), tGo - 0.3, 0.08)
laugh(S4 + 0.6, 10); laugh(vs("never") + 0.5, 8); laugh(vs("sunny") + 1.0, 12)
for k in np.arange(vs("run") + 0.1, vs("bed") - 0.2, 0.2): add(bp(rng.standard_normal(int(0.05 * SR)), 300, 2000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 60), k, 0.1)
chime(vs("stopped") + 0.2); chime(vs("stays") + 0.3); chime(vs("sun") + 0.6)
for tt in [vs("drizzle") + 1.5, vs("storm") + 1.4, vs("hale") + 2.6, vs("sunny") + 0.2, vs("smile") + 1.55, vs("run") + 1.6, vs("bed") + 1.3, S11 + 0.1, vs("sideup2") + 0.3]: pop(tt)
for i in range(5): add(bp(rng.standard_normal(int(0.25 * SR)), 800, 4000) * np.hanning(int(0.25 * SR)), S[12]["start"] + 0.3 + i * 0.18, 0.05)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
