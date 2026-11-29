"""Willowmere soundtrack: Grandpa Eli's waltz (practised wrong, then without an ending, then completed by the piano itself),
toast pop, bike skid, clock bongs, cloth whoosh, cat. Writes melody.json so the piano keys in scene.js press in sync."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music, piano, hz
SR = 48000
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
rng = np.random.default_rng(11); vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
mix = np.zeros(n); keys = np.zeros(n)
def add(sig, at, g=1.0, buf=None):
    b = mix if buf is None else buf; i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: b[i:j] += sig[: j - i] * g
def tone(f, L, decay, harm=(1, 0.3, 0.1)):
    tt = np.arange(int(L * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm)) * np.exp(-tt * decay) * np.clip(tt / 0.003, 0, 1)
def noise(L, lo, hi, dec): x = bp(rng.standard_normal(int(L * SR)), lo, hi); return x * np.exp(-np.arange(len(x)) / SR * dec)
def whoosh(at, L=0.5, g=1.0): x = bp(rng.standard_normal(int(L * SR)), 400, 3000); add(x * np.sin(np.linspace(0, np.pi, len(x))) ** 2, at, 0.12 * g)
def pop(at): add(tone(880, 0.12, 30, (1, 0.4)), at, 0.06); add(noise(0.05, 2000, 6000, 60), at, 0.05)
def boing(at): tt = np.arange(int(0.4 * SR)) / SR; add(np.sin(2 * np.pi * (300 + 500 * tt) * tt * (1 + 0.15 * np.sin(tt * 60))) * np.exp(-tt * 7), at, 0.12)
def bong(at, g=1.0): add(tone(196, 2.4, 1.6, (1, 0.6, 0.35, 0.2)), at, 0.16 * g); add(tone(392.5, 1.6, 2.4, (1, 0.3)), at, 0.06 * g)
def sparkle(at): [add(tone(f, 1.2, 3, (1, 0.3)), at + i * 0.07, 0.045) for i, f in enumerate([1047, 1319, 1568, 2093])]

# ---------- Grandpa's song: a gentle waltz in C on the white keys (index 0 = C3) ----------
OFF = [0, 2, 4, 5, 7, 9, 11]
midi = lambda k, semi=0: 48 + 12 * (k // 7) + OFF[k % 7] + semi
A = [16, 18, 20, 18, 16, 15, 14, 15, 16, 17, 16, 14]          # the part Grandpa wrote down
END = [18, 20, 23, 22, 20, 18, 17, 16, 15, 16, 14]            # the ending only the piano knows
BASS = {0: 7, 3: 10, 6: 8, 9: 11}                              # left-hand note on bar starts (index in phrase)
notes = []
def play(seq, t0, step, vel=0.9, wrong=0.0, wobble=0.0, bass=True, stop_at=None):
    tt = t0
    for i, k in enumerate(seq):
        if stop_at is not None and tt > stop_at: break
        semi = 0; w = rng.random() < wrong
        if w: semi = int(rng.choice([-1, 1, 6]))
        v = vel * (1.3 if w else 1.0) * (0.85 + 0.15 * rng.random())
        add(piano(hz(midi(k, semi)), 2.2, v), tt, 0.16, keys); notes.append({"t": round(tt, 3), "k": k, "wrong": bool(w)})
        if bass and i in BASS: add(piano(hz(midi(BASS[i]) - 12), 2.6, 0.7), tt, 0.13, keys); notes.append({"t": round(tt, 3), "k": BASS[i], "wrong": False})
        tt += step * (1 + wobble * (rng.random() - 0.5))
    return tt
# day 1: slow, many wrong notes · day 2: faster, even more wrong and loud · day 3: correct, then stops (no ending)
play(A, vs("day1") + 0.35, 0.3, 0.8, wrong=0.45, wobble=0.6, stop_at=vs("day2") - 0.3)
play(A, vs("day2") + 0.3, 0.24, 1.0, wrong=0.6, wobble=0.8, stop_at=vs("day3") - 0.3)
play(A[:9], vs("day3") + 0.3, 0.3, 0.75)
# Mila plays it for the piano (soft), then the piano finishes it by itself
play(A, vs("learned") - 0.1, 0.17, 0.55, bass=False, stop_at=ve("learned") - 0.2)
tt = play(A, vs("keys") + 0.15, 0.34, 0.75)
tt = play(END, tt, 0.4, 0.85)
for i, k in enumerate(END[:8]): play([k + 7], tt + i * 0.62, 0.5, 0.5, bass=False)   # soft high echo under "wedding" / "promise"
for k in (14, 16, 18, 21): add(piano(hz(midi(k)), 4.0, 0.7), ve("promise") - 0.2, 0.12, keys); notes.append({"t": round(ve("promise") - 0.2, 3), "k": k, "wrong": False})
json.dump(sorted(notes, key=lambda x: x["t"]), open("melody.json", "w"))

# ---------- underscore ----------
cues = [(0, "warm"), (S[3]["start"], "hope"), (S[5]["start"], "warm"), (vs("eleven"), "sad"), (S[6]["start"], "mystery"), (S[7]["start"], "warm"),
        (vs("day1"), "silence"), (vs("day3") + 2.6, "sad"), (S[8]["start"], "silence"), (vs("opened") - 0.2, "mystery"), (vs("gone"), "sad"),
        (S[9]["start"], "silence"), (ve("promise") + 0.2, "hope"), (S[10]["end"] - 0.8, "silence")]
mix += render_music(cues, D) * 0.2
# ---------- sound effects ----------
sparkle(0.25); add(noise(0.35, 200, 900, 6), 1.5, 0.12)                          # teapot wakes, mailbox yawn
add(noise(0.08, 2000, 7000, 40), vs("toaster") + 1.4, 0.15); boing(vs("roll") + 0.05); pop(vs("roll") + 0.05)
for k in range(5): add(tone(300 + 40 * k, 0.08, 30, (1, 0.5)), vs("roll") + 0.7 + k * 0.11, 0.04)  # neighbour laughs (soft)
add(noise(0.6, 600, 3000, 4) * np.linspace(1, 0.2, int(0.6 * SR)), vs("bike") + 1.5, 0.12); add(tone(1760, 0.6, 6, (1, 0.5)), vs("bike") + 1.6, 0.05)  # skid + bell
for k in range(4): pop(vs("count") + 0.35 + k * 0.45)                              # countdown stickers
pop(vs("piano") + 1.7); whoosh(vs("learn") + 0.4, 0.8, 1.2); add(noise(1.2, 300, 1500, 2), vs("learn") + 0.6, 0.04)  # cloth + dust
add(tone(660, 0.25, 10, (1, 0.6, 0.3)) * np.linspace(1, 0.5, int(0.25 * SR)), vs("day1") + 1.6, 0.05)  # cat "mrrp"
for k in range(3): bong(vs("midnight") + 0.1 + k * 0.42, 1.0 - 0.2 * k)
sparkle(vs("opened") + 0.6); sparkle(vs("keys") + 0.1); sparkle(ve("promise") + 0.1)
for k in [vs("day1"), vs("day2"), vs("day3")]: pop(k + 0.05)
add(noise(0.4, 1000, 4000, 3), S[10]["start"] + 0.2, 0.05)
# ---------- voice + duck + master ----------
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env = lp(np.abs(voice), 6); duck = 1 - np.clip(env * 5, 0, 0.45); kduck = 1 - np.clip(env * 5, 0, 0.3)
out = mix * duck + keys * kduck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1), len(notes), "notes")
