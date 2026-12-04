"""party1 soundtrack (music-library rule: real tracks only): the Pixabay comedy track is the party in the street (loud, muffled when we cut to
the lonely court); the court gets only rain/night air + ball bounces so "huss huss huss" sits in near silence; the phonk track (sub_clair) hits
on "Benny got the ball" and carries the 5-vs-1 game until the dunk; a dead stop at 21-0, the comedy track returns at the party, cuts out
completely for the beat before "Seriously?". SFX: ball bounces on court/wood, whooshes on cuts, crowd in the arena, impact on the dunk, snores."""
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
party = region(*scene(1)) + region(*scene(2)) + region(vs("bro") - 0.1, vs("cant") - 0.08)
court = region(*scene(3)) + region(*scene(4)) + region(vs("cant") - 0.08, SC[6]["end"])
arena = region(SC[7]["start"], SC[10]["end"])
# --- music ---
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=0.0)
mix += co * party * 0.42 + lp(co, 500) * court * 0.10          # muffled party far away while Benny trains
mix += co * region(vs("first") - 0.2, vs("first") + 1.3) * 0.38   # the party again … then silence before "Seriously?"
ph = music_track('pixabay_sub_clair_phonk_606923', D, offset=4.0)
mix += ph * region(vs("ball") - 0.1, ve("huss3") + 0.15) * 0.36
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=6.0)
mix += pi * region(vs("nights") - 0.2, SC[6]["end"]) * 0.22      # the training montage, rain
mix += co * region(vs("you") - 0.2, D) * 0.30
# --- beds ---
mix += crowd(D, 'happy', 4)[:n] * (party * 0.05 + arena * 0.06)
mix += rain_loop(D, 6)[:n] * region(*scene(6)) * 0.06
mix += lp(wind(D, 0.3, 5), 900)[:n] * court * 0.03
# --- sfx ---
def bounces(a, b, rate, g, src=None):
    k = 0; t = a
    while t < b: add(variant(wood_thud(), k), t, g); t += rate; k += 1
bounces(SC[3]["start"] + 0.3, SC[4]["end"], 60 / 115, 0.07)
bounces(vs("cant"), SC[6]["end"], 0.4, 0.06)
bounces(SC[9]["start"], vs("huss3") + 0.6, 0.35, 0.07)
for at in [vs("grandma"), vs("dog"), vs("except"), vs("meme"), vs("bro"), vs("cant"), vs("game"), vs("ball"), vs("players"), vs("here"), vs("five")]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(impact(0.7, 3), ve("huss3") + 0.1, 0.12); add(riser(1.2), ve("huss3") - 1.1, 0.04)
add(crowd(2.5, 'happy', 9)[: int(2.5 * SR)] * 3, ve("huss3") + 0.15, 0.15)
add(chime(2, 1046), vs("won") + 0.25, 0.04)
add(boing(), vs("dog") + 0.8, 0.04)
for i in range(3): add(lp(np.random.default_rng(i).standard_normal(int(1.0 * SR)), 300) * np.sin(np.linspace(0, np.pi, int(1.0 * SR))), vs("asleep") + 0.3 + i * 1.3, 0.12)
for i in range(2): add(lp(np.random.default_rng(9 + i).standard_normal(int(1.0 * SR)), 300) * np.sin(np.linspace(0, np.pi, int(1.0 * SR))), vs("first") + 1.5 + i * 1.3, 0.12)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
