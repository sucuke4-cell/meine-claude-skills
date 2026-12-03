"""gifts1 soundtrack (no humor; music-library rule: real tracks only): the piano "Dreaming of Sun" carries the whole story quietly; it fades
to silence for the "3" and for the moment before the number climbs, then comes back as the number rolls to 9,999. The fireplace-piano track
(juliush) under the kitchen time-lapse (its own soft crackle fits the room). SFX: wind + snow outside, hall murmur, needle clicks, paper rustle,
a soft chime per number pop, a rising tick under the counter roll. Bed ~11 dB under the voice."""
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
def gaps(*spans): m = np.ones(n); [m.__setitem__(slice(int(a * SR), int(b * SR)), 0) for a, b in spans]; return lp(m, 2)
pi = music_track('pixabay_leberch_dreaming_of_sun_piano_614717', D, offset=0.0)
quiet = gaps((vs("three") - 0.4, vs("whatever")), (vs("climb") - 0.2, vs("climb") + 0.6))
mix += pi * (1 - region(vs("nights") - 0.3, vs("courier") - 0.2)) * quiet * 0.32
fp = music_track('pixabay_juliush_fireplace_piano_10454', D, offset=5.0)
mix += fp * region(vs("nights") - 0.3, vs("courier") - 0.2) * 0.28
street = region(0, SC[2]["end"]) + region(SC[11]["start"], D)
mix += lp(wind(D, 0.4, 5), 1600)[:n] * street * 0.04
hall = region(SC[3]["start"], SC[4]["end"]) + region(SC[6]["start"], SC[9]["end"])
mix += crowd(D, 'happy', seed=9)[:n] * hall * quiet * 0.012
# number pops
for at in [0.35, vs("notprice") + 0.25, vs("flowers") + 1.6, vs("soup") + 1.0]: add(chime(1, 1568), at, 0.03)
add(tone(196, 1.4, 2.5, (1, 0.3)), vs("three") - 0.05, 0.05)
# counter roll: ticks getting faster, then a warm chord on 9,999
c0 = vs("climb") + 0.6; c1 = SC[7]["end"]; tt = c0
while tt < c1: k = (tt - c0) / (c1 - c0); add(clock_tick(int(tt * 100)), tt, 0.03 + 0.03 * k); tt += 0.22 - 0.17 * k
add(chime(4, 1047), c1, 0.05); add(magic_rise(1.2), c1 - 1.2, 0.015)
# kitchen: needle clicks + paper
for i in range(int((vs("courier") - vs("nights")) / 0.35)): add(variant(clock_tick(300 + i), i, 0.08), vs("nights") + 0.2 + i * 0.35, 0.025)
add(paper(0.6, 3), vs("sock") - 0.6, 0.06); add(paper(0.5, 4), vs("note") + 2.0, 0.05)
add(heartbeat(2, 64), vs("nobody") - 0.3, 0.03)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("best"))
