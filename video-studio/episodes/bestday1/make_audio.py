"""Larkston soundtrack: city + suburb ambience, split-flap rattles, crowd cheer, race, puppy, TV + VHS hiss, baby coo."""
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
def flap(at, n=10, g=1.0):
    for i in range(n): add(lp(rng.standard_normal(int(0.012 * SR)), 5000) * np.hanning(int(0.012 * SR)) + tone(1800 + rng.random() * 600, 0.012, 200, (1,)) * 0.3, at + i * 0.045, 0.22 * g)
def cheer(at, L=2.5): x = bp(rng.standard_normal(int(L * SR)), 500, 3500); e = np.clip(np.arange(len(x)) / (0.15 * SR), 0, 1) * np.exp(-np.arange(len(x)) / SR * 0.9); add(x * e, at, 0.16)
def clap(at, n=12):
    for i in range(n): add(bp(rng.standard_normal(int(0.03 * SR)), 1000, 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 120), at + i * 0.11 + rng.random() * 0.05, 0.25)
def bark(at): x = bp(rng.standard_normal(int(0.14 * SR)), 400, 1600) * np.exp(-np.arange(int(0.14 * SR)) / SR * 18); add(x + tone(520, 0.14, 16, (1, 0.6, 0.3)) * 0.4, at, 0.2)
def coo(at): tt = np.arange(int(0.5 * SR)) / SR; f = 520 + 160 * np.sin(np.pi * tt / 0.5); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.5) * 0.6, at, 0.07)
S6 = S[6]["start"]; tf = vs("zero") + 1.4; tz = vs("buddy") + 0.9; tGlow = vs("since") + 2.2; tIns = vs("tape") + 2.6; tWin = S[4]["start"] + 26 / 7.5; tj = vs("puppy") + 0.3
cues = [(0, "mystery"), (S[2]["start"], "warm"), (tf, "hope"), (S[3]["start"], "sad"), (S[4]["start"], "action"), (vs("puppy") - 0.1, "warm"), (S[5]["start"], "sad"),
        (tIns + 0.5, "silence"), (S6, "warm"), (S[7]["start"], "hope"), (S[8]["start"], "sad"), (tGlow - 0.1, "hope"), (S[10]["start"], "warm"), (S[10]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.25
# ambience: city traffic hum, suburb birds, room tone, VHS hiss
def amb(a, b, sig, g):
    i0, i1 = int(a * SR), int(b * SR); L = i1 - i0; ramp = np.clip(np.minimum(np.arange(L), np.arange(L)[::-1]) / (0.3 * SR), 0, 1); mix[i0:i1] += sig(L) * ramp * g
amb(0, S[3]["start"], lambda L: lp(rng.standard_normal(L), 250) * 1.6, 0.03)
for k in np.arange(1.2, S[3]["start"] - 1, 3.1): add(tone(392 + rng.random() * 60, 0.35, 6, (1, 0.5)), k, 0.012)
for a, b in [(S[3]["start"], S[5]["start"]), (S[10]["start"], S[10]["end"])]:
    k = a + 0.4
    while k < b - 0.4: add(tone(2600 + rng.random() * 1500, 0.08, 35, (1,)), k, 0.013); add(tone(2400 + rng.random() * 1300, 0.07, 35, (1,)), k + 0.09, 0.01); k += 1.4 + rng.random() * 1.6
amb(S6, S[7]["start"] + 7.0, lambda L: hp(rng.standard_normal(L), 3000), 0.02)
# flips
for i in range(8): flap(0.3 + i * 0.15, 6, 0.5)
flap(tf, 10); cheer(tf + 0.1); clap(tf + 0.2, 16)
for i in range(12): add(tone(1500 + rng.random() * 1500, 0.06, 40, (1,)), tf + 0.1 + i * 0.05, 0.04)
flap(vs("always") + 0.4, 8, 0.8); flap(tWin + 0.3, 10, 0.9); flap(tj + 0.6, 10, 0.9)
# race: whistle + footsteps, ribbon snap, puppy
add(tone(2800, 0.5, 2, (1, 0.2)) * (1 + 0.3 * np.sin(np.arange(int(0.5 * SR)) / SR * 2 * np.pi * 30)), S[4]["start"] + 0.05, 0.05)
for k in np.arange(S[4]["start"] + 0.1, tWin, 0.16): add(bp(rng.standard_normal(int(0.05 * SR)), 200, 1500) * np.exp(-np.arange(int(0.05 * SR)) / SR * 60), k, 0.12)
add(noise(0.15, 1500, 6000, 30), tWin, 0.3); cheer(tWin + 0.1, 1.6)
for i in range(3): bark(tj - 0.2 + i * 0.28)
# tape + TV
add(lp(rng.standard_normal(int(0.2 * SR)), 1200) * np.exp(-np.arange(int(0.2 * SR)) / SR * 20), tIns + 0.45, 0.3); add(tone(180, 0.15, 30, (1, 0.5)), tIns + 0.5, 0.2)
add(noise(0.05, 2000, 8000, 50), tIns + 0.6, 0.25); add(hp(rng.standard_normal(int(1.2 * SR)), 2000) * np.linspace(1, 0.2, int(1.2 * SR)), tIns + 0.62, 0.06)
coo(vs("baby") + 1.2); coo(vs("buddy") + 1.6); flap(tz, 10); add(tone(1047, 1.6, 2, (1, 0.3)), tz + 0.1, 0.05); add(tone(1319, 1.6, 2, (1, 0.3)), tz + 0.2, 0.04)
flap(tGlow, 10); add(tone(784, 2, 1.5, (1, 0.3)), tGlow + 0.1, 0.05); add(tone(988, 2, 1.5, (1, 0.3)), tGlow + 0.18, 0.04); add(tone(1175, 2, 1.5, (1, 0.3)), tGlow + 0.26, 0.04)
for i in range(5): add(bp(rng.standard_normal(int(0.25 * SR)), 800, 4000) * np.hanning(int(0.25 * SR)), S[10]["start"] + 0.3 + i * 0.18, 0.05)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45)
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
