"""scare1b soundtrack (TREATMENT.md sound table). Music = real orchestra samples (VSCO 2 CE, CC0) through the Lemo-Opuscar sampler
(skill orchestra-score, user 2026-12-06: "du darfst mit musik"). SFX = earshot (gen_sfx.sh). Silence is an instrument:
  - after the lantern goes out (≥ 2 s nothing), before the taps (the watch AND the crickets stop: dead silence), before the twist line.
Grandpa's theme (D major, warm solo cello) is planted in the bond scene and comes back broken: minor violin (morning),
bowed vibraphone with a wrong last note (twist), music box / glockenspiel (ending).
J-cut: the door creak starts before the cut into Jonah's room. L-cut: Mom's line runs over the cut back to Jonah."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import SR, lp, hp, variant
from mixdown import finish_mix
from orchestra import S, score_to_mono
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]; s = lambda i: SC[i]["start"]
# ---- story times shared with scene.js (keep in sync!) ----
TAPW = [ve("brave") + 0.55 + i * 0.38 for i in range(3)]        # Grandpa taps the watch 3×
LANTERN_OUT = ve("grandpa") + 1.3
CRASH = ve("seven") + 0.15                                         # crash zoom on #7 with the yellow scarf
TICKSTOP = s(9) + 0.4                                              # the watch stops, the crickets stop
TAPS = [vs("dont") - 3.4 + i * 0.65 for i in range(3)]            # tap tap tap on the glass
def load(name, d=None):
    x, sr = sf.read(f"sfx/{name}.wav"); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1
    if d: x = np.tile(x, int(np.ceil(d * SR / len(x))))[:int(d * SR)]
    return x
mix = np.zeros(n)
def add(sig, at, g=1.0, buf=None):
    b = mix if buf is None else buf; i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: b[i:j] += sig[: j - i] * g
def region(a, b, fade=0.05):
    m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1
    k = max(1, int(fade * SR)); return np.convolve(m, np.ones(k) / k, 'same')
night = np.clip(region(s(2), TICKSTOP, 0.6) - region(s(5), s(6), 0.6), 0, 1)
morning = region(s(5), s(6), 0.6) + region(s(11), D, 0.6)
# ---------------- ambience ----------------
wind = load("wind", D); crick = load("crickets", D)
mix += wind * (region(0, s(2), 0.5) * 0.55 + night * 0.35 + morning * 0.45 + region(ve("me") + 0.3, s(11), 1.0) * 0.18)
mix += crick * night * 0.30
# ---------------- foley ----------------
add(load("creak"), 0.75, 0.5)                                      # hook: the head turns
wh = load("whittle"); t = s(2) + 0.5
while t < vs("because") - 0.9: add(variant(wh, int(t * 10)), t, 0.22); t += 0.95   # the knife stops before the answer
for i, tt in enumerate(TAPW): add(variant(load("tapwatch"), i), tt, 0.5)
tk = load("tick")
def ticks(a, b, g0, g1=None):
    t = a
    while t < b:
        g = g0 if g1 is None else g0 + (g1 - g0) * (t - a) / max(0.1, b - a); add(tk, t, g); t += len(tk) / SR
ticks(vs("ticks") + 0.2, s(4) - 0.4, 0.10)                         # the watch in Jonah's hands
add(load("door"), s(4) - 0.35, 0.5)                                # J-cut into Jonah's room
st = load("steps"); add(st, s(4) + 2.4, 0.18); add(load("owl"), s(4) + 4.5, 0.2)
ticks(s(6), s(7), 0.16); ticks(s(7), s(8), 0.10)
add(load("cloth"), vs("just") + 1.3, 0.4); add(load("bed"), vs("just") + 1.9, 0.35); add(load("sigh"), vs("just") + 2.5, 0.3)
ticks(s(8), TICKSTOP, 0.14, 0.75)                                  # louder and louder… then nothing
add(load("whoosh"), CRASH - 0.35, 0.45)
for i, tt in enumerate(TAPS): add(load(f"tap{i + 1}"), tt, 0.9)
add(load("gasp"), TAPS[2] + 0.45, 0.35); add(load("straw"), TAPS[2] + 1.2, 0.45)
add(load("straw"), s(10) + 1.3, 0.35); add(variant(load("cloth"), 3), s(10) + 1.1, 0.3)
add(load("crow"), s(5) + 1.2, 0.35); add(load("crow"), s(11) + 0.5, 0.4)
# ---------------- orchestra (skill orchestra-score) ----------------
S.seed(11)
THEME = [('D3', .9), ('F#3', .9), ('A3', 1.3), ('G3', .7), ('F#3', .7), ('E3', 1.0), ('D3', 2.0)]
def theme(t0, inst, oct_shift=0, minor=False, vel=.4, speed=1.0, wrong=False, pan=0.0):
    ev = []; t = t0; names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
    for i, (p, d) in enumerate(THEME):
        nm, o = p[:-1], int(p[-1]) + oct_shift
        if minor and nm == 'F#': nm = 'F'
        if wrong and i == len(THEME) - 1: nm = 'Eb'      # the last note goes wrong (twist)
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * 1.1, vel=vel, pan=pan, attack=.08)); t += d * speed
    return ev
ev = []
# A hook: low drone + a creeping tremolo cluster
ev += [dict(t=0, inst='contrabass', pitch='D2', dur=5.8, vel=.42, pan=-.2, attack=1.2), dict(t=1.0, inst='violins_trem', pitch='A5', dur=4.6, vel=.16, pan=.3, attack=2.2),
       dict(t=1.6, inst='violins_trem', pitch='Bb5', dur=4.0, vel=.14, pan=-.3, attack=2.0)]
# B cost: low dissonance swells under "every one of them"
ev += [dict(t=vs("because") - 0.4, inst='cellos', pitch='D3', dur=5.8, vel=.26, pan=-.2, attack=1.6), dict(t=vs("because") + 0.6, inst='cellos', pitch='Eb3', dur=4.8, vel=.22, pan=.2, attack=1.6),
       dict(t=vs("because") - 0.4, inst='contrabass', pitch='D2', dur=5.8, vel=.3, pan=0, attack=1.6)]
# C bond: Grandpa's theme, warm solo cello over a soft D-major pad
tb = vs("hey") + 0.3
ev += theme(tb, 'cellos', vel=.42, speed=1.15)
ev += [dict(t=tb, inst='violas', pitch=p, dur=8.6, vel=.16, pan=.2, attack=1.2) for p in ('A3', 'D4')] + [dict(t=tb, inst='contrabass', pitch='D2', dur=8.6, vel=.22, pan=0, attack=1.2)]
ev += [dict(t=TAPW[2] + 0.4, inst='harp', pitch=p, dur=2.5, vel=.3, pan=.1) for p in ('D4', 'F#4', 'A4')]
# D inciting: nothing → the lantern goes out: one low pizz + soft timpani, then silence
ev += [(LANTERN_OUT, 'contrabass_pizz', 'D2', 1.5, .55, 0), (LANTERN_OUT, 'timpani', 'D2', 1.2, .25, 0)]
# E morning: the theme in minor on a lonely solo violin
ev += theme(s(5) + 0.6, 'violin', oct_shift=2, minor=True, vel=.24, speed=1.05, pan=.15)
ev += [dict(t=s(5) + 0.4, inst='cellos', pitch=p, dur=7.6, vel=.13, pan=-.2, attack=2.0) for p in ('D3', 'A3')]
# F the count: one pizzicato per number, rising, over a quiet timpani heartbeat
for i, p in enumerate(['D5', 'E5', 'F5', 'G5', 'A5', 'Bb5']): ev.append((vs(f"n{i + 1}") + 0.02, 'violins_pizz', p, .8, .34 + i * .03, -.3 + i * .12))
t = s(6) + 0.3
while t < s(7) - 0.4: ev += [(t, 'timpani', 'D2', .4, .18, 0), (t + .27, 'timpani', 'D2', .3, .12, 0)]; t += 1.15
# H seven: the cluster creeps up… stinger on the crash zoom, a low tail that is CUT when the watch stops
ev += [dict(t=s(8) + 0.8, inst='violins_trem', pitch=p, dur=CRASH - s(8) - 0.6, vel=.12 + i * .04, pan=.3 - i * .3, attack=3.0) for i, p in enumerate(['A5', 'Bb5', 'D6'])]
ev += [(CRASH, 'gong', None, None, .75, 0), (CRASH, 'bass_drum', None, None, .85, 0), (CRASH, 'trombone', 'D2', 2.2, .7, -.2), (CRASH, 'horn', 'Eb3', 2.2, .6, .2),
       dict(t=CRASH, inst='violins_trem', pitch='Eb6', dur=2.4, vel=.45, pan=.3, attack=.02), dict(t=CRASH + 0.5, inst='contrabass', pitch='D2', dur=TICKSTOP - CRASH, vel=.3, pan=0, attack=.8)]
# I after "me.": a low swell that carries into the twist
tw = ve("me") + 0.35
ev += [dict(t=tw, inst='contrabass', pitch='D2', dur=s(11) - tw + 0.4, vel=.32, pan=0, attack=2.0), dict(t=tw + 0.8, inst='cellos', pitch='Eb3', dur=s(11) - tw - 0.4, vel=.2, pan=.2, attack=2.5)]
# J twist: the theme on bowed vibraphone — the last note goes wrong — and a low hit on "I already did."
ev += theme(s(10) + 0.4, 'vibraphone_bowed', oct_shift=1, vel=.3, speed=0.62, wrong=True, pan=-.1)
ev += [(ve("already") + 0.25, 'timpani', 'D2', 2.0, .6, 0), (ve("already") + 0.25, 'gran_cassa', None, None, .6, 0), dict(t=ve("already") + 0.25, inst='trombone', pitch='D2', dur=2.4, vel=.45, pan=0, attack=.05)]
# K ending: the theme as a music box (glockenspiel) in minor, a soft low note on "Eight?"
ev += theme(s(11) + 0.3, 'glockenspiel', oct_shift=3, minor=True, vel=.22, speed=0.75, pan=.2)
ev += [(ve("eight") + 0.1, 'contrabass_pizz', 'D2', 2.0, .4, 0), dict(t=ve("eight") + 0.1, inst='cellos', pitch='D3', dur=4.0, vel=.18, pan=0, attack=1.0)]
score = S.room(S.render(ev, dur=D + 1), size=.75, mix=.3)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(TICKSTOP, ve("me") + 0.3, 0.02)                  # the watch stops: the music stops too (dead silence)
mus = mus / (np.sqrt(np.mean(mus[mus != 0] ** 2)) + 1e-9) * 0.1
mix += mus * 1.15
mix *= 1 - region(TICKSTOP, TAPS[0] - 0.02, 0.02)                   # dead silence until the first tap (no wind, nothing)
open("music_credits.txt", "w").write("\n".join(map(str, S.credits(sorted({e[1] if isinstance(e, tuple) else e['inst'] for e in ev})))))
voice = np.zeros(n)
for k, v in VO.items():
    x, sr = sf.read(v["file"])
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    i = int(v["start"] * SR); j = min(n, i + len(x)); voice[i:j] += x[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-15.0, last_word_end=ve("you") + 2.0)
json.dump({"TAPW": TAPW, "LANTERN_OUT": LANTERN_OUT, "CRASH": CRASH, "TICKSTOP": TICKSTOP, "TAPS": TAPS}, open("story_times.json", "w"))
