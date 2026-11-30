"""aboard1 soundtrack: low engine hum + sea, counter clicks, ferry horn, walkie static, lamp buzz, heartbeat, riser/impact.
Level rule (user feedback 2026-11-30): SFX and ambience stay well under the voice; water/engine beds are quiet."""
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
def static(a, b, g=0.03): L = int((b - a) * SR); add(bp(np.random.default_rng(7).standard_normal(L), 1200, 5000) * (0.6 + 0.4 * np.sin(np.arange(L) / SR * 31) ** 2), a, g)
# music: mystery → tension → dread; silence right before the final question so the last line lands
cues = [(0, "mystery"), (S[3]["start"], "tension"), (S[5]["start"], "dread"), (S[6]["start"], "tension"), (S[7]["start"], "dread"), (vs("question") + 1.2, "silence")]
mix += render_music(cues, D) * 0.16
# beds (quiet): engine hum + sea
eng = lp(np.random.default_rng(3).standard_normal(n), 120) * (0.7 + 0.3 * np.sin(t * 2 * np.pi * 4.2)); mix += eng * 0.05
mix += water_lap(D, seed=15)[:n] * 0.07
# boarding clicks (shared with the scene: BOARD times) and steps on the metal deck
for i in range(4): click(vs("count") - 0.3 + i * 0.85 + 0.75)
steps(vs("count") - 1.9, vs("count") + 2.6, 0.42, "metal", add, gain=0.06)
# the ramp goes up + horn, then the click by itself (with a hit)
add(whoosh(0.8, False), vs("ramp") + 0.2, 0.05); horn(vs("ramp") + 0.6)
T41 = vs("ramp") + 2.75; add(riser(1.6), T41 - 1.6, 0.05); click(T41, 0.3); add(impact(0.5), T41 + 0.02, 0.10)
# counting again: steps along the side deck, a click per window group
steps(S[4]["start"] + 0.1, vs("still") - 0.1, 0.45, "metal", add, gain=0.06)
for k in np.arange(S[4]["start"] + 0.4, vs("still") - 0.3, 0.6): click(k, 0.12)
# walkie: squelch + static under each radio line
for key in ("radio", "yes", "knows"): add(bp(np.random.default_rng(9).standard_normal(int(0.12 * SR)), 800, 4000) * env(0.12, 0.002, 12), vs(key) - 0.12, 0.06); static(vs(key), ve(key), 0.02)
# lamp buzz + flicker from "knows"
L = int((D - vs("knows")) * SR); tt = np.arange(L) / SR; add(np.sin(2 * np.pi * 100 * tt) * 0.5 * (np.sin(tt * 37 + vs("knows") * 37) > 0.6), vs("knows"), 0.02)
# the twins: heartbeat under the reveal, a hit on each zoom
add(heartbeat(6, 72), vs("coats"), 0.16); add(impact(0.35), vs("coats") + 1.15, 0.08); add(impact(0.3), vs("same") + 0.05, 0.07)
add(heartbeat(4, 84), vs("onlyone"), 0.14)
# lights die at the end
add(bp(np.random.default_rng(11).standard_normal(int(0.25 * SR)), 300, 2000) * env(0.25, 0.002, 18), 38.4, 0.08)
voice = np.zeros(n)
for key, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
env_v = lp(np.abs(voice), 6); duck = 1 - np.clip(env_v * 5, 0, 0.5)
# level guard: the bed + SFX stay ≥ 6 dB under the voice (RMS over the voiced parts)
vr = np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)); mr = np.sqrt(np.mean((mix * duck) ** 2)) + 1e-9
if mr > vr * 0.5: mix *= vr * 0.5 / mr; print("level guard: bed scaled to", round(vr * 0.5 / mr, 2))
out = mix * duck + voice
out = np.tanh(out * 1.1); out *= 0.95 / np.max(np.abs(out)); out *= np.clip((D - t) / 0.5, 0, 1)
sf.write("audio/mix.wav", np.stack([out, out], 1).astype(np.float32), SR); print("ok", round(D, 1))
