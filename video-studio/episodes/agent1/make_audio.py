"""agent1 soundtrack (music-library rule: real tracks only): the phonk track (sub_clair) is the "cool spy" music for the candidates — and
stops dead on every fail (BONK, ACHOO, CLANG); the comedy track (ikoliks_aj) carries Mrs. Tilda's quiet perfect run; the phonk returns full
on "Agent Double-O-One. Retired." SFX: bonk + stars, alarm siren, net whoosh, clang, coffee catch pop, safe click + creak, gold shimmer."""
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
hit1, sneeze, clang = vs("test1") + 2.3, vs("test2") + 1.7, vs("test3") + 1.6
ph = music_track('pixabay_sub_clair_phonk_606923', D, offset=0.0)
mix += ph * (region(0, hit1) + region(vs("test2") - 0.1, sneeze) + region(vs("test3") - 0.1, clang)) * 0.36 + ph * region(vs("retired") + 0.05, D) * 0.40
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=12.0); mix += co * region(vs("nobody") - 0.2, vs("who") - 0.1) * 0.34
add(impact(0.6, 3), hit1, 0.1); add(boing(), hit1 + 0.1, 0.06); add(chime(3, 2093), hit1 + 0.3, 0.03)
t2 = np.arange(int(2.5 * SR)) / SR; siren = np.sin(2 * np.pi * (700 + 250 * np.sign(np.sin(2 * np.pi * 3 * t2))) * t2) * 0.5; add(siren, sneeze + 0.15, 0.035); add(whoosh(0.5, False, 9), sneeze + 0.2, 0.06)
add(sum(tone(f, 1.0, 5, (1, 0.3)) for f in (880, 1320, 2210)) * 0.5, clang, 0.08); add(boing(), clang + 0.25, 0.05)
for at in [vs("test1"), vs("test2"), vs("test3"), vs("next"), vs("mopped"), vs("coffee"), vs("safe"), vs("who")]: add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.12, 0.05)
add(pop(), vs("coffee") + 0.95, 0.06); add(variant(knock(), 3), vs("safe") + 1.4, 0.08); add(door_creak(), vs("safe") + 1.5, 0.05); add(chime(4, 1568), vs("safe") + 1.7, 0.04)
add(impact(0.4, 8), vs("retired") + 0.05, 0.07)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("you"))
