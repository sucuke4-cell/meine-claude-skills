"""kumo1 soundtrack: night forest, scooter engine (up the pass, stop, flee), girl crying (soft, never over a line), heartbeat, stall bubbling pot, lantern out, morning birds.
Rules: SFX follow visible actions, nothing loud over a line, bed ~11 dB under the voice (mixdown)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
speech = np.zeros(n)
for v in VO.values(): speech[int((v["start"] - 0.05) * SR):int((v["start"] + v["dur"] + 0.05) * SR)] = 1
def engine(a, b, f0, f1, g):
    L = int((b - a) * SR); tt = np.arange(L) / SR; f = np.linspace(f0, f1, L); ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2) * 0.3) * (0.7 + 0.3 * np.sin(tt * 31)); s = lp(s, 900) * np.minimum(1, tt / 0.2) * np.minimum(1, (L / SR - tt) / 0.3); add(s, a, g)
cues = [(0, "dread"), (S[2]["start"], "mystery"), (S[3]["start"], "sad"), (vs("turned"), "silence"), (S[6]["start"], "dread"), (S[7]["start"], "action"), (S[8]["start"], "mystery"), (vs("likethis"), "silence"), (S[12]["start"], "sad"), (S[13]["start"], "dread"), (vs("question") + 1.2, "silence")]
mix += render_music(cues, D) * 0.15
mix += forest_night(D)[:n] * 0.08 * (1 - lp((t > S[12]["start"]) & (t < S[13]["start"]), 2))
# crying: soft sobs at the stairs, ducked under any line
cry = np.zeros(n); k = 0.4; rng = np.random.default_rng(4)
while k < vs("turned") + 0.8:
    s = bp(rng.standard_normal(int(0.35 * SR)), 500, 2500) * env(0.35, 0.05, 6) * (0.6 + 0.4 * np.sin(np.arange(int(0.35 * SR)) / SR * 40))
    i = int(k * SR); cry[i:i + len(s)] += s[: max(0, min(len(s), n - i))]; k += 0.55 + rng.random() * 0.5
mix += cry * 0.12 * (1 - 0.8 * lp(speech, 4))
engine(S[2]["start"], S[3]["start"] + 2.6, 55, 48, 0.08); engine(vs("ran") + 1.5, S[8]["start"] + 2.6, 60, 85, 0.1)
add(impact(0.5), vs("egg") + 0.05, 0.12); add(heartbeat(5, 96), vs("egg") + 0.3, 0.16); add(riser(1.5), vs("turned") + 1.0, 0.05)
for i, k in enumerate(np.arange(vs("ran") + 0.1, vs("ran") + 1.6, 0.25)): add(variant(step('stone', 1.0, i), i), k, 0.2)
for i, k in enumerate(np.arange(S[8]["start"] + 2.6, vs("out"), 0.6)): add(variant(bp(np.random.default_rng(i).standard_normal(int(0.08 * SR)), 300, 1200) * env(0.08, 0.01, 30), i), k, 0.04)   # pot bubbling
add(riser(1.2), vs("likethis") + 0.3, 0.05); add(impact(0.6), vs("likethis") + 1.45, 0.14)
add(bp(np.random.default_rng(9).standard_normal(int(0.3 * SR)), 200, 1500) * env(0.3, 0.002, 15), vs("out") + 0.2, 0.15)   # lantern out
k = S[12]["start"] + 0.3
while k < S[13]["start"] - 0.3: add(tone(2600 + rng.random() * 1200, 0.08, 35, (1,)), k, 0.012); k += 1.1 + rng.random()   # morning birds
add(bell(520, 3.0), vs("question") - 0.4, 0.04)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
