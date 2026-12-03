"""pets1 soundtrack (music-library rule: real tracks only): the Pixabay comedy track carries the funny pet montage and stops dead when
Barnaby gets up ("But Barnaby didn't tell a joke."); after a breath of silence the piano "Dreaming of Sun" carries the goodbye and the ending.
SFX: wind + snow bed outside, crackling fire inside, the clock-tower bell at midnight (and once at one o'clock), a record-scratch-style
whoosh on the comedy cuts, a cartoon squeak on "SQUIRREL!", a bubble on the goldfish, wheel rattle under the hamster. Bed ~11 dB under the voice."""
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
def scene(i): return SC[i]["start"], SC[i]["end"]
street = sum(region(*scene(i)) for i in (1, 2, 4, 9)) + region(vs("quiet") + 2.4, SC[13]["end"] - 1.4)
inside = np.clip(1 - street, 0, 1)
# --- music ---
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=2.0)
comedy = region(vs("toby") - 0.3, vs("joke") - 0.05) * gaps((ve("bell") - 0.4, ve("bell") + 0.9), (ve("pillow"), vs("duchess") + 0.3), (vs("forgot") - 0.3, ve("forgot") + 0.2))
mix += co * comedy * 0.40
intro = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=0.0)
mix += intro * region(0, vs("toby") - 0.2) * 0.30
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=18.0)
mix += pi * region(vs("walk") - 0.9, D) * 0.34
# --- beds ---
mix += lp(wind(D, 0.5, 3), 1800)[:n] * street * 0.05
mix += fire_loop(D, 7)[:n] * inside * 0.035
# --- sfx ---
add(bell(523, 3.0), ve("bell") + 0.2, 0.22); add(bell(392, 3.0), ve("bell") + 0.75, 0.16)
add(bell(392, 2.5), SC[13]["end"] - 1.35, 0.12)
for i in range(3): add(clock_tick(i), vs("bell") + 0.1 + i * 0.5, 0.06)
for at in [vs("rule"), vs("toby"), vs("insult"), vs("dyes"), vs("cookies"), vs("important"), vs("three"), vs("love"), vs("turn")]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(impact(0.5, 3), vs("duchess") - 0.02, 0.07)
add(boing(), ve("dyes") - 0.2, 0.05); add(pop(), ve("cookies") + 0.12, 0.08)
add(chime(2, 1319), vs("forgot") - 0.2, 0.03)
t2 = np.arange(int(0.5 * SR)) / SR; bub = np.sin(2 * np.pi * (400 + 900 * t2) * t2) * np.exp(-t2 * 9); add(bub, vs("forgot") + 0.05, 0.05)
rattle = bp(np.random.default_rng(5).standard_normal(int((SC[8]["end"] - SC[8]["start"]) * SR)), 2000, 7000) * (0.5 + 0.5 * np.abs(np.sin(np.arange(int((SC[8]["end"] - SC[8]["start"]) * SR)) / SR * 30)))
add(rattle, SC[8]["start"], 0.015)
add(variant(boing(), 3), vs("love") + 1.8, 0.06); add(whoosh(0.4, False, 31), vs("love") + 2.1, 0.06)
add(heartbeat(2, 60), vs("next") + 0.3, 0.035)
add(cloth(0.5, 4), vs("quiet") - 0.1, 0.05)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
