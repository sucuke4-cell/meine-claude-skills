"""meme3 soundtrack (Frutiger Aero): bright glassy major bed (magic + warm), sparkle dings, bubble pops, record scratch for "matte",
polish squeaks, wax rub, spray psst, a blinding-flash whoosh at noon, splash at the lake, "Matte." sting.
Rules from meme1: playful comedy bed by day, sneaky night music, karate hits (whoosh + impact per kick), the big splash, siren,
snores for Mango, chomps for the belts, one silence beat before "Big mistake." (comedy timing).
Rules: SFX on visible actions, variants, bed ~11 dB under the voice (mixdown), ambience low (user: SFX were too loud before)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(a * SR):int(b * SR)] = 1; return lp(m, 3)
cues = [(0, "warm"), (vs("dex") + 1.2, "silence"), (vs("reflect") - 0.1, "mystery"), (vs("polish") - 0.1, "warm"), (vs("noon") + 0.9, "tension"), (vs("only"), "action"), (vs("matte") - 0.1, "silence"), (vs("now") - 0.1, "hope")]
mix += render_music(cues, D) * 0.12
mg = magic(D)[:n]; mask = region(0, vs("dex") + 1.2) + region(vs("now"), D)
mix += mg * np.clip(mask, 0, 1) * 0.2
pl = playful(D)[:n]; mix += pl * region(vs("polish"), vs("noon")) * 0.28
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(region(0, vs("noon") + 1.0) + region(vs("now"), D), 0, 1) * 0.025
mix += water_lap(D, 4)[:n] * region(vs("only") + 1.2, vs("now")) * 0.04
def ding(at, i=0): add(chime(2, 2093 + 200 * (i % 3)), at, 0.035); add(tone(3136, 0.6, 5) * 0.2, at + 0.03, 0.03)
def bubble(at, i=0): add(variant(pop(), i), at, 0.05)
ding(0.25); ding(1.5, 1)
for i, k in enumerate(np.arange(0.6, vs("dex"), 0.9)): bubble(k, i)
a = vs("glossy"); ding(a + 0.2, 2); ding(a + 1.45, 3); add(magic_rise(0.8), a + 2.6, 0.03)
# record scratch on "matte" + gasp
t_ = np.arange(int(0.45 * SR)) / SR; scratch = bp(np.random.default_rng(5).standard_normal(len(t_)), 800, 5000) * np.sin(2 * np.pi * (14 - 20 * t_) * t_) ** 2 * env(0.45, 0.005, 3)
add(scratch, vs("dex") + 1.45, 0.12); add(crowd(0.8, 'happy', seed=8) * env(0.8, 0.01, 4), vs("dex") + 1.65, 0.08)
ding(vs("reflect") + 0.3, 4)
p = vs("polish")
for i, k in enumerate(np.arange(p + 0.1, p + 1.2, 0.12)): add(variant(tone(1800 + 300 * (i % 3), 0.08, 30) * 0.3, i), k, 0.04)   # squeak squeak
add(cloth(0.9), p + 1.3, 0.08)
for i, k in enumerate([p + 2.5, p + 2.8, p + 3.1]): add(bp(np.random.default_rng(30 + i).standard_normal(int(0.18 * SR)), 3000, 9000) * env(0.18, 0.005, 12), k, 0.08)
nh = vs("noon") + 1.0; add(riser(1.0), nh - 1.0, 0.04); add(whoosh(0.8, True, 9), nh - 0.1, 0.08); add(impact(0.5), nh, 0.12); add(chime(4, 2637), nh + 0.05, 0.04)
for i, k in enumerate(np.arange(vs("only") + 0.6, vs("only") + 2.5, 0.28)): add(variant(step('grass', 1.0, i), i), k, 0.1)
add(lp(np.random.default_rng(60).standard_normal(int(0.8 * SR)), 2500) * env(0.8, 0.005, 5), vs("only") + 2.6, 0.08)
add(tone(523, 0.5, 5) * 0.4, ve("matte") + 0.05, 0.05); add(tone(784, 0.6, 5) * 0.4, ve("matte") + 0.2, 0.05)
ding(vs("now") + 0.3, 5); add(crowd(1.5, 'happy', seed=70), vs("now") + 2.8, 0.05)
ding(vs("dog") + 0.2, 6); ding(vs("dog") + 0.6, 7); add(variant(knock(1, 4), 1), vs("dog") + 0.45, 0.05)
ding(vs("question") + 0.4, 8)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
