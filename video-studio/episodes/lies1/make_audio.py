"""lies1 soundtrack. Music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py: a curious detective motif in D minor
(pizzicato + clarinet staccato + harp), low strings under the false lead, silence before the reveal, a bell-like glockenspiel on the
reveal, warm strings on the lie. SFX = earshot (gen_sfx.sh). Beds only while their source is on screen.
All shot/story times live here and go to story_times.json → scene.js reads them."""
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
ST["TEETH1"] = vs("teeth") + 0.25; ST["EMPTY1"] = vs("nobody") + 1.25
ST["RING2"] = s(2) + 0.5; ST["BADGE2"] = vs("promise") + 2.2; ST["BOX2"] = vs("electric") + 0.2
ST["Q3"] = vs("asked") + 1.3; ST["NO3"] = [vs("no") + 0.05, vs("no") + 0.35, vs("no") + 0.65]; ST["NOTONE3"] = vs("notone"); ST["SHRUG3"] = vs("shrug") + 0.3
ST["TOWER4"] = s(4) + 0.2; ST["TRAIL4"] = vs("trail"); ST["RUST4"] = vs("trail") + 1.1; ST["SHOES4"] = vs("mayor") + 0.5
ST["ASK5"] = vs("didyou"); ST["NO5"] = vs("mayorno"); ST["NOGLOW5"] = vs("noglow") - 0.1; ST["BOX5"] = vs("other") + 2.7
ST["SUN6"] = s(6); ST["CROUCH6"] = vs("stop") + 1.6; ST["RUST6"] = vs("rust") + 0.1; ST["FOLLOW6"] = [ve("rust") + 0.1, e(6)]
ST["CREAK7"] = vs("shed") + 0.3; ST["BELL7"] = vs("shed") + 1.4; ST["MONT7"] = [vs("never") + 0.2, vs("never") + 0.95, vs("never") + 1.7]
ST["BADGE8"] = vs("badge") + 0.3; ST["NICONO8"] = vs("nicono"); ST["GLOW8"] = ve("nicono") + 0.3
ST["RING9"] = [s(9) + 0.5, s(9) + 2.6]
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
birds_g = (region(0, ST["EMPTY1"], 0.3) + region(s(3), e(3), 0.3)) * 0.08
murm_g = region(s(3), vs("shrug"), 0.4) * 0.07
hum_g = region(ST["BOX5"] - 0.2, e(5), 0.3) * 0.12
crick_g = region(s(9), D, 0.5) * 0.1
mix += load("birds", D) * birds_g + load("murmur", D) * murm_g + load("hum", D) * hum_g + load("crickets", D) * crick_g
ambience_check({"birds": birds_g, "crowd": murm_g, "hum": hum_g, "crickets": crick_g}, SR)
# ---------------- foley ----------------
add(load("glowstep"), ST["TEETH1"], 0.3); add(load("glow"), ST["TEETH1"] + 0.05, 0.3); add(load("drone")[: int(2.5 * SR)], ST["EMPTY1"], 0.25)
add(load("bell"), ST["RING2"], 0.35); add(variant(load("bell"), 2), ST["RING2"] + 1.6, 0.2); add(load("badge"), ST["BADGE2"], 0.3); add(load("hum")[: int(1.5 * SR)], ST["BOX2"], 0.2)
add(load("steps"), s(3) + 0.1, 0.08); add(load("scribble"), ST["Q3"], 0.3)
for i, t in enumerate(ST["NO3"]): add(variant(load("glowstep"), i)[: int(0.25 * SR)], t, 0.0)
add(load("snap"), ST["NOTONE3"] + 0.4, 0.3)
add(load("stairs"), ST["TRAIL4"] - 0.2, 0.25); add(load("glow"), ST["TRAIL4"] + 0.1, 0.18); add(load("rust"), ST["RUST4"], 0.12); add(load("reveal"), ST["SHOES4"], 0.3)
add(load("steps")[: int(1.0 * SR)], ST["ASK5"] - 0.6, 0.1); add(load("reveal")[: int(1.0 * SR)], ST["NOGLOW5"], 0.12)
add(load("cloth"), ST["CROUCH6"], 0.2); add(load("rust"), ST["RUST6"], 0.35); add(load("run"), ST["FOLLOW6"][0], 0.18)
add(load("creak"), ST["CREAK7"], 0.4); add(load("polish"), ST["BELL7"] - 0.2, 0.12); add(load("reveal"), ST["BELL7"], 0.35)
for t in ST["MONT7"]: add(load("flash"), t - 0.08, 0.25)
add(load("badge"), ST["BADGE8"], 0.3); add(load("glowstep"), ST["GLOW8"], 0.35); add(load("glow"), ST["GLOW8"] + 0.05, 0.25)
add(load("bellsoft"), ST["RING9"][0], 0.3); add(variant(load("bellsoft"), 2), ST["RING9"][1], 0.25)
# ---------------- orchestra: the detective motif ----------------
S.seed(17)
MOTIF = [("D4", .5), ("F4", .25), ("A4", .25), ("G4", .5), ("F4", .25), ("E4", .25), ("D4", .5), ("A3", .5)]
def motif(t0, inst='violins_pizz', speed=1.0, vel=.25, octv=0, stop=None, pan=0.0, major=False, dur_k=1.2):
    ev = []; t = t0
    for i, (p, d) in enumerate(MOTIF):
        if stop is not None and i >= stop: break
        nm, o = p[:-1], int(p[-1]) + octv
        if major and nm == 'F': nm = 'F#'
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * dur_k, vel=vel, pan=pan, attack=.01)); t += d * speed
    return ev
