"""tome1 soundtrack: a soft magic/orchestral bed (music.render_music + foley.magic — moods, not a genre imitation) for the ceremony and the
night library, the real comedy track (music/, Pixabay) for the comedy beats (exam, guild, ending). Silence on "Kit got… nothing", "A broom?",
"No." ×3. Foley: book flutters, gasps, footsteps, broom swish, the CHOMP, fire whoosh → GULP → BURP, ink splash, quill scratch for the
book writing. Bed ~11 dB under the voice."""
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
def region(a, b): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, 3)
cues = [(0, "hope"), (vs("nothing") - 0.1, "silence"), (vs("golden") - 0.1, "hope"), (vs("night") - 0.2, "mystery"), (vs("broomq") - 0.1, "silence"), (vs("shelf") - 0.1, "mystery"),
        (vs("fire") - 0.1, "action"), (vs("ran") + 2.2, "silence"), (vs("exam") - 0.1, "silence"), (vs("archmage") - 0.15, "warm"), (vs("word") - 0.2, "mystery"), (vs("hungry") - 0.1, "silence"), (vs("question") - 0.1, "hope")]
mix += render_music(cues, D) * 0.15
mix += key(magic(D, seed=4), 2)[:n] * np.clip(region(0, vs("nothing") - 0.1) + region(vs("golden"), vs("night") - 0.2), 0, 1) * 0.22
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.7)
mix += co * np.clip(region(vs("ran") + 2.2, vs("eats") - 0.1) + region(vs("brask") - 0.1, vs("archmage") - 0.15) + region(vs("question") - 0.1, D), 0, 1) * 0.4
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(region(0, vs("night") - 0.2) + region(vs("question") - 0.1, D), 0, 1) * 0.025
mix += forest_night(D, seed=5)[:n] * np.clip(region(vs("night"), vs("exam") - 0.1) + region(vs("word") - 0.2, vs("question") - 0.1), 0, 1) * 0.02
for i, k in enumerate(np.arange(0.2, vs("books") + 2.5, 0.35)): add(variant(paper(0.18, 60 + i), i), k, 0.03)   # book flutters
add(whoosh(0.4, True, 2), 1.4, 0.05); add(tone(220, 0.8, 4, (1, 0.5)) * 0.4, vs("nothing") + 0.9, 0.04)
add(chime(5, 1047), vs("golden") + 1.3, 0.05); add(bp(np.random.default_rng(70).standard_normal(int(0.8 * SR)), 300, 2500) * env(0.8, 0.08, 4), vs("golden") + 0.7, 0.05)   # gasp
add(door_creak(1.2), vs("night") + 0.3, 0.05)
for i, k in enumerate(np.arange(vs("night") + 0.8, vs("handover"), 0.5)): add(variant(step('stone', 0.6, i), i), k, 0.06)
add(whoosh(0.35, True, 8), vs("broom") + 0.2, 0.06)
for i, k in enumerate(np.arange(vs("shelf") + 1.2, vs("shelf") + 3.0, 0.16)): add(variant(paper(0.08, 80 + i), i), k, 0.04)   # the book scuttling
bite = vs("shelf") + 3.4; add(bp(np.random.default_rng(90).standard_normal(int(0.12 * SR)), 600, 4000) * env(0.12, 0.002, 25), bite, 0.15); add(impact(0.5, 91), bite, 0.08)
fT = vs("fire") + 1.2; eatT = fT + 0.9
add(fire_loop(1.6, 3) * env(1.6, 0.1, 1.2), fT - 0.6, 0.06); add(whoosh(0.8, True, 12), fT - 0.6, 0.07)
t_ = np.arange(int(0.5 * SR)) / SR; gulp = lp(np.sin(2 * np.pi * np.cumsum(220 - 160 * t_ / 0.5) / SR), 900) * env(0.5, 0.01, 5); add(gulp, eatT, 0.16); add(impact(0.8, 13), eatT, 0.12)
t2 = np.arange(int(0.7 * SR)) / SR; burp = lp(np.sign(np.sin(2 * np.pi * np.cumsum(95 + 25 * np.sin(2 * np.pi * 11 * t2)) / SR)), 700) * env(0.7, 0.02, 3)
add(burp, vs("ran") + 1.6, 0.12)
for i, k in enumerate(np.arange(vs("ran") + 2.0, vs("ran") + 3.0, 0.18)): add(variant(step('stone', 1.0, 20 + i), i), k, 0.06)
for i, x in enumerate([vs("no"), vs("no2"), vs("notever")]): add(variant(wood_thud(30 + i), i), x + 0.05, 0.1)   # gavel
add(chime(3, 1319), vs("welcome") + 0.4, 0.05); add(pop(), vs("deal") + 0.4, 0.06); add(impact(0.4, 40), vs("deal") + 0.42, 0.06)
for i, k in enumerate(np.arange(vs("word") + 1.0, vs("word") + 2.4, 0.09)): add(variant(bp(np.random.default_rng(300 + i).standard_normal(int(0.05 * SR)), 2000, 8000) * env(0.05, 0.002, 40), i), k, 0.03)   # quill
for i, k in enumerate(np.arange(vs("hungry") + 0.3, vs("hungry") + 1.0, 0.09)): add(variant(bp(np.random.default_rng(400 + i).standard_normal(int(0.05 * SR)), 2000, 8000) * env(0.05, 0.002, 40), i), k, 0.03)
add(heartbeat(2, 90), vs("hungry") + 0.9, 0.06); add(chime(3, 1319), vs("question") + 0.4, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
