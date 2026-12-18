"""level0 soundtrack. Music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py: a lonely D-minor theme (piano/cellos)
for the zero, a warm bond theme for Lia, tremolo tension for the portal, a dark dungeon, a long crescendo for the armour, an EPIC
fight cue (spiccato ostinato + drums + brass stabs on every hit) and the theme in D major on horns for the walk-out.
SFX = earshot (gen_sfx.sh). Beds only while their source is on screen. Times follow the scene/fight timing in beats.js + scene.js."""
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
F = vs("kneel") - (10.3 + 3.4)              # fight clock (beats.js segment 4, u = t - F; fight6 = 0–13.4, kneel at 13.7)
O = lambda u: F + 3.4 + u                    # old-tail clock (kneel / SYSTEM / absorb)
f = lambda u: F + u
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
    k = max(1, int(fade * SR)); c = np.concatenate([[0], np.cumsum(m)]); i = np.clip(np.arange(n) - k // 2, 0, n); j = np.clip(i + k, 0, n); return (c[j] - c[i]) / k   # moving average via cumsum (np.convolve with a 19k kernel took > 40 min)
# ---------------- beds: only with a visible source ----------------
hum_g = region(s(3), e(5), 0.4) * 0.12            # laundromat machines (scenes 3–5)
vort_g = region(s(4) + 3.0, e(5), 0.3) * 0.14      # the open portal
drone_g = region(s(6), e(7), 0.5) * 0.12           # dungeon before the armour
town_g = region(s(10), D, 0.5) * 0.08              # dawn street, people watching
mix += load("hum", D) * hum_g + load("vortex", D) * vort_g + load("drone", D) * drone_g + load("town", D) * town_g
ambience_check({"hum": hum_g, "vortex": vort_g, "drone": drone_g, "town": town_g}, SR)
# ---------------- foley ----------------
add(load("orb"), s(1) + 1.4, 0.3); add(load("fail"), s(1) + 4.7, 0.35); add(load("laugh"), s(1) + 5.2, 0.3)
for i in range(4): add(variant(load("mop"), i), s(2) + 0.3 + i * 1.3, 0.14)
for i in range(3): add(variant(load("steps"), i)[: int(0.5 * SR)], s(2) + 3.9 + i * 0.75, 0.08)
add(load("kick"), s(2) + 6.5, 0.4); add(variant(load("laugh"), 3)[: int(2 * SR)], s(2) + 7.1, 0.12)
add(load("pencil"), s(3) + 3.8, 0.22); add(variant(load("pencil"), 2), s(3) + 6.0, 0.15)
add(load("spin"), s(4) + 0.1, 0.32); add(load("portal"), s(4) + 2.9, 0.4); add(load("jump")[: int(1.2 * SR)], s(4) + 4.8, 0.2)
add(load("sys"), s(5) + 0.4, 0.3); add(load("jump"), s(5) + 6.4, 0.35); add(load("impact")[: int(1.0 * SR)], s(5) + 7.6, 0.18)
for i in range(4): add(variant(load("armorstep"), i), s(6) + 4.6 + i * 0.2, 0.22)
add(load("sys"), s(6) + 2.4, 0.25); add(load("swing"), s(6) + 5.2, 0.3); add(load("hit"), s(6) + 5.45, 0.45); add(load("impact"), s(6) + 5.45, 0.25)
add(load("sys"), s(7) + 0.3, 0.3)
add(load("rise"), s(8) + 0.0, 0.35); [add(variant(load("armor"), i), s(8) + 1.0 + i * 1.0, 0.25) for i in range(4)]; add(load("rise"), s(8) + 3.7, 0.2)
# the fight (fight6.js times)
for i in range(4): add(variant(load("drone"), i)[: int(0.6 * SR)], f(0.85 + i * 0.22), 0.06)   # shadow boils under him
add(load("rise"), f(0.9), 0.25); add(load("armor"), f(2.4), 0.35); add(load("sys"), f(2.4), 0.12)              # daggers rise → land in his hands
for i in range(3): add(variant(load("armorstep"), i), f(2.65 + i * 0.15), 0.25)
add(load("swing"), f(3.25), 0.3); add(load("clash"), f(3.45), 0.4); add(load("impact"), f(3.45), 0.3); add(load("dash"), f(3.25), 0.25)
add(load("slash"), f(3.86), 0.4); add(variant(load("slash"), 1), f(4.21), 0.4); add(load("punch"), f(3.9), 0.2); add(variant(load("punch"), 2), f(4.25), 0.2)
add(load("dash"), f(4.62), 0.35)                                                                                 # paint wipe
for i in range(6): add(variant(load("slash"), i), f(5.09 + i * 0.25), 0.38); add(variant(load("sparks"), i)[: int(0.4 * SR)], f(5.15 + i * 0.25), 0.18)
add(load("impact"), f(6.65), 0.45); add(load("shatter")[: int(0.6 * SR)], f(6.67), 0.2)                         # delayed cut
add(variant(load("swing"), 2), f(7.3), 0.3); add(load("clash"), f(7.45), 0.3); add(variant(load("swing"), 3), f(7.95), 0.3); add(load("jump")[: int(0.8 * SR)], f(7.85), 0.2)
add(variant(load("swing"), 4), f(8.45), 0.28); add(load("swing"), f(8.75), 0.3); add(load("slash"), f(8.9), 0.45); add(load("impact"), f(9.0), 0.35)
add(load("clash"), f(9.2), 0.45); add(load("sparks"), f(9.3), 0.3)
add(load("punch"), f(10.25), 0.45); add(load("dash"), f(10.45), 0.3); add(load("slash"), f(10.56), 0.4); add(load("impact"), f(10.6), 0.35); add(load("jump"), f(10.8), 0.3)
add(load("slash"), f(11.76), 0.5); add(variant(load("slash"), 2), f(11.84), 0.5); add(load("shatter"), f(11.87), 0.5)   # finisher: the X-slash breaks the sword
add(load("impact"), f(12.3), 0.6); add(variant(load("impact"), 3), f(12.35), 0.35); add(load("kneel"), f(12.35), 0.25)  # crater
add(load("kneel"), O(10.6), 0.4); add(load("glass"), O(10.3), 0.3)
add(load("sys"), O(12.0), 0.3); add(load("levelup")[: int(0.5 * SR)], O(14.15), 0.3)                            # SYSTEM: take him as your shadow? → YES
add(load("rise"), O(14.6), 0.3); add(load("drone"), O(16.6), 0.22); add(variant(load("rise"), 2), O(16.8), 0.18)  # purple → dissolves into his shadow
# walk-out
for i in range(4): add(variant(load("steps"), i)[: int(0.9 * SR)], s(10) + 0.2 + i * 1.0, 0.12)
add(load("sys"), s(10) + 7.2, 0.3); add(load("levelup"), s(10) + 7.25, 0.35)
# ---------------- orchestra ----------------
S.seed(23)
THEME = [("D4", .5), ("F4", .5), ("A4", 1.0), ("G4", .5), ("F4", .5), ("E4", 1.0), ("D4", 1.5)]
def theme(t0, inst='piano', speed=1.0, vel=.2, octv=0, major=False, stop=None, pan=0.0, k=1.1):
    ev = []; t = t0
    for i, (p, d) in enumerate(THEME):
        if stop is not None and i >= stop: break
        nm, o = p[:-1], int(p[-1]) + octv
        if major and nm == 'F': nm = 'F#'
        ev.append(dict(t=t, inst=inst, pitch=f"{nm}{o}", dur=d * speed * k, vel=vel, pan=pan, attack=.01)); t += d * speed
    return ev
def pad(t0, dur, notes, inst='violas', vel=.1, attack=1.0):
    return [dict(t=t0, inst=inst, pitch=p, dur=dur, vel=vel, pan=(-.2 + .2 * i), attack=attack) for i, p in enumerate(notes)]
def ost(t0, t1, inst='cellos_spic', notes=('D2', 'D2', 'F2', 'D2', 'G2', 'D2', 'A2', 'G2'), step=0.13, vel=.22):
    ev = []; t = t0; i = 0
    while t < t1: ev.append(dict(t=t, inst=inst, pitch=notes[i % len(notes)], dur=step * 0.9, vel=vel * (1.15 if i % 4 == 0 else 1), pan=-.1, attack=.005)); t += step; i += 1
    return ev
def drums(t0, t1, step=0.52, vel=.32):
    ev = []; t = t0; i = 0
    while t < t1: ev.append(dict(t=t, inst='gran_cassa' if i % 2 == 0 else 'toms', pitch='hit' if i % 2 == 0 else ('low' if i % 4 == 1 else 'high'), dur=0.5, vel=vel, pan=0, attack=.005)); t += step; i += 1
    return ev
def stab(t, chord=('D3', 'A3', 'D4'), vel=.32):
    return [dict(t=t, inst='trombone' if i == 0 else 'horn', pitch=p, dur=0.6, vel=vel, pan=(-.15 + .15 * i), attack=.01) for i, p in enumerate(chord)] + [dict(t=t, inst='timpani', pitch='D2', dur=1.0, vel=vel + .08, pan=0, attack=.005)]
ev = []
# 1 hook + 2 mop: lonely piano theme over low cellos; a cold timpani on LV 0
ev += pad(s(1), e(2) - s(1), ('D2', 'A2'), inst='cellos', vel=.1, attack=1.0) + theme(s(1) + 0.4, vel=.18, stop=3)
ev += [dict(t=s(1) + 4.7, inst='timpani', pitch='D2', dur=1.5, vel=.35, pan=0, attack=.005)] + theme(s(2) + 0.6, inst='piano', vel=.15, speed=1.2, stop=6)
ev += [dict(t=s(2) + 6.5, inst='cellos_pizz', pitch=p, dur=.4, vel=.25, pan=0, attack=.01) for p in ('D2',)]
# 3 bond: warm (D major), harp + soft strings
ev += pad(s(3) + 0.3, e(3) - s(3), ('D3', 'F#3', 'A3'), vel=.09, attack=1.5) + theme(s(3) + 1.0, inst='harp', major=True, vel=.17, speed=1.1)
ev += theme(s(3) + 5.6, inst='flute', major=True, vel=.12, octv=1, speed=1.1, stop=6)
# 4 + 5 portal: tremolo tension rising, timpani on "took", heartbeat drums before the jump
ev += pad(s(4) + 0.2, e(5) - s(4), ('D3', 'Eb3'), inst='violins_trem', vel=.08, attack=2.5) + pad(s(4) + 2.8, e(5) - s(4) - 2.8, ('D2', 'A2'), inst='contrabass', vel=.12, attack=1.0)
ev += [dict(t=vs("took") + 0.6, inst='timpani', pitch='D2', dur=1.5, vel=.4, pan=0, attack=.005)] + drums(s(5) + 4.9, s(5) + 6.4, step=0.45, vel=.22)
ev += [dict(t=s(5) + 6.4 + i * 0.16, inst='violins_spic', pitch=p, dur=.15, vel=.18, pan=.1, attack=.005) for i, p in enumerate(('D4', 'F4', 'A4', 'D5', 'F5', 'A5', 'D6'))]
# 6 dungeon: low brass + contrabass, the knight's own motif; silence after the hit
ev += pad(s(6), 5.4, ('D2', 'G#2'), inst='tuba', vel=.12, attack=1.0) + theme(s(6) + 2.3, inst='trombone', vel=.2, octv=-1, stop=4, speed=0.9)
ev += [dict(t=s(6) + 5.45, inst='gong', pitch=0, dur=3.0, vel=.35, pan=0, attack=.005)]
# 7 choice: one held note grows into a chord on "yes"
ev += pad(s(7) + 0.4, vs("yes") - s(7), ('D3',), inst='violins', vel=.07, attack=3.0) + pad(vs("yes"), e(7) - vs("yes") + 0.5, ('D3', 'F#3', 'A3', 'D4'), inst='violins', vel=.12, attack=0.8)
# 8 armour: crescendo (tremolo + timpani roll + horns), big hit when the eyes ignite
ev += pad(s(8), e(8) - s(8), ('D3', 'A3', 'D4'), inst='violins_trem', vel=.14, attack=4.0) + pad(s(8) + 2.0, e(8) - s(8) - 2.0, ('D2', 'A2'), inst='horn', vel=.14, attack=3.0)
ev += [dict(t=s(8) + 0.5 + i * 0.12, inst='timpani', pitch='D2', dur=.2, vel=.1 + .25 * i / 36, pan=0, attack=.005) for i in range(int((3.6) / 0.12))] + stab(s(8) + 4.3, vel=.36)
# 9 fight: spiccato ostinato + drums + brass stabs on the hits; the knight's theme on horns; a held chord on the kneel
ev += pad(f(0.85), 1.7, ('D3', 'A3', 'D4'), inst='violins_trem', vel=.1, attack=1.0)
ev += ost(f(2.6), f(11.7)) + ost(f(2.6), f(11.7), inst='violas', notes=('D3', 'F3', 'A3', 'F3'), step=0.26, vel=.12) + drums(f(2.6), f(11.6))
ev += theme(f(4.9), inst='horn', vel=.28, octv=-1, speed=0.6, stop=6)
for h in (3.45, 3.9, 4.25, 6.65, 9.0, 10.25, 10.6): ev += stab(f(h), vel=.32)
ev += stab(f(11.85), vel=.45) + stab(f(12.3), chord=('D3', 'F#3', 'A3'), vel=.5)
ev += pad(O(10.1), e(9) - O(10.1) + 0.6, ('D3', 'F#3', 'A3', 'D4'), inst='violins', vel=.12, attack=0.5) + pad(O(14.6), e(9) - O(14.6), ('D2', 'A2'), inst='cellos', vel=.12, attack=1.0)
# 10 walk-out: the theme in D major on horns, then quiet piano for the question
ev += pad(s(10), e(10) - s(10), ('D3', 'F#3', 'A3'), inst='violas', vel=.1, attack=1.5) + theme(s(10) + 0.5, inst='horn', major=True, vel=.24, speed=1.1)
ev += [dict(t=s(10) + 7.25 + i * 0.12, inst='glockenspiel', pitch=p, dur=2.0, vel=.2, pan=.1, attack=.01) for i, p in enumerate(('D5', 'F#5', 'A5', 'D6'))]
ev += theme(vs("laughed") + 0.2, inst='piano', major=True, vel=.15, speed=1.2) + pad(vs("q") - 0.3, e(10) - vs("q") + 0.6, ('D3', 'A3', 'F#4'), vel=.08, attack=1.0)
score = S.room(S.render(ev, dur=D + 1), size=.6, mix=.22)
mus = score_to_mono(score, SR)[:n]; mus = np.pad(mus, (0, n - len(mus)))
mus *= 1 - region(f(11.3), f(11.75), 0.05) * 0.75     # one breath of silence in the air before the X-slash
mus = mus / (np.sqrt(np.mean(mus[mus != 0] ** 2)) + 1e-9) * 0.1
mix += mus * 1.05
open("music_credits.txt", "w").write("\n".join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items():
    x, sr = sf.read(v["file"])
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    i = int(v["start"] * SR); j = min(n, i + len(x)); voice[i:j] += x[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, bed_db=-12.0, last_word_end=ve("q") + 2.4)
