"""dragonegg1 soundtrack: hatching pops, flaps, jar tap, snort, forest night + embers, egg crack + glow hum, tiny sneeze + sock fire, chomps,
day-counter stingers, roof CRUNCH, race crowd + horn, shadow rumble, giant landing boom, silence for Lucius, win fanfare, trophy chomp.
Rules: SFX on visible actions, variants, bed ~11 dB under the voice (mixdown), ambience low (user: SFX were too loud before)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(a * SR):int(b * SR)] = 1; return lp(m, 3)
cues = [(0, "warm"), (vs("forest") - 0.2, "mystery"), (vs("notrock") - 0.1, "silence"), (vs("smallest"), "hope"), (vs("race"), "warm"), (vs("shadow") - 0.1, "tension"), (vs("bigger") - 0.4, "climax"), (vs("silent"), "silence"), (vs("won"), "hope")]
mix += render_music(cues, D) * 0.13
pl = playful(D)[:n]; mask = np.zeros(n)
for a, b in [(0, vs("forest")), (vs("ate"), vs("race")), (vs("won"), D)]: mask += region(a, b)
mix += pl * np.clip(mask, 0, 1) * 0.3
# beds
street = np.zeros(n)
for a, b in [(0, vs("forest")), (vs("ate") + 2.9, vs("day3") - 0.1), (vs("day10"), D)]: street += region(a, b)
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(street, 0, 1) * 0.04
mix += forest_night(D, seed=5)[:n] * region(vs("forest"), vs("ate")) * 0.05
# 1 hatching
for i, k in enumerate([0.55, 0.9, 1.25, 1.6]): add(variant(pop(), i), k, 0.12); add(variant(glass_clink(), i), k + 0.05, 0.03)
add(chime(3, 1568), vs("hook") + 2.8, 0.03)
# 2 others: roar+fire, flaps, flaps, jar tap, "resting"
add(impact(0.3), vs("others") + 0.1, 0.06); add(fire_loop(1.2, seed=7) * env(1.2, 0.05, 2), vs("others") + 0.4, 0.12)
for k in np.arange(vs("others") + 1.3, vs("jar"), 0.45): add(variant(whoosh(0.35, True, int(k * 10)), int(k)), k, 0.05)
add(variant(knock(1, 4), 1), vs("jar") + 0.3, 0.06); add(boing(), vs("resting") + 0.5, 0.05)
# 3 Nightfang snort
add(lp(np.random.default_rng(8).standard_normal(int(0.7 * SR)), 400) * env(0.7, 0.01, 4), vs("nice") + 3.4, 0.2); add(cloth(0.3), vs("nice") + 3.5, 0.06)
# 4 forest: steps on grass, trip + thud, glow hum
for i, k in enumerate(np.arange(vs("forest") + 0.2, vs("tripped") + 0.7, 0.45)): add(variant(step('grass', 0.9, i), i), k, 0.14)
add(whoosh(0.4, False, 3), vs("tripped") + 0.75, 0.06); add(wood_thud(9), vs("tripped") + 1.0, 0.22)
add(tone(220, 3.0, 0.5, (1, 0.5)) * 0.3, vs("tripped") + 1.2, 0.05)
# 5 crack, hatch, tiny sneeze, sock fire + hops
for i, k in enumerate([vs("notrock") + 0.2, vs("notrock") + 0.5, vs("notrock") + 0.85]): add(variant(wood_thud(11 + i), i), k, 0.12)
add(magic_rise(1.0), vs("notrock") + 0.4, 0.03); add(pop(), vs("smallest") + 0.1, 0.1)
sn = vs("smallest") + 2.0; add(riser(0.6), sn - 0.6, 0.03); add(bp(np.random.default_rng(12).standard_normal(int(0.25 * SR)), 1500, 7000) * env(0.25, 0.005, 12), sn, 0.15)
add(fire_loop(1.4, seed=13) * env(1.4, 0.02, 1.5), sn + 0.35, 0.1)
for i, k in enumerate(np.arange(sn + 0.4, vs("nugget") - 0.2, 0.28)): add(variant(step('grass', 0.6, i + 9), i), k, 0.12)
# 6 montage: chomps, stingers, roof crunch
for i, k in enumerate(np.arange(vs("ate") + 0.2, vs("day3"), 0.3)): add(variant(bp(np.random.default_rng(30 + i).standard_normal(int(0.08 * SR)), 900, 5000) * env(0.08, 0.002, 30), i), k, 0.14)
for key in ["day3", "day10", "day30"]: add(variant(bell(1047, 0.8), len(key)), vs(key) + 0.05, 0.05)
add(impact(1.0), vs("day30") + 0.55, 0.25); add(wood_thud(40), vs("day30") + 0.6, 0.3); add(wood_thud(41), vs("day30") + 0.75, 0.2)
# 7 race: crowd + horn
add(crowd(3.0, 'happy', seed=50), vs("race"), 0.12); add(tone(392, 0.7, 2, (1, 0.6, 0.4, 0.3)) * 0.5, vs("ready") + 1.6, 0.08)
# 8 shadow rumble, giant landing
add(lp(np.random.default_rng(60).standard_normal(int(2.6 * SR)), 120) * np.linspace(0, 1, int(2.6 * SR)), vs("shadow") - 0.1, 0.25)
for i, k in enumerate(np.arange(vs("shadow") + 0.3, vs("bigger") - 0.5, 0.6)): add(variant(whoosh(0.5, False, 70 + i), i), k, 0.09)
add(impact(1.2), vs("bigger") - 0.5, 0.3)
# 10 win + chomp
add(crowd(2.0, 'happy', seed=80), vs("won"), 0.14); add(chime(5, 1047), vs("won") + 0.3, 0.05)
for i, k in enumerate([vs("won") + 1.4, vs("won") + 1.7, vs("won") + 2.0]): add(variant(glass_clink(), i), k, 0.06); add(variant(wood_thud(90 + i), i), k, 0.1)
add(chime(3, 1319), vs("question") + 0.4, 0.04)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
