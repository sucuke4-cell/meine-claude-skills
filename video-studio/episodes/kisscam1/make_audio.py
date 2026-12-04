"""kisscam1 soundtrack (music-library rule: real tracks only): arena crowd bed all through the arena scenes; the comedy track (ikoliks_aj)
carries the set-up; the Bollywood track (ikoliks_aj) kicks in when the kiss cam starts hunting Gary (duck / nachos / mascot / toilet line /
hot dogs) and stops dead on "How is it DOING this?!"; silence + heartbeat while he leans in; a crowd roar + record-stop on grandma; the piano
(leberch) for Noor's kiss and the ending. SFX: arena horn, organ-style chime on KISS CAM, whooshes, a crunch for the nachos, boing for the mascot."""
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
hall = region(*scene(7)) + region(*scene(8)); arena = np.clip(1 - hall, 0, 1)
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=0.0); mix += co * region(0, vs("kisscam") - 0.1) * 0.36
bo = music_track('pixabay_ikoliks_aj_bollywood_319534', D, offset=6.0); mix += bo * region(vs("kisscam") + 0.6, vs("how") + 0.05) * 0.34
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=20.0); mix += pi * region(vs("waiting") - 0.3, D) * 0.34
mix += crowd(D, 'happy', 4)[:n] * arena * 0.07 + lp(crowd(D, 'happy', 8), 600)[:n] * hall * 0.04
add(crowd(3.0, 'happy', 11)[: int(3 * SR)] * 3, vs("grandma") + 1.15, 0.18); add(impact(0.5, 6), vs("grandma") + 1.15, 0.08)
add(chime(3, 1568), vs("kisscam") - 0.05, 0.05); add(chime(2, 1976), vs("kisscam") + 0.3, 0.05)
for at in [vs("found"), vs("date"), vs("please"), vs("ducked"), vs("nachos"), vs("mascot"), vs("followed"), vs("how"), vs("waiting")]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(pop(), vs("nachos") + 0.5, 0.06); add(boing(), vs("mascot") + 0.7, 0.06)
add(heartbeat(3, 80), vs("gaveup") + 1.4, 0.05)
add(pop(), vs("waiting") + 2.0, 0.05); add(chime(3, 2093), vs("waiting") + 2.05, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
