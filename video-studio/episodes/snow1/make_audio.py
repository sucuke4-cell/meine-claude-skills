"""snow1 soundtrack (humor a bit; real tracks only): the fireplace-piano (juliush) under the cosy first half (building the snowmen, falling over,
the wave); the comedy track only as a short sting under the push-ups; music stops when the lights spark — wind + a low drum-like heartbeat
under Wobbles' run; the piano "Dreaming of Sun" from "When the fire truck came" to the end. SFX: wind, crackle of the porch fire (low, ~8 dB
under the voice), spark zaps, knocks, the fire bell, a siren far away, plop of the falling snowman, the arm whoosh, a sizzle when he dives."""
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
fp = music_track('pixabay_juliush_fireplace_piano_10454', D, offset=12.0)
mix += fp * (region(0, vs("pushups") - 0.1) + region(vs("new") - 0.3, vs("wind") + 2.0)) * 0.30
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=20.0)
mix += co * region(vs("pushups") - 0.1, vs("new") - 0.3) * 0.34
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=40.0)
mix += pi * region(vs("truck") - 0.4, D) * 0.34
mix += lp(wind(D, 0.5, 3), 1800)[:n] * 0.04 + lp(wind(D, 1.0, 5), 1500)[:n] * region(vs("wind"), vs("truck")) * 0.06
ign = vs("wind") + 3.4; mix += fire_loop(D, 9)[:n] * region(ign, vs("threw") + 1.7) * 0.03
for i, at in enumerate([vs("wind") + 2.6, vs("wind") + 2.85, vs("wind") + 3.2]): add(bp(np.random.default_rng(40 + i).standard_normal(int(0.12 * SR)), 2500, 9000) * env(0.12, 0.001, 30), at, 0.08)
add(heartbeat(6, 88), vs("didnt") - 0.2, 0.04)
for i in range(6): add(variant(knock(1, i), i), vs("doors") + 0.2 + i * 0.22, 0.09)
for i in range(5): add(bell(1046, 1.4) * 0.8, vs("doors") + 1.8 + i * 0.35, 0.08)
t2 = np.arange(int(1.6 * SR)) / SR; sizzle = bp(np.random.default_rng(7).standard_normal(len(t2)), 3000, 9000) * np.exp(-t2 * 1.4); add(sizzle, vs("threw") + 1.5, 0.06)
t3 = np.arange(int(3.0 * SR)) / SR; siren = np.sin(2 * np.pi * np.cumsum(700 + 220 * np.sin(2 * np.pi * 0.6 * t3)) / SR) * np.minimum(1, t3 / 1.5); add(lp(siren, 2500), vs("truck") - 0.2, 0.015)
add(wood_thud(3), vs("woke") + 2.3, 0.08); add(wood_thud(4), vs("woke") + 4.2, 0.08)
add(whoosh(0.5, True, 21), vs("wave") + 2.6, 0.07); add(pop(), vs("head") + 0.55, 0.08); add(boing(), vs("head") + 0.9, 0.04)
add(chime(3, 1319), vs("morning") + 0.4, 0.03)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
