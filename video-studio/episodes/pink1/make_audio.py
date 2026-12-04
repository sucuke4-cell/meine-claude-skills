"""pink1 soundtrack (music-library rule: real tracks only): the Christmas piano (atlasaudio) is the cosy street and the gold tree; the comedy
track (ikoliks_aj) takes over from "Pink? PINK?!" through the hiding gags and stops dead on "NO!"; a breath of silence, then the piano returns
(Dreaming of Sun) for "she looked across the street" and the pink-pink ending. SFX: wind + soft snow outside, fire crackle inside, a magic
chime when the tree changes colour, a sizzle + smoke on the burned cookies, blanket whoosh, spray-can hiss, a hum that grows as the tree glows."""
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
outside = region(0, SC[2]["end"]) + region(*scene(6)) + region(SC[10]["start"], D)
inside = np.clip(1 - outside, 0, 1)
# --- music ---
xp = music_track('pixabay_atlasaudio_christmas_piano_636516', D, offset=0.0)
mix += xp * region(0, vs("pink") - 0.3) * 0.34
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=3.0)
mix += co * region(vs("pink") + 0.5, vs("no") + 0.05) * 0.38
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=10.0)
mix += pi * region(vs("across") - 0.3, D) * 0.36
# --- beds ---
mix += lp(wind(D, 0.4, 3), 1500)[:n] * outside * 0.05
mix += fire_loop(D, 7)[:n] * inside * 0.03
# --- sfx ---
add(magic_rise(1.2) if 'magic_rise' in globals() else chime(3, 1568), vs("pink") - 0.6, 0.06)
add(chime(3, 1568), vs("pink") - 0.35, 0.06); add(chime(2, 2093), vs("too") - 1.3, 0.05)
sz = bp(np.random.default_rng(3).standard_normal(int(2.0 * SR)), 3000, 9000) * np.linspace(1, 0, int(2.0 * SR)); add(sz, vs("red") + 1.2, 0.03)
for at in [vs("gold"), vs("red"), vs("oops"), vs("pink"), vs("love"), vs("street"), vs("hide"), vs("brighter"), vs("noah")]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(cloth(0.6, 4), SC[7]["start"] + 0.1, 0.08)
hiss = bp(np.random.default_rng(8).standard_normal(int(1.2 * SR)), 4000, 11000); add(hiss, SC[7]["start"] + (SC[7]["end"] - SC[7]["start"]) * 0.5, 0.025)
t8 = np.arange(int((SC[8]["end"] - SC[8]["start"]) * SR)) / SR; hum = np.sin(2 * np.pi * 110 * t8) * (t8 / t8[-1]) ** 2 + 0.5 * np.sin(2 * np.pi * 220.5 * t8) * (t8 / t8[-1]) ** 2; add(hum, SC[8]["start"], 0.04)
add(door_creak(), SC[8]["start"] + 0.3, 0.04) if 'door_creak' in globals() else None
add(impact(0.5, 4), vs("no") + 0.03, 0.08); add(boing(), ve("love") - 0.1, 0.04)
add(heartbeat(2, 70), vs("too") + 0.2, 0.035)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
