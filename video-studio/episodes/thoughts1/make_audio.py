"""thoughts1 soundtrack (humor strong, warm turn; real tracks only): the Pixabay comedy track under the funny first half — it cuts out for every
reaction beat (gasp silence) and stops when Dev hears Otis; from Otis's minute on, the piano "Dreaming of Sun". SFX: a "pop" + soft chime when a
thought bubble appears, a record-scratch whoosh on "nice hair", a crowd gasp, school bell, running steps in the hallway, cafeteria murmur."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, 3)
def gaps(*spans): m = np.ones(n); [m.__setitem__(slice(int(a * SR), int(b * SR)), 0) for a, b in spans]; return lp(m, 4)
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=10.0)
quiet = gaps((ve("ring") - 0.1, vs("rule") + 0.2), (ve("pants") - 0.2, vs("floor") - 0.1), (ve("floor") - 0.1, vs("onerule")), (ve("hair") - 0.2, vs("thirty") + 0.6))
mix += co * region(0, vs("hid") - 0.2) * quiet * 0.40
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=30.0)
mix += pi * region(vs("day") - 0.6, D) * 0.33
mix += crowd(D, 'happy', seed=4)[:n] * (region(0, SC[2]["end"]) + region(SC[9]["start"], D)) * 0.015
for k in ["ring", "pants", "floor", "x", "day", "best"]: add(pop(), vs(k) - 0.15, 0.06); add(chime(1, 1760), vs(k) - 0.12, 0.02)
add(whoosh(0.5, False, 7), ve("hair") - 0.2, 0.08); add(impact(0.4, 2), ve("hair") - 0.15, 0.05)
add(bell(1320, 1.2) * 0.6, SC[4]["start"] + 0.05, 0.05)
for i in range(int((SC[5]["end"] - SC[5]["start"]) / 0.22)): add(variant(step('wood', 1.0, i), i), SC[5]["start"] + i * 0.22, 0.12)
add(heartbeat(2, 62), vs("first") + 0.4, 0.03)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("ruin"))
