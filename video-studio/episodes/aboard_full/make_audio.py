"""aboard_full soundtrack (whole story): engine + sea beds, counter clicks, horn, walkie, cabin room tone, wave crash,
dog growl, bucket throw + splash, the copy turning to fog, harbour bell. Level rule: SFX/ambience well under the voice."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
TL = json.load(open("timeline.json")); VO = TL["vo"]; S = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR); t = np.arange(n) / SR
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n: mix[i:j] += sig[: j - i] * g
def click(at, g=0.22): add(bp(np.random.default_rng(int(at * 100)).standard_normal(int(0.03 * SR)), 2500, 8000) * env(0.03, 0.0005, 150), at, g); add(tone(1900, 0.05, 60, (1,)), at, g * 0.25)
def horn(at, d=2.2):
    tt = np.arange(int(d * SR)) / SR; s = sum(a * np.sin(2 * np.pi * f * tt) for f, a in ((98, 1), (196, 0.5), (147, 0.6), (294, 0.2)))
    add(lp(s, 900) * np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.4), at, 0.10)
def static(a, b, g=0.02): L = int((b - a) * SR); add(bp(np.random.default_rng(7).standard_normal(L), 1200, 5000) * (0.6 + 0.4 * np.sin(np.arange(L) / SR * 31) ** 2), a, g)
def growl(at, d=1.2): tt = np.arange(int(d * SR)) / SR; s = lp(np.random.default_rng(int(at)).standard_normal(len(tt)), 260) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * tt)) * np.sin(np.pi * tt / d) ** 0.5; add(s, at, 0.35)
def bark(at): add(bp(np.random.default_rng(int(at * 7)).standard_normal(int(0.18 * SR)), 300, 1800) * env(0.18, 0.004, 14), at, 0.25); add(tone(420, 0.15, 20, (1, 0.5, 0.3)), at, 0.08)
def splash_s(at, g=0.25): add(bp(np.random.default_rng(int(at * 3)).standard_normal(int(1.4 * SR)), 300, 6000) * env(1.4, 0.005, 3), at, g); add(lp(np.random.default_rng(1).standard_normal(int(0.5 * SR)), 200) * env(0.5, 0.002, 9), at, g * 1.5)
INSIDE = [(S[5]["start"], S[7]["start"]), (S[12]["start"], vs("found") - 0.1), (vs("reflect") - 0.1, S[14]["start"])]
ins = np.zeros(n, bool)
for a, b in INSIDE: ins[int(a * SR):int(b * SR)] = True
cues = [(0, "mystery"), (S[3]["start"], "tension"), (S[4]["start"], "dread"), (S[5]["start"], "mystery"), (vs("glass"), "dread"), (S[7]["start"], "tension"),
        (S[9]["start"], "action"), (vs("fog") + 2.6, "hope"), (S[12]["start"], "warm"), (S[13]["start"], "mystery"), (vs("reflect"), "dread"), (vs("question") + 1.2, "silence")]
mix += render_music(cues, D) * 0.15
eng = lp(np.random.default_rng(3).standard_normal(n), 120) * (0.7 + 0.3 * np.sin(t * 2 * np.pi * 4.2)); mix += eng * np.where(ins, 0.03, 0.05)
sea = water_lap(D, seed=15)[:n]; mix += sea * np.where(ins, 0.02, 0.07)
mix += lp(np.random.default_rng(4).standard_normal(n), 400) * np.where(ins, 0.012, 0)        # cabin room tone
for i in range(4): click(vs("count") - 0.3 + i * 0.85 + 0.75)
steps(vs("count") - 1.9, vs("count") + 2.6, 0.42, "metal", add, gain=0.06)
add(whoosh(0.8, False), vs("ramp") + 0.2, 0.05); horn(vs("ramp") + 0.6)
T41 = vs("ramp") + 2.75; add(riser(1.6), T41 - 1.6, 0.05); click(T41, 0.3); add(impact(0.5), T41 + 0.02, 0.10)
for key in ("radio", "yes", "knows"): add(bp(np.random.default_rng(9).standard_normal(int(0.12 * SR)), 800, 4000) * env(0.12, 0.002, 12), vs(key) - 0.12, 0.06); static(vs(key), ve(key))
steps(S[5]["start"] + 0.1, vs("glass") - 0.1, 0.42, "carpet", add, gain=0.07)
add(riser(2.0), vs("glass") + 1.0, 0.04); add(impact(0.3), vs("gone") + 0.1, 0.08); click(vs("gone") + 1.0, 0.22)
add(heartbeat(6, 72), vs("coats"), 0.16); add(impact(0.35), vs("coats") + 1.15, 0.08); add(impact(0.3), vs("same") + 0.05, 0.07)
steps(vs("dog") - 0.3, vs("dog") + 0.9, 0.18, "wood", add, gain=0.03); growl(vs("dog") + 0.6, 1.1); growl(vs("dog") + 1.8, 1.0)
add(heartbeat(3, 90), vs("again") - 0.2, 0.15)
add(lp(np.random.default_rng(5).standard_normal(int(2.5 * SR)), 700) * env(2.5, 0.02, 1.8), vs("wave") + 0.1, 0.35); splash_s(vs("wave") + 0.35, 0.3)
add(cloth(0.4), vs("step") + 0.4, 0.12)
add(whoosh(0.5, True), vs("sorry") + 0.15, 0.08); splash_s(vs("sorry") + 0.85, 0.25)
add(magic_rise(1.4), vs("fog") + 0.05, 0.05); add(wind(2.5, 0.8), vs("fog"), 0.08); click(vs("fog") + 1.7, 0.25); click(vs("fog") + 2.45, 0.25)
add(chime(3), vs("back") + 0.4, 0.05)
add(bell(660, 2.5), vs("dock") + 0.4, 0.06); add(bell(660, 2.5), vs("dock") + 1.4, 0.05)
add(riser(1.4), vs("reflect") - 0.4, 0.04); add(impact(0.4), vs("reflect") + 0.6, 0.09)
click(vs("question") - 0.55, 0.3)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env_v = lp(np.abs(voice), 6); duck = 1 - np.clip(env_v * 5, 0, 0.5)
vr = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)); mr = np.sqrt(np.mean((mix * duck) ** 2)) + 1e-9
if mr > vr * 0.5: mix *= vr * 0.5 / mr; print("level guard: bed scaled to", round(vr * 0.5 / mr, 2))
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
