"""lights1 soundtrack (TREATMENT.md sound table). Music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py
(skill orchestra-score). SFX = earshot (gen_sfx.sh) + rain_synth (only in the rain shot).
Beds ONLY while their source is on screen (user 2026-12-08: no wind/ambience carpet) → mixdown.ambience_check() guards it.
Dad's song = the bond plant: he WHISTLES it (real ocarina samples). It is the theme of the score; at the return the whistle is MISSING (silence = the scare); at the twist it comes back wrong (tritone, never resolves).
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
ST["CLICK7"] = ve("rule") + 0.35                                   # hook: no. 7 goes dark
ST["POV3"] = [s(3), vs("lighton") - 0.7]                           # window: she counts 9, 11, us
ST["NUMS"] = [vs("count") + 0.1, vs("count") + 0.75, vs("count") + 1.25]
ST["SWITCH"] = vs("lighton") - 0.25                                # the ritual: Dad + Nell flip the switch together
ST["HUM1"] = [ve("nothing") + 0.35, e(3) - 0.15]                   # Dad hums going upstairs
ST["OVH4"] = [s(4), vs("someone") - 0.6]; ST["POV4"] = [ve("someone") + 0.1, ve("someone") + 2.4]
ST["SQ9"] = [ST["POV4"][0] + 0.7, ST["POV4"][0] + 1.6]; ST["CLICK9"] = ST["POV4"][0] + 1.75
ST["YARD5"] = [s(5), vs("notburned") - 0.2]; ST["INS5"] = [ve("unscrewed") + 0.1, ve("unscrewed") + 1.9]
ST["OVH6"] = [s(6), vs("them") - 0.3]; ST["POV6"] = [vs("them") - 0.3, vs("alone") - 0.2]
ST["SQ11"] = [vs("them") + 0.2, ve("them") - 0.1]; ST["CLICK11"] = ve("them")
ST["DOOROUT"] = ve("dont") + 0.25
ST["DOORIN"] = s(7) + 0.9; ST["STAIRS7"] = [ve("loose") + 0.4, ve("loose") + 2.4]; ST["REFL"] = [ve("loose") + 2.3, e(7)]
ST["TAPE"] = ve("tape") + 0.05
ST["OVH9"] = [s(9), s(9) + 2.4]; ST["LAWN9"] = [s(9) + 2.4, vs("waiting") - 0.15]; ST["BACK9"] = [ve("waiting") + 0.3, e(9)]
ST["TAPEOFF"] = s(10) + 0.75; ST["SQ13"] = [vs("nothingwrong") + 0.1, ve("nothingwrong") + 0.25]; ST["CLICK13"] = ve("nothingwrong") + 0.4
ST["HUM2"] = [ST["CLICK13"] + 0.7, e(10) - 0.2]
ST["FLICK15"] = [vs("yours") - 0.6, vs("yours") + 0.2, vs("yours") + 0.5, vs("yours") + 1.4]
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
crick_g = (region(0, e(1), 0.4) + region(*ST["OVH4"], 0.3) + region(*ST["POV4"], 0.3) + region(*ST["OVH6"], 0.3) + region(*ST["POV6"], 0.3) + region(s(9), ST["BACK9"][0], 0.5)) * 0.28
rain_g = region(s(2), e(2), 0.35) * 0.55 * (1 - 0.65 * region(TL["vo"]["lovely"]["start"] - 0.2, TL["vo"]["lovely"]["start"] + TL["vo"]["lovely"]["dur"] + 0.1, 0.25))   # rain dips under Ober's line ("Nell" was heard as "snows")
mix += load("crickets", D) * crick_g + load("rain", D) * rain_g
ambience_check({"crickets": crick_g, "rain": rain_g}, SR)
# ---------------- foley ----------------
add(load("switch"), ST["CLICK7"], 0.6)
add(load("pour"), s(2) + 0.8, 0.25)                                 # Ober's watering can (in the rain)
add(load("switch2"), ST["SWITCH"], 0.7)
add(load("stairs"), ST["HUM1"][0] + 0.1, 0.22)
sq = load("screw")
add(sq[: int((ST["SQ9"][1] - ST["SQ9"][0]) * SR)], ST["SQ9"][0], 0.16); add(load("switch"), ST["CLICK9"], 0.55)
add(load("owl"), ST["CLICK9"] + 1.6, 0.18)
add(load("walk"), ST["YARD5"][0] + 1.0, 0.18); add(variant(sq, 3)[: int(0.5 * SR)], ST["INS5"][0] + 0.3, 0.2)
add(variant(sq, 5)[: int((ST["SQ11"][1] - ST["SQ11"][0]) * SR)], ST["SQ11"][0], 0.14); add(load("switch"), ST["CLICK11"], 0.5)
add(load("cloth"), vs("alone") - 0.3, 0.3); add(load("dooropen"), ST["DOOROUT"], 0.4); add(load("doorshut"), ST["DOOROUT"] + 1.1, 0.35)
add(load("dooropen"), ST["DOORIN"], 0.45); add(load("doorshut"), ST["DOORIN"] + 1.5, 0.3)
add(variant(load("stairs"), 2), ST["STAIRS7"][0], 0.26)             # the stairs — and NO hum
add(load("tape"), ST["TAPE"], 0.35)
add(load("lawn"), ST["LAWN9"][0] + 0.2, 0.2); add(variant(load("lawn"), 4), ST["LAWN9"][0] + 0.9, 0.16)
add(load("creak"), ST["BACK9"][0] + 0.3, 0.35)
add(variant(load("tape"), 2)[: int(1.0 * SR)], ST["TAPEOFF"], 0.35)
add(variant(sq, 7)[: int((ST["SQ13"][1] - ST["SQ13"][0]) * SR)], ST["SQ13"][0], 0.2); add(load("switch"), ST["CLICK13"], 0.75)
add(load("pour"), s(11) + 0.3, 0.22)
for i, tt in enumerate(ST["FLICK15"]): add(variant(load("switch2"), 10 + i)[: int(0.15 * SR)], tt, 0.12)
# ---------------- Dad's whistle (the bond plant) ----------------
# lights1 lesson: a synthesized hum was heard by earshot as "an error buzz / chiptune", and Kokoro "hmm hmm" as plain speech →
# Dad WHISTLES instead, played on the real VSCO 2 CE ocarina recording (earshot/AudioSet: "Whistle 0.58, Whistling") + a little breath.
SONG = [("G2", .55), ("B2", .55), ("D3", .8), ("B2", .45), ("C3", .45), ("A2", .6), ("G2", 1.1)]   # the theme (low octave for the orchestra)
WHI = [(p[:-1] + str(int(p[-1]) + 3), d) for p, d in SONG]                                          # whistled 3 octaves up (G5…)
def whistle(t0, speed=1.0, wrong=False, vel=.34):
    ev = []; t = t0
    for i, (p, d) in enumerate(WHI):
        if wrong and i == 2: p = "Db6"                       # the wrong whistle: a tritone where the bright D was…
        if wrong and i == 5: p = "Ab5"
        if wrong and i == 6: break                           # …and it never comes home to G
        ev.append(dict(t=t, inst='ocarina', pitch=p, dur=d * speed * 1.04, vel=vel, pan=0.05, attack=.05)); t += d * speed
    return ev
S.seed(5)
w1 = WHI and whistle(ST["HUM1"][0], speed=(ST["HUM1"][1] - ST["HUM1"][0]) / sum(d for _, d in WHI))
w2 = whistle(ST["HUM2"][0], speed=1.35, wrong=True, vel=.3)
wb = score_to_mono(S.room(S.render(w1 + w2, dur=D + 1), size=.35, mix=.18), SR)[:n]; humbus = np.pad(wb, (0, n - len(wb)))
humbus *= 1 - region(ST["HUM1"][0], ST["HUM1"][1], 0.1) * np.clip((np.arange(n) / SR - ST["HUM1"][0]) / max(0.1, ST["HUM1"][1] - ST["HUM1"][0]), 0, 1) * 0.55   # he walks away upstairs
# ---------------- orchestra (skill orchestra-score) ----------------
S.seed(21)
THEME = SONG
def theme(t0, inst, octv=1, minor=False, vel=.35, speed=1.0, pan=0.0):
    ev = []; t = t0
    for p, d in THEME:
        nm, o = p[:-1], int(p[-1]) + octv
        if minor and nm == 'B': nm = 'Bb'
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * 1.15, vel=vel, pan=pan, attack=.06)); t += d * speed
    return ev
ev = []
# hook: low drone, tremolo creeping in, a pizz on the click
ev += [dict(t=0, inst='contrabass', pitch='G1', dur=5.6, vel=.4, pan=-.2, attack=1.0), dict(t=0.8, inst='violins_trem', pitch='D6', dur=4.6, vel=.13, pan=.3, attack=2.0),
       dict(t=1.4, inst='violins_trem', pitch='Eb6', dur=4.0, vel=.12, pan=-.3, attack=2.0), (ST["CLICK7"], 'contrabass_pizz', 'G1', 1.4, .5, 0)]
# cost: cello dissonance under "wakes up different", a bowed-vibraphone note on Ober's smile
ev += [dict(t=vs("wakes") - 0.3, inst='cellos', pitch='G2', dur=6.5, vel=.24, pan=-.2, attack=1.2), dict(t=vs("wakes") + 0.3, inst='cellos', pitch='Ab2', dur=5.8, vel=.2, pan=.2, attack=1.4),
       dict(t=vs("lovely") + 0.2, inst='vibraphone_bowed', pitch='Eb5', dur=3.0, vel=.25, pan=.1, attack=.2)]
# bond: soft pizz count on the numbers, then warm strings under the ritual; the hum carries the theme
for i, tt in enumerate(ST["NUMS"]): ev.append((tt, 'violins_pizz', ['D5', 'C5', 'Bb4'][i], .8, .3, -.2 + i * .2))
ev += [dict(t=ST["SWITCH"], inst='violas', pitch=p, dur=6.0, vel=.15, pan=.2, attack=1.0) for p in ('G3', 'D4')] + [dict(t=ST["SWITCH"], inst='contrabass', pitch='G2', dur=6.0, vel=.18, pan=0, attack=1.0)]
ev += [(ST["SWITCH"] + 0.1, 'harp', p, 2.5, .28, .1) for p in ('G3', 'B3', 'D4')]
# night 1: tremolo creeps, heartbeat timpani during the squeak, low hit on the click, then silence
ev += [dict(t=s(4) + 0.3, inst='violins_trem', pitch='G5', dur=ST["CLICK9"] - s(4) - 0.2, vel=.1, pan=.3, attack=2.5)]
t = ST["POV4"][0]
while t < ST["CLICK9"] - 0.1: ev += [(t, 'timpani', 'G1', .4, .18, 0), (t + .27, 'timpani', 'G1', .3, .12, 0)]; t += 0.9
ev += [(ST["CLICK9"], 'contrabass_pizz', 'G1', 1.5, .55, 0), (ST["CLICK9"], 'timpani', 'G1', 1.2, .25, 0)]
# morning: the theme on a lonely solo violin, minor
ev += theme(s(5) + 0.4, 'violin', octv=2, minor=True, vel=.2, speed=1.3, pan=.15)
ev += [dict(t=ST["INS5"][0], inst='cellos', pitch='Ab2', dur=4.0, vel=.2, pan=0, attack=.8)]
# night 2: two tremolo voices rub, pizz heartbeat quicker; a brass swell when Dad says he will go
ev += [dict(t=s(6) + 0.2, inst='violins_trem', pitch=p, dur=ST["CLICK11"] - s(6), vel=.11 + i * .03, pan=.3 - i * .6, attack=2.0) for i, p in enumerate(['G5', 'Ab5'])]
t = s(6) + 0.6
while t < ST["CLICK11"] - 0.1: ev += [(t, 'timpani', 'G1', .35, .2, 0)]; t += 0.7
ev += [(ST["CLICK11"], 'contrabass_pizz', 'G1', 1.5, .55, 0)]
ev += [dict(t=vs("alone") + 0.8, inst='horn', pitch='G3', dur=3.2, vel=.25, pan=-.1, attack=1.0), dict(t=vs("alone") + 0.8, inst='cellos', pitch='Db3', dur=3.6, vel=.22, pan=.1, attack=1.0),
       (vs("dont") + 0.05, 'timpani', 'G1', 1.2, .4, 0)]
# the return: NOTHING (the missing hum is the scare); one low note under "didn't hum"
ev += [dict(t=vs("didnt") + 0.6, inst='contrabass', pitch='Db2', dur=3.4, vel=.3, pan=0, attack=1.2), dict(t=ST["REFL"][0] + 0.2, inst='vibraphone_bowed', pitch='G5', dur=2.6, vel=.22, pan=.2, attack=.3)]
# valley: the theme warm on harp + cello (false hope)
ev += theme(s(8) + 0.3, 'harp', octv=2, vel=.3, speed=1.0, pan=.1)
ev += [dict(t=s(8) + 0.3, inst='cellos', pitch=p, dur=7.2, vel=.16, pan=-.1, attack=1.0) for p in ('G2', 'D3')]
# night 3: the cluster swells while the neighbours walk, stops dead when they stop
ev += [dict(t=s(9) + 0.3, inst='violins_trem', pitch=p, dur=ST["LAWN9"][1] - s(9), vel=.1 + i * .04, pan=.3 - i * .3, attack=3.0) for i, p in enumerate(['G5', 'Ab5', 'D6'])]
ev += [dict(t=s(9) + 0.3, inst='contrabass', pitch='G1', dur=ST["LAWN9"][1] - s(9), vel=.3, pan=0, attack=2.0)]
# twist: a low hit on "Light's off", the bulb squeak alone, the click → black; the wrong hum; a final low swell into the morning
ev += [(vs("lightoff") + 0.05, 'timpani', 'G1', 2.0, .5, 0), dict(t=vs("lightoff") + 0.05, inst='trombone', pitch='Db2', dur=2.2, vel=.4, pan=0, attack=.05)]
ev += [(ST["CLICK13"], 'gong', None, None, .55, 0), (ST["CLICK13"], 'bass_drum', None, None, .7, 0)]
# ending: the theme as a music box (glockenspiel) in minor
ev += theme(s(11) + 0.2, 'glockenspiel', octv=3, minor=True, vel=.2, speed=0.9, pan=.2)
ev += [dict(t=vs("yours"), inst='cellos', pitch='G2', dur=4.0, vel=.18, pan=0, attack=1.0)]
score = S.room(S.render(ev, dur=D + 1), size=.75, mix=.3)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(ST["CLICK9"] + 1.3, ST["CLICK9"] + 3.0, 0.05)      # silence after night 1's click
mus *= 1 - region(ST["STAIRS7"][0], vs("didnt") + 0.5, 0.05)          # the stairs without the hum: dead quiet
mus *= 1 - region(ST["LAWN9"][1], ST["TAPEOFF"] - 0.1, 0.03)          # they stop — everything stops
mus = mus / (np.sqrt(np.mean(mus[mus != 0] ** 2)) + 1e-9) * 0.1
mix += mus * 1.1
mix *= 1 - region(ST["CLICK13"] + 0.05, ST["HUM2"][0] - 0.05, 0.02) * 0.9   # black: only the hum is left
open("music_credits.txt", "w").write("\n".join(map(str, S.credits(sorted({x[1] if isinstance(x, tuple) else x['inst'] for x in ev})))))
voice = np.zeros(n)
BOOST = {"lightoff": 1.6, "lovely": 1.35}   # final_check: "Light's" (hushed) and "Nell" (in the rain) were not understood
for kk in BOOST: mix *= 1 - region(VO[kk]["start"] - 0.1, VO[kk]["start"] + VO[kk]["dur"] + 0.1, 0.15) * 0.45
for k, v in VO.items():
    x, sr = sf.read(v["file"])
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    x = x * BOOST.get(k, 1.0)
    i = int(v["start"] * SR); j = min(n, i + len(x)); voice[i:j] += x[: j - i]
voice += humbus * (np.sqrt(np.mean(voice[np.abs(voice) > 0.01] ** 2)) / (np.sqrt(np.mean(humbus[np.abs(humbus) > 0.01] ** 2)) + 1e-9)) * 0.55   # the whistle sits a bit under speech level
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-14.0, last_word_end=ve("yours") + 2.0)
