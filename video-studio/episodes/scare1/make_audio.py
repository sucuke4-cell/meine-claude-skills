"""scare1 soundtrack — HORROR, NO MUSIC (user 2026-12-06). All effects from earshot (gen_sfx.sh, user: "earshot überall").
Silence is the instrument: night bed = wind in trees + crickets; the clock ticks over the counting nights; a dark drone creeps in;
heartbeat + breath + running steps in the field; at "Grandpa?" a crow flies off and then EVERYTHING stops (dead silence) — a low rumble
hits on the beanie reveal; the morning has only wind and one crow."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import SR, lp, hp, variant
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
def load(name, d=None):
    s, sr = sf.read(f"sfx/{name}.wav"); s = s.mean(axis=1) if s.ndim > 1 else s
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    s = s / (np.sqrt(np.mean(s ** 2)) + 1e-9) * 0.1   # every file to the same RMS, gains below are relative
    if d: s = np.tile(s, int(np.ceil(d * SR / len(s))))[:int(d * SR)]
    return s
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b, fade=4): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, fade)
SILENT = vs("grandpa") + 1.9          # the crow flies off → everything stops
night = region(SC[2]["start"] - 0.2, SILENT, 2)
wind = load("wind", D); crick = load("crickets", D); drone = load("drone", D); drone = np.roll(drone, 0)
mix += wind * (night * 0.55 + region(SC[11]["start"], D) * 0.35)
mix += crick * night * region(0, SC[8]["start"], 2) * 0.32
mix += lp(drone, 900) * (region(SC[4]["start"] + 3, SILENT, 1.5) * 0.25 + region(SC[6]["start"], SILENT, 1) * 0.25 + region(vs("nine") - 0.6, SC[11]["start"], 2) * 0.35 + region(0, 2.4, 6) * 0.25)
# HOOK: dead quiet → one crow → a creak when the head turns
add(load("crow1"), 0.05, 0.9); add(load("creak"), 0.75, 0.55)
add(load("owl"), vs("asks") + 0.6, 0.35)
# Grandpa walks into the fog, the door falls shut
w = load("walk"); add(w, vs("walk") + 0.1, 0.35); add(variant(w, 1), vs("walk") + 0.1 + len(w) / SR, 0.25)
add(load("door"), ve("never") + 0.15, 0.55)
# counting nights: the clock
ck = load("clock")
for a, b in [(SC[5]["start"], SC[5]["end"]), (SC[6]["start"], SC[6]["end"]), (SC[7]["start"], vs("eight") + 0.3)]:
    t = a
    while t < b: add(ck, t, 0.32); t += len(ck) / SR
add(load("boom"), vs("eight") + 0.35, 0.8)                 # crash zoom on the yellow coat
hb = load("heart"); t = vs("coat") + 0.2
while t < SILENT - 0.3: add(hb, t, 0.55); t += len(hb) / SR - 0.05
add(load("run"), SC[8]["start"] + 0.5, 0.6); add(variant(load("run"), 2), SC[8]["start"] + 0.5 + 5.2, 0.4)
add(load("breath"), SC[8]["start"] + 0.6, 0.35)
add(load("click"), SC[9]["start"] + 0.25, 0.6)               # flashlight on the scarecrow
add(load("crow2"), vs("grandpa") + 1.1, 0.9); add(load("wings"), vs("grandpa") + 1.2, 0.7)
add(load("boom"), vs("nine") + 0.75, 1.0)                    # the beanie on the empty post
add(variant(load("crow1"), 3), ve("you") + 0.4, 0.6)        # morning: one crow
mix[int(SILENT * SR):int((vs("nine") + 0.7) * SR)] *= 0.0 + 0.0  # dead silence (only voice) until the rumble
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if s.ndim > 1: s = s.mean(axis=1)
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-18.0, last_word_end=ve("you") + 1.6)
