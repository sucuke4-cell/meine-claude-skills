"""kappa1 soundtrack: shrine bell, river + night insects, rise splash, munch crunches, wet steps, dish spill, horror-comedy bed.
Rules: SFX follow visible actions, repeated sounds vary (variant), bed ~11 dB under the voice (mixdown)."""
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
def seg(sig, a, b, g=1.0): add(sig[: int((b - a) * SR)], a, g)
def crunch(at, i): add(variant(bp(np.random.default_rng(i).standard_normal(int(0.09 * SR)), 1200, 6000) * env(0.09, 0.002, 30), i), at, 0.18)
def splash_s(at, g=0.25, seed=1): add(bp(np.random.default_rng(seed).standard_normal(int(1.2 * SR)), 300, 6000) * env(1.2, 0.005, 3.2), at, g); add(lp(np.random.default_rng(seed + 1).standard_normal(int(0.4 * SR)), 200) * env(0.4, 0.002, 9), at, g * 1.4)
# music: mystery hook → playful village → dread when the river looks back → tension → silence before the bow → comedy after the spill → warm ending
cues = [(0, "mystery"), (S[2]["start"], "warm"), (S[4]["start"], "dread"), (S[6]["start"], "tension"), (vs("okay") + 0.9, "silence"), (S[11]["start"], "warm"), (S[13]["start"], "mystery"), (vs("question") + 1.2, "silence")]
mix += render_music(cues, D) * 0.14
com = spooky_comedy(D)[:n]; mask = np.zeros(n)
for a, b in [(S[3]["start"], S[4]["start"]), (vs("cucumber"), vs("knees")), (S[10]["start"], S[11]["start"]), (S[12]["start"], S[13]["start"])]: mask[int(a * SR):int(b * SR)] = 1
mix += com * lp(mask, 3) * 0.5
# beds: river, night insects (from scene 4), low wind at dusk
mix += water_lap(D, seed=11)[:n] * 0.05
ins = np.zeros(n); k = S[4]["start"]; rng = np.random.default_rng(3)
while k < D - 0.2: add(tone(4300 + rng.random() * 300, 0.05, 40, (1,)), k, 0.01); k += 0.11 + (0.35 if rng.random() < 0.2 else 0)
add(bell(520, 3.0), 0.3, 0.05)                                  # shrine bell
add(bell(520, 2.0), vs("rule") + 0.9, 0.03)                     # Grandma's bow
add(lp(np.random.default_rng(5).standard_normal(int(0.8 * SR)), 300) * env(0.8, 0.01, 4), vs("looked") + 0.3, 0.2)   # bubbles under the water
add(heartbeat(4, 80), vs("looked") + 0.2, 0.12)
splash_s(vs("kappa") - 0.6, 0.3, 2); add(riser(1.2), vs("kappa") - 1.8, 0.04)
add(impact(0.35), vs("drag") + 0.15, 0.09); add(whoosh(0.6, False), vs("drag") + 0.2, 0.06)
add(whoosh(0.5, True), vs("cucumber") + 0.4, 0.06); add(pop(), vs("cucumber") + 1.15, 0.12)
for i, k in enumerate(np.arange(vs("cucumber") + 1.3, vs("knees"), 0.32)):
    if not (vs("crunch") - 0.1 < k < ve("crunch") + 0.05): crunch(k, i)   # never crunch over the kappa's line
for i, k in enumerate(np.arange(vs("knees"), vs("knees") + 1.8, 0.5)): add(variant(bp(np.random.default_rng(20 + i).standard_normal(int(0.25 * SR)), 400, 3000) * env(0.25, 0.01, 8), i), k, 0.12)
add(cloth(0.4), vs("okay") + 0.9, 0.12)
add(cloth(0.3), vs("mustbow") + 0.3, 0.1); splash_s(vs("mustbow") + 0.75, 0.18, 4); add(boing(), vs("spill") + 0.3, 0.1)
for i, k in enumerate(np.arange(S[10]["start"] + 0.6, S[10]["end"], 0.3)): add(variant(step('water', 1.0, i), i), k, 0.25)
for i, k in enumerate(np.arange(vs("now") + 0.3, vs("now") + 3.0, 0.7)): add(variant(cloth(0.25), i), k, 0.08)
add(bell(520, 3.0), vs("question") - 0.3, 0.04)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
