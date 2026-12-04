"""mars1 soundtrack (music-library rule: real tracks only): the phonk track (sub_clair) is the hype stream intro; the comedy track
(ikoliks_aj) carries the disasters; it drops out for the glitchy NO SIGNAL moment (static noise) and stops when the camera zooms out — then
backyard birds, a screen door, and Grandma; the comedy track comes back for the walk to dinner. SFX: wind/sand, static, whooshes, ring-light
thud, snack-box tumble, an alien "bloop", the screen door."""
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
nosig = (vs("storm") + 0.9, SC[5]["end"]); zoom = vs("zoom") + 0.6
ph = music_track('pixabay_sub_clair_phonk_606923', D, offset=2.0); mix += ph * region(0, vs("five") + 0.3) * 0.34
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.0); mix += co * (region(vs("five") + 0.2, nosig[0]) + region(nosig[1], zoom)) * 0.36 + co * region(vs("you") - 0.4, D) * 0.30
mix += wind(D, 0.6, 3)[:n] * region(0, zoom) * 0.05 + wind(D, 2.2, 7)[:n] * region(SC[5]["start"], SC[5]["end"]) * 0.07
st = bp(np.random.default_rng(4).standard_normal(int((nosig[1] - nosig[0]) * SR)), 800, 9000); add(st, nosig[0], 0.05)
for at in [vs("five"), vs("ring"), vs("snacks"), vs("alien"), vs("more"), vs("dinner")]: add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(wood_thud(), vs("ring") + 0.9, 0.07); for_ = [add(variant(wood_thud(), i), vs("snacks") + 0.4 + i * 0.3, 0.03) for i in range(5)]
t2 = np.arange(int(0.4 * SR)) / SR; bloop = np.sin(2 * np.pi * (300 + 900 * t2) * t2) * np.exp(-t2 * 6); add(bloop, vs("alien") + 0.2, 0.06); add(bloop, vs("alien") + 0.6, 0.05)
add(riser(1.4), zoom - 1.2, 0.03); add(door_creak(), vs("dinner") - 0.3, 0.05)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