def pad(t0, dur, notes, inst='violas', vel=.1, attack=1.0):
    return [dict(t=t0, inst=inst, pitch=p, dur=dur, vel=vel, pan=(-.2 + .2 * i), attack=attack) for i, p in enumerate(notes)]
def bass(t0, t1, notes=('D2', 'A1', 'Bb1', 'A1'), inst='cellos_pizz', step=0.6, vel=.22):
    ev = []; t = t0; i = 0
    while t < t1: ev.append(dict(t=t, inst=inst, pitch=notes[i % len(notes)], dur=0.4, vel=vel, pan=-.1, attack=.01)); t += step; i += 1
    return ev
ev = []
# 1 hook: one harp note on the glow, a low string on the empty tower
ev += [dict(t=ST["TEETH1"], inst='harp', pitch=p, dur=1.5, vel=.18, pan=.1, attack=.01) for p in ('A4',)] + pad(ST["EMPTY1"], e(1) - ST["EMPTY1"] + 0.5, ('D2', 'A2'), inst='cellos', vel=.14, attack=0.3)
# 2 the warm ritual (major) → the mayor's threat (minor, low)
ev += motif(s(2) + 0.6, inst='upright', speed=1.2, vel=.2, major=True, stop=6) + pad(s(2) + 0.4, vs("promise") - s(2), ('D3', 'F#3', 'A3'), vel=.09)
ev += pad(vs("electric") - 0.3, e(2) - vs("electric") + 0.3, ('D2', 'Bb2'), inst='cellos', vel=.13, attack=0.5)
# 3 the investigation: the detective motif on pizz + clarinet staccato
ev += bass(s(3) + 0.2, e(3) - 0.5) + motif(s(3) + 0.4, speed=0.9) + motif(s(3) + 0.4 + 3.6, inst='clarinet_stac', speed=0.9, vel=.18, pan=.2)
ev += motif(vs("shrug") - 0.2, inst='harp', speed=1.1, vel=.14, stop=4)
# 4 the false lead: tension builds, timpani on the shoes
ev += bass(s(4) + 0.2, ST["SHOES4"], step=0.45, vel=.25) + pad(vs("trail"), ST["SHOES4"] - vs("trail"), ('D3', 'Eb3'), inst='violins', vel=.08, attack=1.5)
ev += [dict(t=ST["SHOES4"], inst='timpani', pitch='D2', dur=1.5, vel=.38, pan=0, attack=.01)]
# 5 false calm: the motif slow on upright
ev += motif(ST["NOGLOW5"] + 0.3, inst='upright', speed=1.3, vel=.18, stop=6) + pad(ST["BOX5"] - 0.2, e(5) - ST["BOX5"], ('D2', 'Ab2'), inst='cellos', vel=.12, attack=0.4)
# 6 pressure: faster pizz, strings rise
ev += bass(s(6) + 0.2, e(6) - 0.4, step=0.35, vel=.24) + motif(ST["RUST6"] + 0.2, speed=0.7, vel=.26) + motif(ST["RUST6"] + 0.2, inst='violins_spic', speed=0.7, vel=.14, octv=1)
ev += pad(s(6) + 0.5, e(6) - s(6), ('A2', 'D3', 'F3'), inst='violas', vel=.1, attack=2.0)
# 7 reveal: silence on the door, then a bell-like glockenspiel motif + soft strings
ev += [dict(t=ST["BELL7"] + i * 0.12, inst='glockenspiel', pitch=p, dur=2.0, vel=.22, pan=.1, attack=.01) for i, p in enumerate(('D5', 'F5', 'A5'))]
ev += pad(ST["BELL7"], e(7) - ST["BELL7"], ('D3', 'F3', 'A3'), vel=.1, attack=1.5) + motif(vs("made") + 0.3, inst='glockenspiel', speed=1.5, vel=.13, stop=6)
ev += [dict(t=t, inst='timpani', pitch='A1', dur=0.6, vel=.22, pan=0, attack=.01) for t in ST["MONT7"]]
# 8 the lie: held strings, one harp chord on the glow (warm, major)
ev += pad(vs("badge"), ST["GLOW8"] - vs("badge"), ('D2', 'A2'), inst='cellos', vel=.12, attack=1.0)
ev += pad(ST["GLOW8"], e(8) - ST["GLOW8"] + 0.5, ('D3', 'F#3', 'A3', 'D4'), inst='violins', vel=.1, attack=1.0) + [dict(t=ST["GLOW8"] + i * 0.14, inst='harp', pitch=p, dur=2.5, vel=.2, pan=.1, attack=.01) for i, p in enumerate(('D4', 'F#4', 'A4', 'D5'))]
# 9 ending: the motif in major, quiet, with the bell
ev += motif(s(9) + 1.2, inst='upright', speed=1.2, vel=.18, major=True) + pad(s(9) + 0.5, e(9) - s(9), ('D3', 'A3', 'F#4'), vel=.09, attack=1.5)
score = S.room(S.render(ev, dur=D + 1), size=.5, mix=.2)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(ve("rust") + 1.0, ST["BELL7"] - 0.1, 0.3) * 0.85     # hold the breath before the shed door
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
