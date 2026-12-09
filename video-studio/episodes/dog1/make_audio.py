"""dog1 soundtrack (TREATMENT.md sound table). Music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py
(skill orchestra-score): Biscuit's theme on the upright piano, warm strings, harp. SFX = earshot (gen_sfx.sh).
Beds ONLY while their source is on screen (kids, ducks, birds, autumn wind) → mixdown.ambience_check() guards it.
The school bell = tubular bells (earshot made a bicycle bell). Dog panting = a human pant pitched up and shortened.
All shot/story times live here and go to story_times.json → scene.js reads them (one source of truth)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import SR, lp, hp, variant
from mixdown import finish_mix, ambience_check
from orchestra import S, score_to_mono
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]; s = lambda i: SC[i]["start"]; e = lambda i: SC[i]["end"]
# ---------------- story + shot times (scene.js reads story_times.json) ----------------
ST = {}
ST["CLOCK1"] = [0, 1.7]; ST["FOUR1"] = 1.15; ST["BELL1"] = 1.2                 # hook: insert clock 3:59 → 4:00, bell
ST["DOOR2"] = s(2) + 0.1; ST["RUN2"] = [s(2) + 0.3, vs("hey") - 0.1]
ST["TAP2"] = [ve("hey") + 0.1, ve("hey") + 0.38]; ST["PAW2"] = vs("taps") + 0.9
ST["BAKERY2"] = [ve("taps") + 0.1, ve("taps") + 2.9]; ST["CRUST2"] = ST["BAKERY2"][0] + 1.3
ST["POND2"] = [ST["BAKERY2"][1], e(2)]
ST["TAPE3"] = s(3) + 0.35; ST["FIVE3"] = vs("saturday") + 1.3
ST["BRIDGE4"] = [s(4), vs("tuesday") - 0.25]; ST["GATE4"] = [vs("tuesday") - 0.25, e(4)]; ST["ARRIVE4"] = vs("tuesday") + 1.0
ST["FRIEND5"] = vs("party") - 0.5; ST["LOOK5"] = vs("atfour") - 0.15; ST["ARRIVE5"] = ve("haveto") + 0.6
ST["BELL6"] = ve("thursday") + 0.15; ST["GATE6"] = [s(6), vs("biscuit") + 0.9]; ST["RUN6"] = [vs("biscuit") + 0.9, vs("tried") - 0.6]; ST["HOME6"] = [vs("tried") - 0.6, e(6)]
ST["BUZZ7"] = s(7) + 0.6; ST["FLIP7"] = s(7) + 1.4; ST["PAW7"] = ve("notready") + 1.0
ST["PARTY8"] = [s(8), ve("friday") + 1.9]; ST["TURN8"] = ve("friday") + 0.6; ST["CLIP8"] = vs("comeyou") - 0.4
ST["BAKERY9"] = [s(9), s(9) + 4.6]; ST["GIVE9"] = s(9) + 2.4; ST["POND9"] = [s(9) + 4.6, ve("longway") + 0.6]; ST["CROWD9"] = [ve("longway") + 0.6, e(9)]
ST["TAP10"] = [s(10) + 0.5, s(10) + 0.78]; ST["PAW10"] = s(10) + 1.15; ST["CAR10"] = e(10) - 0.9
ST["AUTUMN11"] = [s(11), vs("who") - 1.2]; ST["CITY11"] = [vs("who") - 1.2, e(11)]; ST["TAP11"] = [vs("who") - 0.75, vs("who") - 0.47]
json.dump(ST, open("story_times.json", "w"), indent=1)

def load(name, d=None):
    x, sr = sf.read(f"sfx/{name}.wav"); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1
    if d: x = np.tile(x, int(np.ceil(d * SR / len(x))))[:int(d * SR)]
    return x
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b, fade=0.05):
    m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1
    k = max(1, int(fade * SR)); return np.convolve(m, np.ones(k) / k, 'same')
def pitch(x, k): return np.interp(np.arange(0, len(x), k), np.arange(len(x)), x)
# ---------------- beds: only with a visible source ----------------
kids_g = region(ST["DOOR2"][0] if isinstance(ST["DOOR2"], list) else ST["DOOR2"], ST["TAP2"][0], 0.3) * 0.16
birds_g = (region(s(3), e(3), 0.4) + region(*ST["BAKERY9"], 0.4) + region(s(10), e(10), 0.4)) * 0.2
duck_g = region(*ST["POND2"], 0.3) + region(*ST["BRIDGE4"], 0.3) + region(*ST["POND9"], 0.3)
wind_g = region(*ST["AUTUMN11"], 0.4) * 0.3
mix += load("kids", D) * kids_g + load("birds", D) * birds_g + load("wind", D) * wind_g
ambience_check({"kids": kids_g, "birds": birds_g, "wind": wind_g, "ducks": duck_g * 0.2}, SR)
dk = load("duck")
for a, b in (ST["POND2"], ST["BRIDGE4"], ST["POND9"]):
    t = a + 0.6
    while t < b - 1.0: add(variant(dk, int(t * 10)), t, 0.12); t += 2.3
# ---------------- foley ----------------
add(load("tick"), 0.0, 0.18)
add(load("dooropen"), ST["DOOR2"], 0.3); add(load("run")[: int(1.2 * SR)], ST["RUN2"][0] + 0.1, 0.16)
for tt in ST["TAP2"]: add(load("tap"), tt, 0.5)
add(load("cloth"), ST["PAW2"] - 0.1, 0.25)
add(load("shopbell"), ST["BAKERY2"][0] + 0.2, 0.18); add(load("bag"), ST["CRUST2"] - 0.5, 0.18); add(load("crunch"), ST["CRUST2"] + 0.4, 0.22)
add(load("tape"), ST["TAPE3"], 0.3)
pant = pitch(load("runpant"), 1.35)
add(pant[: int(1.8 * SR)], ST["BRIDGE4"][0] + 0.6, 0.12); add(pant[: int(2.2 * SR)], ST["ARRIVE4"] - 0.6, 0.18)
add(load("run"), ST["FRIEND5"] - 0.6, 0.14); add(load("bag")[: int(0.6 * SR)], ST["FRIEND5"] + 0.4, 0.2)
add(variant(pant, 3)[: int(1.6 * SR)], ST["ARRIVE5"] - 0.4, 0.15)
add(load("run"), ST["RUN6"][0], 0.22); add(load("runpant")[: int(1.2 * SR)], ST["RUN6"][1] - 0.6, 0.15)
add(load("dooropen"), ST["HOME6"][0], 0.3); add(variant(pant, 5)[: int(1.4 * SR)], vs("tried") + 0.2, 0.08)
add(load("buzz"), ST["BUZZ7"], 0.25); add(variant(load("buzz"), 2), ST["BUZZ7"] + 1.0, 0.1); add(load("cloth"), ST["FLIP7"], 0.2)
add(load("sigh")[: int(1.6 * SR)], ST["PAW7"] - 0.4, 0.1)
add(load("clip"), ST["CLIP8"], 0.45)
add(load("steps"), ST["BAKERY9"][0] + 0.3, 0.1); add(load("bag")[: int(0.6 * SR)], ST["GIVE9"] - 0.8, 0.14)
add(load("steps"), ST["CROWD9"][0], 0.12)
for tt in ST["TAP10"]: add(load("tap2"), tt, 0.5)
add(load("cloth"), ST["PAW10"] - 0.1, 0.25); add(load("cardoor"), ST["CAR10"], 0.35)
add(load("leafstep"), ST["AUTUMN11"][0] + 0.8, 0.12)
for tt in ST["TAP11"]: add(load("tap"), tt, 0.5)
# ---------------- orchestra (skill orchestra-score): Biscuit's theme ----------------
S.seed(9)
THEME = [("D4", .5), ("G4", .5), ("A4", .5), ("B4", 1.0), ("A4", .5), ("G4", .5), ("E4", .5), ("D4", 1.0),
         ("E4", .5), ("G4", .5), ("A4", .5), ("B4", .5), ("D5", 1.0), ("C5", .5), ("B4", .5), ("A4", .5), ("G4", 1.5)]
def theme(t0, inst='upright', speed=1.0, vel=.32, octv=0, stop=None, pan=0.0, minor=False):
    ev = []; t = t0
    for i, (p, d) in enumerate(THEME):
        if stop is not None and i >= stop: break
        nm, o = p[:-1], int(p[-1]) + octv
        if minor and nm == 'B': nm = 'Bb'
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * 1.3, vel=vel, pan=pan, attack=.02)); t += d * speed
    return ev
def pad(t0, dur, notes, inst='violas', vel=.12, attack=1.2):
    return [dict(t=t0, inst=inst, pitch=p, dur=dur, vel=vel, pan=(-.2 + .2 * i), attack=attack) for i, p in enumerate(notes)]
ev = []
# hook: the clock, one soft piano note on 4:00, the bell (tubular bells = the school chime), then the theme's first phrase
ev += [(ST["BELL1"], 'tubular_bells', p, 2.5, .3, .1) for p in ('E5',)] + [(ST["BELL1"] + 0.55, 'tubular_bells', 'C5', 2.5, .26, -.1)]
ev += [(ST["FOUR1"], 'upright', 'G3', 2.0, .25, 0)]
ev += theme(2.0, speed=1.05, vel=.24, stop=8)
# bond: the full theme, warm strings + harp on the walk
ev += theme(ST["TAP2"][0] + 0.2, speed=0.95, vel=.3)
ev += pad(ST["BAKERY2"][0], 6.0, ('G3', 'D4', 'B4'), vel=.11) + pad(ST["BAKERY2"][0], 6.0, ('G2',), inst='cellos', vel=.13)
ev += [(ST["POND2"][0] + i * 0.18, 'harp', p, 2.0, .2, .1) for i, p in enumerate(('G3', 'B3', 'D4', 'G4'))]
# inciting: piano alone, the theme turns minor on "Saturday"
ev += theme(s(3) + 0.6, speed=1.15, vel=.22, stop=8)
ev += theme(vs("saturday"), speed=1.2, vel=.24, minor=True, stop=9) + pad(vs("saturday"), 5.0, ('E3', 'G3'), inst='cellos', vel=.12)
# days: the theme thinner each day (fewer notes)
ev += theme(s(4) + 0.3, speed=1.25, vel=.22, stop=6) + theme(ST["GATE4"][0] + 0.3, speed=1.35, vel=.2, stop=5)
ev += theme(s(5) + 0.4, speed=1.3, vel=.2, stop=4) + [dict(t=ST["LOOK5"], inst='violins', pitch='E5', dur=3.0, vel=.1, pan=.2, attack=1.0)]
# low: silence on the empty gate; low strings when she runs; one piano note at home
ev += [dict(t=ST["RUN6"][0], inst='cellos', pitch=p, dur=ST["HOME6"][1] - ST["RUN6"][0], vel=.16, pan=0, attack=1.5) for p in ('E2', 'B2')]
ev += [(ST["HOME6"][0] + 0.8, 'upright', p, 3.0, .22, 0) for p in ('E4', 'G4')]
# valley: single piano notes (the theme's first notes, very slow)
ev += theme(ST["FLIP7"] + 0.6, speed=2.2, vel=.2, stop=4)
# choice: the strings swell as she walks the other way
ev += pad(ST["TURN8"], e(8) - ST["TURN8"] + 1.5, ('G3', 'D4', 'B4'), vel=.14, attack=2.5) + pad(ST["TURN8"], e(8) - ST["TURN8"] + 1.5, ('G2',), inst='cellos', vel=.15, attack=2.5)
ev += theme(ST["CLIP8"] + 0.2, speed=1.0, vel=.26, stop=8)
# climax: the full theme, piano + strings + harp, slower
ev += theme(s(9) + 0.2, speed=1.15, vel=.32) + theme(s(9) + 0.2, inst='violins', speed=1.15, vel=.1, octv=1)
ev += pad(s(9), 10.5, ('G3', 'D4'), vel=.12, attack=2.0) + pad(s(9), 10.5, ('G2',), inst='cellos', vel=.14, attack=2.0)
ev += [(ST["CROWD9"][0] + i * 0.2, 'harp', p, 2.5, .22, .1) for i, p in enumerate(('G3', 'B3', 'D4', 'G4', 'B4'))]
# twist: the theme slows
ev += theme(s(10) + 0.2, speed=1.5, vel=.24, stop=8)
# ending: the theme alone on the piano, unfinished (stops before the last note)
ev += theme(s(11) + 0.3, speed=1.3, vel=.22, stop=16)
score = S.room(S.render(ev, dur=D + 1), size=.55, mix=.22)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(ST["GATE6"][0] + 0.2, ST["RUN6"][0], 0.3)                 # the empty gate: silence
mus = mus / (np.sqrt(np.mean(mus[mus != 0] ** 2)) + 1e-9) * 0.1
mix += mus * 1.0
open("music_credits.txt", "w").write("\n".join(map(str, S.credits(sorted({x[1] if isinstance(x, tuple) else x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items():
    x, sr = sf.read(v["file"])
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    i = int(v["start"] * SR); j = min(n, i + len(x)); voice[i:j] += x[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-14.0, last_word_end=ve("who") + 2.4)
