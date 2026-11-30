"""meme2 soundtrack (bicep heart): playful bed, flex "boing" + heart pops, gym clanks, a cat meow, spoon fail, party crowd + OOOH, silence for the finger heart, "aww".
Rules from meme1: playful comedy bed by day, sneaky night music, karate hits (whoosh + impact per kick), the big splash, siren,
snores for Mango, chomps for the belts, one silence beat before "Big mistake." (comedy timing).
Rules: SFX on visible actions, variants, bed ~11 dB under the voice (mixdown), ambience low (user: SFX were too loud before)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(a * SR):int(b * SR)] = 1; return lp(m, 3)
cues = [(0, "warm"), (vs("birthday") - 0.1, "mystery"), (vs("lifted"), "action"), (vs("party") - 0.2, "warm"), (vs("turn") - 0.1, "tension"), (vs("only") + 0.8, "silence"), (vs("finally"), "hope")]
mix += render_music(cues, D) * 0.12
pl = playful(D)[:n]; mask = region(0, vs("birthday")) + region(vs("party"), vs("turn")) + region(vs("stuck"), D)
mix += pl * np.clip(mask, 0, 1) * 0.3
mix += crowd(D, 'happy', seed=3)[:n] * np.clip(region(0, vs("birthday")) + region(vs("party"), vs("turn")) + region(vs("stuck"), D), 0, 1) * 0.03
def flex(at, i=0): add(variant(whoosh(0.25, True, 10 + i), i), at - 0.1, 0.05); add(variant(boing(), i), at + 0.15, 0.04)
def heart(at, i=0): add(variant(pop(), i), at, 0.08); add(chime(2, 1568 + 100 * (i % 3)), at + 0.05, 0.02)
flex(0.05); heart(0.2); heart(1.5, 1)
a = vs("everyone"); flex(a + 0.1, 1); heart(a + 0.5, 2); flex(a + 1.35, 2); heart(a + 1.7, 3); flex(a + 2.55, 3); heart(a + 2.85, 4)
for i, k in enumerate(np.arange(vs("noodle") + 1.5, vs("noodle") + 3.4, 0.12)): add(variant(cloth(0.08), i), k, 0.03)
add(tone(220, 0.6, 3) * 0.3, vs("noodle") + 2.3, 0.05); add(tone(185, 0.8, 2.5) * 0.3, vs("noodle") + 2.6, 0.05)   # sad trombone-ish
add(riser(1.0), vs("oneday") - 0.9, 0.03)
a = vs("lifted")
for i, k in enumerate(np.arange(a + 0.1, a + 1.0, 0.35)): add(variant(sword_clash(), i), k, 0.02)
t_ = np.arange(int(0.5 * SR)) / SR; meow = np.sin(2 * np.pi * np.cumsum(700 + 300 * np.sin(np.pi * t_ / 0.5)) / SR) * env(0.5, 0.02, 3); add(meow, a + 1.3, 0.04)
add(glass_clink(), a + 2.2, 0.04); add(wood_thud(5), vs("spoon") - 0.05, 0.2); add(impact(0.4), vs("spoon") - 0.05, 0.1)
add(crowd(1.5, 'happy', seed=40), vs("party"), 0.06)
fk = vs("watch") + 1.6; flex(fk, 5); add(impact(0.6), fk + 0.2, 0.12); add(magic_rise(0.8), fk + 0.1, 0.03); add(crowd(2.0, 'happy', seed=41), fk + 0.25, 0.14)
for i, k in enumerate(np.arange(vs("turn") + 1.2, vs("only") + 0.8, 0.1)): add(variant(cloth(0.06), i), k, 0.02)
heart(vs("only") + 1.3, 6); add(chime(1, 2637), vs("only") + 1.35, 0.03)
heart(vs("finally") + 0.9, 7); add(crowd(1.6, 'happy', seed=42), vs("smiled") + 1.7, 0.07)
add(tone(196, 0.7, 2.5) * 0.3, vs("smiled") + 0.3, 0.05)
for i, k in enumerate(np.arange(vs("stuck"), vs("stuck") + 2.6, 0.55)): add(variant(step('grass', 1.2, i), i), k, 0.1)
add(boing(), vs("stuck") + 1.6, 0.05); add(crowd(1.8, 'happy', seed=43), vs("stuck") + 1.5, 0.06)
heart(vs("question") + 0.4, 8)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
