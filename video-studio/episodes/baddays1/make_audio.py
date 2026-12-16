"""baddays1 soundtrack. Music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py (skill orchestra-score):
Mia's theme = a bouncy tune on pizzicato + glockenspiel (light humor), it loses its instruments as the world turns grey
(one thin piano line, then silence at the low point), strings rise on the choice, a music box (celesta-like glockenspiel) on the
twist, the full warm theme when the colour comes back. SFX = earshot (gen_sfx.sh). Beds only while their source is on screen.
All shot/story times live here and go to story_times.json → scene.js reads them (one source of truth)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import SR, variant
from mixdown import finish_mix, ambience_check
from orchestra import S, score_to_mono
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]; s = lambda i: SC[i]["start"]; e = lambda i: SC[i]["end"]
ST = {}
# 1 hook: the fountain
ST["SLIP1"] = 0.7; ST["SPLASH1"] = 1.0; ST["POOF1"] = 2.3; ST["LEO1"] = [vs("cloud") + 0.9, vs("cloud") + 1.8]
# 2 the shop
ST["DOOR2"] = s(2) + 1.6; ST["IN2"] = s(2) + 2.2; ST["SNIFF2"] = vs("sniff") + 0.9; ST["COINS2"] = vs("five") + 0.15
ST["SUCK2"] = ve("five") + 0.25; ST["LID2"] = ST["SUCK2"] + 0.6; ST["SUN2"] = ST["SUCK2"] + 0.9
# 3 Grandpa's kitchen
ST["FLIP3"] = s(3) + 1.3; ST["PLATE3"] = vs("taste") - 0.2; ST["SOLD3"] = vs("sold") + 0.2; ST["FREEZE3"] = ve("sold") + 0.3
# 4 sell them all (montage)
ST["LEGO4"] = vs("lego") + 1.0; ST["SHOP4"] = vs("lego") + 1.75; ST["COIN4"] = ve("lego") - 0.3; ST["HW4"] = vs("homework") + 0.1
ST["HALF4"] = ve("homework") - 0.35; ST["TUE4"] = vs("tuesdays") + 0.6; ST["CASH4"] = ve("tuesdays") + 0.15; ST["PIGGY4"] = [ve("tuesdays") + 0.7, e(4)]
# 5 the grey
ST["WALK5"] = [s(5), vs("quiet") + 0.2]; ST["GREY5"] = [vs("quiet") - 0.4, vs("bday") + 0.6]; ST["BDAY5"] = vs("bday") - 0.3; ST["HORN5"] = ve("bday") + 0.25
# 6 the low point
ST["LETTER6"] = vs("letter") + 0.3; ST["STORM6"] = ve("letter") + 0.1; ST["MOUTH6"] = [ve("forgot") + 0.2, e(6)]
# 7 the choice
ST["SMASH7"] = s(7) + 0.3; ST["RUN7"] = [vs("coins") + 0.7, vs("back") - 0.35]; ST["SLAM7"] = vs("back") - 0.25
# 8 the twist
ST["REACH8"] = vs("jar") + 0.2; ST["SLIDE8"] = vs("jar") + 0.9; ST["LABEL8"] = [vs("twelve") - 0.1, vs("smile") + 0.2]; ST["TRY8"] = vs("smile") + 0.3; ST["PUSH8"] = vs("free") - 0.25
# 9 the ending
ST["POP9"] = s(9) + 0.45; ST["EAT9"] = vs("burnt") - 0.1; ST["COLOR9"] = [vs("perfect") - 0.1, vs("felt") + 1.6]; ST["HUG9"] = vs("felt") + 1.3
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
# ---------------- beds: only with a visible source ----------------
fount_g = (region(0, e(1), 0.2) + region(vs("lego") - 0.1, ST["SHOP4"], 0.2) + region(*ST["WALK5"], 0.3)) * 0.12
rain_g = region(ST["POOF1"] + 0.1, e(1), 0.2) * 0.12 + region(ST["STORM6"] + 0.2, e(6), 0.4) * 0.2 + region(ST["POP9"] + 0.3, ST["COLOR9"][1], 0.4) * 0.1
birds_g = (region(0, e(1), 0.3) + region(*ST["WALK5"], 0.3)) * 0.1
sizz_g = region(s(3), ST["PLATE3"], 0.3) * 0.16 + region(ST["EAT9"] - 1.0, ST["COLOR9"][1], 0.4) * 0.08
mix += load("fountain", D) * fount_g + load("drizzle", D) * rain_g + load("birds", D) * birds_g + load("sizzle", D) * sizz_g
ambience_check({"fountain": fount_g, "rain": rain_g, "birds": birds_g, "sizzle": sizz_g}, SR)
# ---------------- foley ----------------
add(load("steps")[: int(0.7 * SR)], 0.0, 0.1); add(load("boing"), ST["SLIP1"] - 0.05, 0.14); add(load("splash"), ST["SPLASH1"] - 0.15, 0.45)
add(load("poof"), ST["POOF1"], 0.35); add(load("thunder")[: int(1.5 * SR)], ST["POOF1"] + 0.3, 0.06)
add(load("steps"), s(2) + 0.2, 0.1); add(load("shopbell"), ST["DOOR2"], 0.3)
add(load("sniff"), ST["SNIFF2"], 0.4); add(load("coins"), ST["COINS2"], 0.35); add(load("suck"), ST["SUCK2"], 0.4); add(load("jarlid"), ST["LID2"], 0.35)
add(load("cashreg"), ST["SUN2"] - 0.1, 0.12)
add(load("sizzle")[: int(0.5 * SR)] * 2, ST["FLIP3"], 0.2); add(load("sadhorn")[: int(0.6 * SR)], ST["FREEZE3"] + 0.1, 0.0)
add(load("lego"), ST["LEGO4"], 0.35); add(load("poof"), ST["LEGO4"] + 0.15, 0.2); add(load("coins")[: int(0.5 * SR)], ST["COIN4"], 0.3)
add(load("coins")[: int(0.25 * SR)], ST["HALF4"], 0.3); add(load("jarlid"), ST["TUE4"] - 0.3, 0.2); add(variant(load("jarlid"), 2), ST["TUE4"] + 0.1, 0.2); add(variant(load("jarlid"), 3), ST["TUE4"] + 0.45, 0.2)
add(load("cashreg"), ST["CASH4"], 0.3)
for i in range(6): add(variant(load("coins")[: int(0.3 * SR)], i), ST["PIGGY4"][0] + 0.15 + i * 0.32, 0.22)
add(load("steps"), ST["WALK5"][0] + 0.2, 0.08); add(load("sadhorn"), ST["HORN5"], 0.3)
add(load("envelope"), ST["LETTER6"], 0.35); add(load("poof"), ST["STORM6"], 0.3); add(load("thunder"), ST["STORM6"] + 0.15, 0.3)
add(load("sigh")[: int(1.8 * SR)], ST["MOUTH6"][0] + 0.8, 0.1)
add(load("piggy"), ST["SMASH7"], 0.45); add(load("run"), ST["RUN7"][0], 0.25); add(load("shopbell"), ST["SLAM7"] - 0.35, 0.25); add(load("coinslam"), ST["SLAM7"], 0.45)
add(load("jarslide"), ST["SLIDE8"], 0.35); add(load("reveal"), ST["LABEL8"][0], 0.3); add(load("jarslide")[: int(1.0 * SR)], ST["PUSH8"], 0.3); add(load("coins")[: int(0.6 * SR)], ST["PUSH8"] + 0.3, 0.25)
add(load("pop"), ST["POP9"], 0.4); add(variant(load("pop"), 2), ST["POP9"] + 0.35, 0.3); add(variant(load("pop"), 3), ST["POP9"] + 0.65, 0.25)
add(load("cloth"), ST["HUG9"], 0.25)
# ---------------- orchestra: Mia's theme ----------------
S.seed(16)
THEME = [("G4", .25), ("C5", .25), ("E5", .25), ("G5", .5), ("E5", .25), ("F5", .25), ("D5", .5), ("B4", .25), ("C5", .25), ("D5", .25), ("E5", .5), ("C5", .75)]
def theme(t0, inst='violins_pizz', speed=1.0, vel=.3, octv=0, stop=None, pan=0.0, minor=False, dur_k=1.2):
    ev = []; t = t0
    for i, (p, d) in enumerate(THEME):
        if stop is not None and i >= stop: break
        nm, o = p[:-1], int(p[-1]) + octv
        if minor and nm == 'E': nm = 'Eb'
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * dur_k, vel=vel, pan=pan, attack=.01)); t += d * speed
    return ev
def pad(t0, dur, notes, inst='violas', vel=.12, attack=1.0):
    return [dict(t=t0, inst=inst, pitch=p, dur=dur, vel=vel, pan=(-.2 + .2 * i), attack=attack) for i, p in enumerate(notes)]
def bass(t0, t1, notes=('C3', 'A2', 'F2', 'G2'), inst='cellos_pizz', step=1.0, vel=.25):
    ev = []; t = t0; i = 0
    while t < t1: ev.append(dict(t=t, inst=inst, pitch=notes[i % len(notes)], dur=0.5, vel=vel, pan=-.1, attack=.01)); t += step; i += 1
    return ev
ev = []
# 1 hook: a bouncy start, cut by the splash, one sad pizz note on the cloud
ev += theme(0.05, speed=0.8, vel=.26, stop=4) + [dict(t=ST["SPLASH1"] + 0.2, inst='timpani', pitch='C2', dur=1.0, vel=.3, pan=0, attack=.01)]
ev += [dict(t=ST["POOF1"] + 0.2, inst='cellos_pizz', pitch=p, dur=0.6, vel=.25, pan=0, attack=.01) for p in ('E3',)] + [dict(t=ST["POOF1"] + 0.7, inst='cellos_pizz', pitch='Eb3', dur=0.6, vel=.22, pan=0, attack=.01)]
# 2 the shop: sneaky pizz + clarinet staccato, a glockenspiel sting on the sale
ev += bass(s(2) + 0.2, ST["SUCK2"], ('C3', 'G2', 'A2', 'E2'), step=0.6, vel=.2)
ev += [dict(t=ST["SNIFF2"] + 0.3 + i * 0.3, inst='clarinet_stac', pitch=p, dur=0.25, vel=.2, pan=.2, attack=.01) for i, p in enumerate(('G4', 'A4', 'G4', 'E4'))]
ev += [dict(t=ST["SUN2"] + i * 0.1, inst='glockenspiel', pitch=p, dur=1.5, vel=.25, pan=.1, attack=.01) for i, p in enumerate(('C6', 'E6', 'G6', 'C7'))]
ev += theme(ST["SUN2"] + 0.4, speed=0.9, vel=.28) + theme(ST["SUN2"] + 0.4, inst='glockenspiel', speed=0.9, vel=.14, octv=1)
# 3 kitchen: warm (upright piano + violas), one stop on the freeze
ev += theme(s(3) + 0.3, inst='upright', speed=1.2, vel=.24, stop=7) + pad(s(3) + 0.2, ST["FREEZE3"] - s(3), ('C4', 'E4', 'G4'), vel=.1)
ev += [dict(t=ST["FREEZE3"], inst='upright', pitch='B3', dur=2.0, vel=.2, pan=0, attack=.02)]
# 4 montage: the theme fast and full of coins (pizz + xylophone + snare ticks)
ev += bass(s(4), e(4), step=0.5, vel=.24) + theme(s(4) + 0.2, speed=0.75, vel=.26) + theme(s(4) + 0.2 + 3.0, inst='xylophone', speed=0.75, vel=.18)
ev += theme(vs("tuesdays"), speed=0.7, vel=.28) + theme(ST["PIGGY4"][0], inst='glockenspiel', speed=0.7, vel=.18, octv=1)
# 5 grey: the theme with fewer instruments each bar, then one thin piano line
ev += theme(s(5) + 0.1, speed=0.9, vel=.24, stop=8) + bass(s(5), ST["GREY5"][0], step=0.6, vel=.16)
ev += theme(ST["GREY5"][0] + 0.4, inst='upright', speed=1.4, vel=.18, stop=6) + theme(ST["BDAY5"] + 0.8, inst='upright', speed=1.8, vel=.15, stop=4, minor=True)
# 6 low: silence on the storm, then one low string
ev += [dict(t=ST["MOUTH6"][0] - 1.0, inst='cellos', pitch=p, dur=e(6) - ST["MOUTH6"][0] + 1.5, vel=.13, pan=0, attack=1.5) for p in ('C2', 'G2')]
# 7 choice: running strings (spiccato) + timpani on the slam
ev += [dict(t=ST["RUN7"][0] + i * 0.18, inst='violins_spic', pitch=['C5', 'E5', 'G5', 'E5'][i % 4], dur=0.15, vel=.18, pan=.1, attack=.01) for i in range(int((ST["RUN7"][1] - ST["RUN7"][0]) / 0.18))]
ev += pad(ST["RUN7"][0], ST["SLAM7"] - ST["RUN7"][0] + 0.2, ('C3', 'G3'), inst='cellos', vel=.15, attack=0.8) + [dict(t=ST["SLAM7"], inst='timpani', pitch='C2', dur=1.5, vel=.4, pan=0, attack=.01)]
# 8 twist: a music box (glockenspiel) plays the theme slowly, in minor, over soft strings
ev += pad(vs("jar"), e(8) - vs("jar"), ('A3', 'C4', 'E4'), vel=.1, attack=1.5) + theme(ST["LABEL8"][0], inst='glockenspiel', speed=1.6, vel=.16, minor=True, stop=8)
ev += [dict(t=ST["PUSH8"] + 0.2, inst='harp', pitch=p, dur=2.0, vel=.2, pan=.1, attack=.01) for p in ('C4',)] + [dict(t=ST["PUSH8"] + 0.2 + i * 0.15, inst='harp', pitch=p, dur=2.0, vel=.2, pan=.1, attack=.01) for i, p in enumerate(('E4', 'G4', 'C5'))]
# 9 ending: the full warm theme as the colour returns
ev += theme(s(9) + 0.4, inst='upright', speed=1.3, vel=.22, stop=6)
ev += theme(ST["COLOR9"][0], inst='upright', speed=1.1, vel=.3) + theme(ST["COLOR9"][0], inst='violins', speed=1.1, vel=.1, octv=0, dur_k=1.6)
ev += pad(ST["COLOR9"][0], e(9) - ST["COLOR9"][0], ('C3', 'G3', 'E4'), vel=.12, attack=1.5) + pad(ST["COLOR9"][0], e(9) - ST["COLOR9"][0], ('C2',), inst='cellos', vel=.14, attack=1.5)
ev += theme(vs("q") - 0.3, inst='glockenspiel', speed=1.0, vel=.14, octv=1) + [dict(t=ST["HUG9"] + i * 0.2, inst='harp', pitch=p, dur=2.5, vel=.2, pan=.1, attack=.01) for i, p in enumerate(('C4', 'E4', 'G4', 'C5', 'E5'))]
ev = [dict(t=x[0], inst=x[1], pitch=x[2], dur=x[3], vel=x[4], pan=x[5], attack=.02) if isinstance(x, tuple) else x for x in ev]
score = S.room(S.render(ev, dur=D + 1), size=.5, mix=.2)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(ST["STORM6"] - 0.1, ST["MOUTH6"][0] - 1.0, 0.3)     # the storm: silence
mus = mus / (np.sqrt(np.mean(mus[mus != 0] ** 2)) + 1e-9) * 0.1
mix += mus * 1.0
open("music_credits.txt", "w").write("\n".join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items():
    x, sr = sf.read(v["file"])
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    i = int(v["start"] * SR); j = min(n, i + len(x)); voice[i:j] += x[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-14.0, last_word_end=ve("q") + 2.4)
