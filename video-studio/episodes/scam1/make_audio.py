"""scam1 soundtrack: REAL tracks from video-studio/music (user's Pixabay downloads): comedy track for the call, Bollywood for hours 2–3 and
the street-dance finale, phonk for the boss storming in. Silence after every punchline (storytime-comedy). Foley: dial beep, keyboards,
office murmur + fans, parrot squawk, chai pour, cheers clink, phone buzz, door slam, record scratch, the big boom on "$20,000", payment chime.
Rules: SFX on visible actions, variants for repeats, bed ~11 dB under the voice (mixdown), ambience low."""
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
def boom(at, g=0.16, seed=1):
    t_ = np.arange(int(1.4 * SR)) / SR; sub = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t_ * 1.6) + 38) / SR) * np.exp(-t_ * 2.4)
    add(np.tanh(1.8 * sub), at, g); add(variant(impact(0.5, seed), seed), at, g * 0.5)
# ---------- music (real tracks) ----------
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.7)
bo = music_track('pixabay_ikoliks_aj_bollywood_319534', D, offset=8.0)
ph = music_track('pixabay_sub_clair_phonk_606923', D, offset=0.0)
quiet = gaps((ve("toaster"), vs("sir") - 0.05), (ve("isrecipe"), vs("cards") - 0.1), (ve("bday"), vs("refund") - 0.1), (ve("twenty") - 0.2, vs("refundyou") - 0.2), (ve("manager"), vs("satdown") - 0.1), (ve("raju"), vs("quit") - 0.2))
mix += co * np.clip(region(0, vs("hour2") - 0.1) + region(vs("end") - 0.1, vs("quit") - 0.2), 0, 1) * quiet * 0.42
mix += bo * np.clip(region(vs("hour2") - 0.1, vs("hour4") - 0.2), 0, 1) * quiet * 0.40
mix += ph * np.clip(region(vs("hour4") - 0.1, vs("manager") - 0.1), 0, 1) * 0.50
mix += music_track('pixabay_ikoliks_aj_bollywood_319534', D, offset=40.0) * np.clip(region(vs("quit") + 1.8, vs("tip") - 0.2), 0, 1) * 0.62   # the dance: a big, bright part of the track
mix += co * np.clip(region(vs("tip") - 0.2, D), 0, 1) * 0.3
# ---------- beds ----------
office = np.clip(region(0, vs("finally") - 0.1) + region(vs("office") + 1.6, vs("toaster")) + region(vs("sir"), vs("recipe")) + region(vs("isrecipe"), vs("back")) + region(vs("read") + 1.0, vs("cracker"))
                 + region(vs("whycracker"), vs("photo")) + region(vs("bday"), vs("refundyou")) + region(vs("hour2"), vs("cheers")) + region(vs("cheers2"), vs("beta")) + region(vs("nomummy"), vs("marry")) + region(vs("hour4"), vs("manager")) + region(vs("satdown"), vs("goodboy")) + region(vs("raju"), vs("quit")), 0, 1)
mix += crowd(D, 'happy', seed=4)[:n] * office * 0.02
t_all = np.arange(n) / SR; mix += lp(np.random.default_rng(3).standard_normal(n), 180) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t_all)) * office * 0.01   # ceiling fans
for i, k in enumerate(np.arange(0.2, D - 6, 0.23)):   # keyboards (only audible in office shots)
    if office[min(n - 1, int(k * SR))] > 0.5 and (i * 7) % 5 < 3: add(variant(bp(np.random.default_rng(100 + i).standard_normal(int(0.03 * SR)), 1500, 7000) * env(0.03, 0.001, 90), i), k, 0.02)
street = np.clip(region(vs("office") - 0.1, vs("office") + 1.6) + region(vs("quit"), vs("tip") - 0.2), 0, 1)
mix += crowd(D, 'happy', seed=9)[:n] * street * 0.05
for i, k in enumerate([vs("office") + 0.3, vs("office") + 1.1, vs("quit") + 0.6]):   # taxi horns
    tt = np.arange(int(0.35 * SR)) / SR; add(np.tanh(3 * np.sin(2 * np.pi * (420 + 60 * i) * tt)) * env(0.35, 0.01, 3) * 0.3, k, 0.04)
