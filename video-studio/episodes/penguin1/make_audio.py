"""penguin1 soundtrack (music-library rule: real tracks only): the comedy track (ikoliks_aj) is busy Iceholm — the commute, the office,
everyone chasing Ozzie — and cuts out dead on "he stopped" for two beats of wind; it comes back softer for the chasers; from "He walked
through the storm" the piano "Dreaming of Sun" (leberch) carries the walk, the valley and the ending. SFX: sea + gulls-free wind bed,
belly-slide swooshes, office stamps, the BONK pile-up, a howling storm, total silence (just a soft breath of wind) in the valley."""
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
def scene(i): return SC[i]["start"], SC[i]["end"]
stopT = vs("stopped") + 1.3
# --- music ---
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=8.0)
mix += co * region(0, stopT) * 0.40 + co * region(SC[6]["start"], SC[8]["end"]) * 0.26
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=0.0)
mix += pi * region(vs("storm") - 0.4, D) * 0.34
# --- beds ---
town = region(0, SC[8]["end"]) - region(*scene(3)); town = np.clip(town, 0, 1)
mix += lp(wind(D, 0.4, 3), 1200)[:n] * town * 0.05 + water_lap(D, 5)[:n] * region(0, SC[2]["end"]) * 0.05
mix += wind(D, 2.0, 9)[:n] * region(vs("storm") - 0.3, vs("storm") + VO["storm"]["dur"] * 0.36) * 0.10
mix += lp(wind(D, 0.25, 11), 600)[:n] * region(SC[10]["start"], D) * 0.035
# --- sfx ---
for i in range(10): add(variant(whoosh(0.5, False, 40 + i), i), SC[1]["start"] + 0.2 + i * 0.6, 0.03)
for i in range(int((SC[3]["end"] - SC[3]["start"]) / 0.45)): add(variant(knock(), i), SC[3]["start"] + i * 0.45, 0.04)
add(impact(0.6, 3), stopT + 0.35, 0.10); add(boing(), stopT + 0.5, 0.05); add(pop(), stopT + 0.7, 0.04)
for at in [vs("meeting"), vs("scarf"), vs("dreams")]: add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(cloth(0.5, 3), vs("scarf") + 1.1, 0.08)
for i in range(int((SC[8]["end"] - SC[6]["start"]) / 0.33)): add(variant(step(), i) if 'step' in globals() else variant(knock(), i), SC[6]["start"] + i * 0.33, 0.02)
add(chime(3, 1319), vs("nothing") + 1.0, 0.03)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
