"""shop1 soundtrack: clock ticks + 12 strikes, lantern creak, umbrella hops, teapot lid rattle + steam, door slams, rain walk, chair creak.
Rules: SFX follow visible actions, repeats vary, nothing loud over a line, bed ~11 dB under the voice (mixdown)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
speech = [(v["start"] - 0.05, v["start"] + v["dur"] + 0.05) for v in VO.values()]
free = lambda k: not any(a < k < b for a, b in speech)
cues = [(0, "mystery"), (S[2]["start"], "sad"), (S[3]["start"], "dread"), (S[7]["start"], "climax"), (vs("wait"), "silence"), (vs("wait") + 2.0, "sad"), (S[10]["start"], "warm"), (S[11]["start"], "mystery"), (vs("question") + 1.2, "silence")]
mix += render_music(cues, D) * 0.14
com = spooky_comedy(D)[:n]; mask = np.zeros(n)
for a, b in [(S[5]["start"], S[6]["end"]), (vs("blink"), S[10]["end"])]: mask[int(a * SR):int(b * SR)] = 1
mix += com * lp(mask, 3) * 0.45
for i, k in enumerate(np.arange(0.1, vs("midnight") + 2.2, 1.0)): add(variant(clock_tick(), i), k, 0.5)    # tick
for i in range(12): add(variant(bell(330, 1.6), i, 0.01, 0.5), vs("midnight") + 2.2 + i * 0.22, 0.05)          # the strike of twelve (fast, under the line)
add(door_creak(1.0), vs("lantern") + 0.3, 0.12); add(riser(1.0), vs("lantern") + 0.4, 0.04)
hop0 = vs("umbrella") + 0.5
for i, k in enumerate(np.arange(hop0, hop0 + 2.2, 1 / 1.8)): add(variant(wood_thud(), i), k, 0.35)
for i, k in enumerate(np.arange(vs("tea"), ve("tea"), 0.07)): add(variant(bp(np.random.default_rng(i).standard_normal(int(0.03 * SR)), 2000, 6000) * env(0.03, 0.001, 80), i), k, 0.03)  # lid rattle (quiet: under his line)
add(door_slam(), vs("revenge") + 0.12, 0.28); add(door_slam(seed=6), vs("revenge") + 0.3, 0.22); add(impact(0.4), vs("revenge") + 0.15, 0.08); add(heartbeat(5, 88), vs("revenge") + 0.6, 0.14)
add(cloth(0.5), vs("wait") + 2.4, 0.12)
add(whoosh(1.2, False), vs("blink") + 1.1, 0.05)   # teapot sniff (steam)
add(rain_loop(S[10]["end"] - S[10]["start"]), S[10]["start"], 0.12)
for i, k in enumerate(np.arange(S[10]["start"] + 0.2, S[10]["end"], 0.42)): add(variant(step('water', 0.8, i), i), k, 0.15)
add(door_creak(1.4), vs("chair") + 0.6, 0.12); add(door_creak(0.6), vs("question") - 0.5, 0.08)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
