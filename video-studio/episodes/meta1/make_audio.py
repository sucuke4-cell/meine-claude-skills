"""meta1 soundtrack: the real comedy track (music/, Pixabay) as the "story music" — it stops dead when Juno notices the narrator, skips like a
broken loop at the waving man, and gets muffled + slower while the world fades. Typewriter clicks for the narrator's "said Juno",
whooshes + dizzy boings on every cut, a studio jingle in the wrong video, sad bwomp on the one-line baker. Bed ~11 dB under the voice."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, 3)
def gaps(*spans): m = np.ones(n); [m.__setitem__(slice(int(a * SR), int(b * SR)), 0) for a, b in spans]; return lp(m, 4)
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.7)
quiet = gaps((vs("who") - 0.2, vs("button") - 0.1), (ve("only"), vs("sad") + 0.2), (vs("you") - 0.1, vs("hi")), (vs("stopcut") - 0.05, vs("jump") - 0.1))
street = np.clip(region(0, vs("wrong") + 1.0) + region(vs("fade") - 0.1, D), 0, 1)
fadeK = np.clip((np.arange(n) / SR - vs("fade")) / 6.0, 0, 1)
muffled = lp(co, 900); mix += (co * (1 - fadeK) + muffled * fadeK) * street * quiet * 0.42
mix += music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=30.0) * region(vs("wrong") + 1.0, vs("fade") - 0.1) * 0.35   # the cooking show has its own music
# the waving man's loop: a 0.4 s stutter of the music, three times
st = int(vs("six") * SR); seg = co[st:st + int(0.4 * SR)].copy()
for i in range(3): add(seg * 0.4, vs("six") + 0.1 + i * 0.4, 1.0)
mix += crowd(D, 'happy', seed=3)[:n] * street * 0.02
for at in [c for c in [vs("first"), vs("angrily"), vs("button"), vs("follow"), vs("waving"), vs("bread"), vs("sad"), vs("peace"), vs("watching"), vs("dizzy"), vs("jump"), vs("fade")]]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
for i, at in enumerate([vs("dizzy") + 0.9, vs("dizzy") + 1.6, vs("dizzy") + 2.2]): add(variant(whoosh(0.3, i % 2 == 0, 40 + i), i), at - 0.1, 0.07); add(variant(boing(), i), at + 0.1, 0.04)
def typing(at, nchar, g=0.05):
    for i in range(nchar): add(variant(bp(np.random.default_rng(200 + i).standard_normal(int(0.025 * SR)), 1200, 6000) * env(0.025, 0.001, 120), i), at + i * 0.06, g)
typing(vs("angrily") + 0.05, 18); typing(vs("angrily2") + 0.05, 16); typing(vs("notangry2") + 0.05, 22)
add(variant(knock(1, 3), 1), vs("notangry") + 0.05, 0.08)
add(chime(2, 1568), vs("follow") + 0.2, 0.04); add(pop(), vs("follow") + 1.8, 0.05)
add(tone(220, 0.9, 3, (1, 0.5)) * 0.4, ve("only") + 0.15, 0.04); add(tone(196, 1.0, 3, (1, 0.5)) * 0.4, ve("only") + 0.6, 0.04)   # sad bwomp-bwomp
add(heartbeat(2, 70), vs("you") + 0.2, 0.05); add(chime(1, 2093), vs("hi") + 0.1, 0.04)
add(impact(0.6, 7), vs("stopcut") + 0.05, 0.1)
add(riser(1.0), vs("jump") + 0.5, 0.04); add(whoosh(0.6, True, 9), vs("jump") + 1.45, 0.08)
add(chime(4, 1319), vs("wrong") + 1.1, 0.04)                       # studio jingle
add(magic_rise(1.6), vs("fade") + 0.2, 0.02)
t3 = np.arange(int(0.4 * SR)) / SR; add(bp(np.random.default_rng(13).standard_normal(len(t3)), 700, 5000) * np.abs(np.sin(2 * np.pi * 8 * t3)) * np.exp(-t3 * 3), vs("over") + 0.1, 0.06)   # glitch
add(chime(3, 1319), vs("notangry2") + 1.4, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("notangry2"))
