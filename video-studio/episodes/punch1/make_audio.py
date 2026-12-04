"""punch1 soundtrack (music-library rule: real tracks only; humor none → only soft piano): "Dreaming of Sun" (leberch) for the lonely
days, "Rain on Window" (turning_pages) for the night with Mister Bobo, the warm fireplace piano (juliush) from the moment Grandpa Rufus sits
down until the end. SFX: jungle day bed (wind in leaves), crickets at night, a soft thud when Tilly is pushed, footsteps in the grass."""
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
def region(a, b): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, 2)
def scene(i): return SC[i]["start"], SC[i]["end"]
nightR = region(*scene(5))
# --- music ---
a = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=0.0); mix += a * region(0, SC[5]["start"] + 0.3) * 0.30
b = music_track('pixabay_turning_pages_rain_on_window_595238', D, offset=4.0); mix += b * nightR * 0.30
c = music_track('pixabay_juliush_fireplace_piano_10454', D, offset=0.0); mix += c * region(SC[6]["start"] - 0.2, D) * 0.32
# --- beds ---
mix += lp(wind(D, 0.35, 4), 2500)[:n] * (1 - nightR) * 0.04
mix += forest_night(D, 6)[:n] * nightR * 0.06 if 'forest_night' in globals() else 0
# --- sfx ---
push = vs("tried") + 1.9; add(wood_thud(), push + 0.3, 0.08); add(cloth(0.3, 2), push + 0.1, 0.05)
for i in range(6): add(variant(cloth(0.15, 7), i), SC[6]["start"] + 0.8 + i * 0.45, 0.02)
for i in range(5): add(variant(cloth(0.15, 9), i), SC[12]["start"] + 0.1 + i * 0.32, 0.02)
add(chime(2, 1046), vs("knew") + 1.3, 0.03)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
