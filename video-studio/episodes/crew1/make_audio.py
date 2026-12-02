"""crew1 soundtrack: REAL tracks from music/ — the comedy track for Jonas's story, the real phonk for every "Klärung" (hook circle, the kiosk
stand-off: it gets louder on "Alle waren bereit"), dead silence on "Stille." Foley: street, döner grill, scissors at the barber, handshake slaps,
laptop click, crowd "ohhh", the impact on the Excel sheet. Bed ~11 dB under the voice."""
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
ph = music_track('pixabay_sub_clair_phonk_606923', D); co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.7)
mix += ph * np.clip(region(0, vs("jonas") - 0.1), 0, 1) * 0.32
mix += co * np.clip(region(vs("jonas") - 0.1, vs("kiosk") - 0.15) + region(vs("genie") - 0.1, D), 0, 1) * 0.42
louder = np.clip((np.arange(n) / SR - vs("bereit")) / 1.5, 0, 1)
mix += ph * np.clip(region(vs("kiosk") - 0.15, vs("excel") + 0.9), 0, 1) * (0.3 + 0.35 * louder)
mix += crowd(D, 'happy', seed=3)[:n] * 0.02
add(lp(np.random.default_rng(4).standard_normal(int(D * SR)), 1800) * 0.3, 0, 0.01)   # city hum
for i, k in enumerate(np.arange(vs("schnitt") + 0.5, vs("nicht"), 0.18)): add(variant(bp(np.random.default_rng(10 + i).standard_normal(int(0.04 * SR)), 3000, 9000) * env(0.04, 0.001, 60), i), k, 0.05)   # scissors
add(tone(220, 0.9, 3, (1, 0.5)) * 0.4, vs("nicht") + 1.2, 0.04)
hs = vs("hand") + 0.4
for i in range(6): add(variant(bp(np.random.default_rng(30 + i).standard_normal(int(0.06 * SR)), 800, 5000) * env(0.06, 0.001, 50), i), hs + i * 0.32, 0.12)
add(variant(knock(1, 5), 2), vs("finger") - 0.3, 0.1); add(tone(196, 0.8, 3, (1, 0.5)) * 0.4, ve("finger") + 0.1, 0.04)
add(chime(2, 1568), vs("tuer") + 0.9, 0.03); add(pop(), vs("kuchen") + 2.8, 0.04)
add(heartbeat(3, 90), vs("bereit") + 0.2, 0.06)
add(variant(knock(1, 6), 1), vs("excel") + 0.2, 0.06); add(impact(1.0, 7), vs("excel") + 1.2, 0.12)
add(bp(np.random.default_rng(8).standard_normal(int(1.2 * SR)), 300, 2500) * env(1.2, 0.1, 3), ve("prozent") + 0.1, 0.06)   # "ohhh"
add(chime(4, 1319), vs("genie") + 1.2, 0.04); add(chime(3, 1319), vs("frage") + 0.4, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("frage"))
