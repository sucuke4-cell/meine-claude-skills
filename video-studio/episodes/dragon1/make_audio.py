"""dragon1 soundtrack: market street murmur, dragon steps, clonk of the cold loaf, crowd blah, fire breath + ding, sneeze 1 (inhale → boom),
hat sizzle, shop bell + door creak for Prim, tap tap, SILENCE before sneeze 2, poof, chime for five stars, cheering crowd at the end.
Rules: SFX follow visible actions, repeated sounds vary (variant), bed ~11 dB under the voice (mixdown), ambience beds low (user: SFX were too loud)."""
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
SNEEZE1, SNEEZE2 = vs("hat") - 0.55, vs("gone") - 0.05
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(a * SR):int(b * SR)] = 1; return lp(m, 3)
# music: warm village comedy → tension when Prim arrives → silence before sneeze 2 → hope for the ending
cues = [(0, "warm"), (vs("door") - 0.2, "tension"), (vs("ah2") - 0.1, "silence"), (SNEEZE2 + 0.6, "warm"), (S[11]["start"], "hope"), (vs("question") + 1.0, "silence")]
mix += render_music(cues, D) * 0.13
# comedy bed (plucky) on the joke stretches
pl = playful(D)[:n]; mask = np.zeros(n)
for a, b in [(vs("hated"), vs("line")), (vs("breathed"), vs("ah1")), (vs("hat"), vs("door")), (vs("modern"), vs("tapped")), (vs("stars"), S[12]["end"])]: mask += region(a, b)
mix += pl * np.clip(mask, 0, 1) * 0.35
# beds: street murmur outside, oven crackle inside (low)
out = np.zeros(n)
for a, b in [(0, S[2]["start"]), (vs("hated") + 1.75, vs("hated") + 2.75), (vs("line"), vs("line") + 1.55), (vs("breathed") + 2.6, S[5]["end"]), (S[11]["start"], D)]: out += region(a, b)
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(out, 0, 1) * 0.05
mix += fire_loop(D, seed=4)[:n] * region(vs("breathed") + 0.4, vs("oven") - 0.2) * 0.025
# scene 1: dragon steps on cobbles, paper rustle
for i, k in enumerate(np.arange(0.2, 1.6, 0.45)): add(variant(step('stone', 1.6, i), i), k, 0.12)
add(paper(0.4), 2.0, 0.05)
# scene 2: clonk clonk (cold loaf), loud customers, heavy steps as Gerald squeezes in, "No."
for i, k in enumerate([vs("hated") + 0.75, vs("hated") + 1.1, vs("hated") + 1.45]): add(variant(wood_thud(), i), k, 0.22)
add(crowd(1.0, 'angry', seed=8), vs("hated") + 1.75, 0.16)
for i, k in enumerate(np.arange(vs("hated") + 2.8, vs("no") - 0.1, 0.4)): add(variant(step('wood', 1.8, i), i), k, 0.14)
# scene 3: proud little "ta-da" chime on "Professionally."
add(chime(3, 1319), vs("pro") + 0.3, 0.05)
# scene 4: whoosh into the cold oven, sad trombone-ish boing on "ONE"
add(whoosh(0.5, False), vs("line") + 1.45, 0.06); add(boing(), vs("oneday") + 0.75, 0.07)
# scene 5: fire breath + ding + crowd cheer
a = vs("breathed"); add(whoosh(0.8, True, 5), a + 0.4, 0.09); add(fire_loop(1.7, seed=9) * env(1.7, 0.05, 1.2), a + 0.5, 0.18); add(bell(1568, 1.4), a + 2.3, 0.08)
add(crowd(1.2, 'happy', seed=10), a + 2.6, 0.18); add(pop(), a + 2.75, 0.08)
# scene 6: flour puff, inhale (ah… ah…), SNEEZE → boom, sizzle of the hat
add(cloth(0.4), vs("allergic") + 1.4, 0.06)
add(riser(1.0), SNEEZE1 - 1.0, 0.04); add(impact(0.5), SNEEZE1, 0.16); add(whoosh(0.5, False, 7), SNEEZE1, 0.1); add(fire_loop(1.2, seed=12) * env(1.2, 0.01, 2.5), SNEEZE1 + 0.05, 0.12)
add(bp(np.random.default_rng(13).standard_normal(int(1.5 * SR)), 2500, 8000) * env(1.5, 0.05, 1.8), SNEEZE1 + 0.3, 0.025)   # sizzle
# scene 7: shop bell + door creak + Prim's heels
add(bell(2093, 1.6), vs("door") + 0.05, 0.07); add(bell(2637, 1.4), vs("door") + 0.18, 0.05); add(door_creak(1.0), vs("door") + 0.1, 0.1)
for i, k in enumerate(np.arange(vs("door") + 0.3, vs("door") + 1.5, 0.32)): add(variant(step('wood', 0.7, i + 4), i), k, 0.12)
# scene 8: clank of the oven door, slow "breathing" puffs, boing on "very modern"
add(variant(wood_thud(14), 2), vs("oven") + 1.6, 0.14)
for i, k in enumerate(np.arange(vs("oven") + 2.0, vs("tapped"), 1.96)): add(lp(np.random.default_rng(20 + i).standard_normal(int(0.7 * SR)), 500) * np.sin(np.pi * np.arange(int(0.7 * SR)) / (0.7 * SR)), k, 0.05)
add(boing(), vs("modern") + 1.2, 0.05)
# scene 9: tap tap on the flour sack, flour puff, then silence (music cue) while he winds up
for i, k in enumerate([vs("tapped") + 0.45, vs("tapped") + 0.75]): add(variant(knock(1, 3 + i), i), k, 0.12)
add(cloth(0.5), vs("tapped") + 0.9, 0.06); add(riser(1.2), SNEEZE2 - 1.25, 0.05)
# scene 10: SNEEZE 2 (bigger), poof, chime for five stars
add(impact(0.9), SNEEZE2, 0.2); add(whoosh(0.7, False, 11), SNEEZE2, 0.12); add(fire_loop(1.4, seed=15) * env(1.4, 0.01, 2.2), SNEEZE2 + 0.05, 0.14); add(pop(), SNEEZE2 + 0.55, 0.12)
add(chime(5, 1047), vs("stars") + 0.1, 0.06)
# scene 11-12: happy crowd, chime when the sign pops in
add(crowd(3.0, 'happy', seed=16), S[11]["start"] + 0.2, 0.12); add(chime(4, 1319), vs("stay") + 1.3, 0.05)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
