"""meme1 soundtrack: playful comedy bed by day, sneaky night music, karate hits (whoosh + impact per kick), the big splash, siren,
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
cues = [(0, "warm"), (vs("night") - 0.2, "mystery"), (vs("mistake") - 0.15, "silence"), (vs("hiyah") - 0.05, "action"), (vs("who") - 0.2, "silence"), (vs("blackbelt") - 0.1, "hope")]
mix += render_music(cues, D) * 0.12
pl = playful(D)[:n]; mask = region(0, vs("night") - 0.2) + region(vs("blackbelt"), D)
mix += pl * np.clip(mask, 0, 1) * 0.3
# beds: day street (birds/crowd very low), night crickets
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(region(0, vs("night")) + region(vs("blackbelt"), D), 0, 1) * 0.025
mix += forest_night(D, seed=5)[:n] * region(vs("night"), vs("blackbelt")) * 0.035
# 1 hook: punches of the black-belt cat, whoosh at the whip cut, snore for Mango
for i, k in enumerate(np.arange(0.12, 1.5, 0.24)): add(variant(whoosh(0.18, True, 30 + i), i), k, 0.05); add(variant(cloth(0.15), i), k + 0.08, 0.05)
add(whoosh(0.3, True, 2), 1.5, 0.06)
def snore(at, seed=1):
    t = np.arange(int(1.2 * SR)) / SR; s = lp(np.random.default_rng(seed).standard_normal(len(t)), 300) * np.sin(np.pi * t / 1.2) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)); add(s, at, 0.09)
for k in [vs("hook") + 2.9, vs("hook") + 4.2, vs("sleeps") + 1.5, vs("tail") - 0.6]: snore(k, int(k * 10))
# 2 belts: punch / kick whooshes, CHOMP on "ate"
for i, k in enumerate(np.arange(vs("belts") + 0.1, vs("ate") - 0.1, 0.5)): add(variant(whoosh(0.2, True, 40 + i), i), k, 0.05)
for i, k in enumerate([vs("ate") + 0.5, vs("ate") + 0.75, vs("ate") + 1.0]): add(variant(bp(np.random.default_rng(50 + i).standard_normal(int(0.08 * SR)), 900, 5000) * env(0.08, 0.002, 30), i), k, 0.14)
# 3 Pryce: a rim-shot sting after "Twice."
add(variant(knock(1, 4), 2), vs("failed") + 1.75, 0.05); add(tone(523, 0.4, 6) * 0.3, vs("failed") + 3.1, 0.04)
# 4 sleeps: cartoon boing for the road, chime on "19 hours"
add(chime(3, 1319), vs("sleeps") + 0.1, 0.03); add(boing(), vs("sleeps") + 1.3, 0.05)
# 5 night: window creak, soft steps
add(door_creak(1.0), vs("night") + 0.5, 0.07)
for i, k in enumerate(np.arange(vs("night") + 1.4, vs("kitty") + 2.4, 0.5)): add(variant(step('wood', 0.5, i), i), k, 0.08)
# 6 tail: steps, SQUISH + cat yowl-ish pitch bend, then silence before "Big mistake."
for i, k in enumerate(np.arange(vs("tail"), vs("tail") + 0.9, 0.45)): add(variant(step('wood', 0.6, 10 + i), i), k, 0.09)
t_ = np.arange(int(0.45 * SR)) / SR; yowl = np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(np.pi * t_ / 0.45)) / SR) * env(0.45, 0.01, 4)
add(yowl, vs("tail") + 0.95, 0.05); add(boing(), vs("tail") + 0.9, 0.03)
# 7 one eye: tiny "ting", crash-zoom whoosh, HI-YAH impact
add(chime(1, 2093), vs("eye") + 1.25, 0.03); add(whoosh(0.35, True, 7), vs("hiyah") - 0.4, 0.07); add(impact(0.6), vs("hiyah"), 0.14)
# 8 kicks: whoosh + punchy hit for each kick, spin whoosh, glass? (window) → flight whistle → SPLASH
k0 = vs("kick"); kicks = [k0 + 0.25, k0 + 1.1, k0 + 2.25]
for i, k in enumerate(kicks): add(variant(whoosh(0.22, True, 60 + i), i), k - 0.2, 0.07); add(variant(impact(0.5 + 0.2 * i, 61 + i), i), k, 0.16); add(variant(wood_thud(62 + i), i), k + 0.02, 0.12)
add(whoosh(0.6, True, 70), k0 + 1.95, 0.07)
t_ = np.arange(int(1.2 * SR)) / SR; whistle = np.sin(2 * np.pi * np.cumsum(1800 - 1100 * t_ / 1.2) / SR) * np.minimum(1, t_ * 8) * 0.6
add(whistle, k0 + 3.05, 0.03)
sp = k0 + 4.25; add(lp(np.random.default_rng(80).standard_normal(int(1.0 * SR)), 2500) * env(1.0, 0.005, 3.5), sp, 0.22); add(impact(0.4, 81), sp, 0.1); add(water_lap(2.5, 82) * env(2.5, 0.2, 1.0), sp + 0.4, 0.05)
# 9 police: siren wail (soft), "Meow." gets a little sting
t_ = np.arange(int(3.0 * SR)) / SR; siren = np.sin(2 * np.pi * np.cumsum(700 + 250 * np.sin(2 * np.pi * 0.8 * t_)) / SR) * np.minimum(1, t_ * 2) * np.minimum(1, (3 - t_) * 2)
add(siren, vs("who") - 0.6, 0.015); add(pop(), ve("meow") + 0.1, 0.05)
# 10 black belt: fanfare, chomp
add(chime(5, 1047), vs("blackbelt") + 0.5, 0.05)
for i, k in enumerate([vs("blackbelt") + 2.1, vs("blackbelt") + 2.35, vs("blackbelt") + 2.6]): add(variant(bp(np.random.default_rng(90 + i).standard_normal(int(0.08 * SR)), 900, 5000) * env(0.08, 0.002, 30), i), k, 0.14)
add(chime(3, 1319), vs("question") + 0.4, 0.04); snore(vs("question") + 0.6, 99)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