# ---------- SFX ----------
tt = np.arange(int(0.18 * SR)) / SR; beep = np.sin(2 * np.pi * 440 * tt) * 0.4
add(beep, 0.0, 0.04)
add(chime(2, 1568), vs("office") + 3.6, 0.04)                                  # freeze frame "Steve #14"
add(variant(boing(), 1), vs("toaster") + 1.6, 0.04); add(pop(), vs("toaster") + 2.2, 0.04)       # toaster reveal
boom(vs("hack") + 0.05, 0.12, 3)
add(chime(1, 2093), vs("recipe") + 0.6, 0.03); add(chime(1, 1760), vs("recipe") + 1.2, 0.03)
add(tone(220, 0.8, 4, (1, 0.5)) * 0.4, ve("isrecipe") + 0.1, 0.03)                      # sad bwomp
for i in range(12): add(variant(paper(0.15, 20 + i), i), vs("read") + 0.2 + i * 0.16, 0.025)   # reading the back of the card (fast-forward)
add(riser(1.4), vs("read") + 0.3, 0.02)
def squawk(at, seed=0):
    t2 = np.arange(int(0.28 * SR)) / SR; f = 1800 + 900 * np.sin(2 * np.pi * 9 * t2); s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(0.28, 0.005, 6)
    add(bp(s, 900, 5000) * 0.6, at, 0.05)
squawk(vs("cracker") - 0.3); squawk(vs("cracker") + 1.4, 1)
add(chime(3, 1319), vs("bday") + 0.1, 0.04)
for i in range(5): add(variant(bp(np.random.default_rng(40 + i).standard_normal(int(0.03 * SR)), 1500, 7000) * env(0.03, 0.001, 90), i), vs("refund") + 2.0 + i * 0.12, 0.05)
add(variant(bp(np.random.default_rng(50).standard_normal(int(0.03 * SR)), 1500, 7000) * env(0.03, 0.001, 90), 9), vs("twenty") - 0.35, 0.07)   # the one zero too many
boom(vs("twenty"), 0.2, 5); add(impact(1.0, 6), vs("twenty") + 0.02, 0.1)
add(water_lap(1.2, 7) * env(1.2, 0.1, 2), vs("chai") + 0.4, 0.05); add(water_lap(1.0, 8) * env(1.0, 0.1, 2), vs("cheers") - 0.6, 0.05)   # chai + tea pour
add(glass_clink(9) * 0.5, ve("cheers") + 0.05, 0.05); add(glass_clink(10) * 0.5, ve("cheers2") + 0.05, 0.05)
tt = np.arange(int(1.2 * SR)) / SR; buzz = np.sin(2 * np.pi * 160 * tt) * (np.sin(2 * np.pi * 2.5 * tt) > 0) * 0.6
add(buzz, vs("hour3") + 0.9, 0.05)
add(door_slam(11), vs("hour4") - 0.05, 0.12); add(whoosh(0.6, True, 12), vs("hour4") + 0.6, 0.04)
for i, k in enumerate(np.arange(vs("hour4") + 0.2, vs("manager") - 0.3, 0.55)): add(variant(step('wood', 1.2, i), i), k, 0.08)
t3 = np.arange(int(0.5 * SR)) / SR; scratch = bp(np.random.default_rng(13).standard_normal(len(t3)), 700, 4000) * np.abs(np.sin(2 * np.pi * 3.5 * t3)) * np.exp(-t3 * 2)
add(scratch, vs("manager") - 0.35, 0.08)
boom(vs("manager") + 1.6, 0.12, 14); add(wood_thud(15), vs("satdown") + 0.2, 0.1)
add(tone(523, 0.3, 8) * 0.3, vs("satdown") + 1.6, 0.04)                               # TV pause blip
add(chime(5, 1047), vs("end") + 0.4, 0.05); add(coins(6, 16), vs("end") + 0.6, 0.04)  # payment sent
add(chime(3, 1568), vs("raju") + 0.8, 0.04)
add(whoosh(0.5, True, 17), vs("quit") - 0.1, 0.05)
add(crowd(3.0, 'happy', seed=18) * env(3.0, 0.3, 0.6), vs("quit") + 2.4, 0.08)        # street cheers at the dance
add(chime(3, 1319), vs("question") + 0.4, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
