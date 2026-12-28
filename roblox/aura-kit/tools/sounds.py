"""The aura's own sounds: energy, not a camp fire. Built from many real recordings (BigSoundBank, CC0), all in ONE file, so that one upload is enough.
  SFX_LIB=<folder with the recordings> python3 tools/sounds.py <out folder> [name part ...]   -> <out>/AuraKit.ogg + <name>.wav, src/AuraKit/Tones.luau (where each one lies)
Recordings: video-studio/shared/sfx_designer.py fetch <folder> <every number in this file and in move-kit/tools/sound_words.py>. Needs numpy scipy soundfile, ffmpeg.
Words are the same as in move-kit/tools/sound_words.py. A charge is exactly as long as the gathering in Look.luau minus GAPS (the held breath before the blast)."""
import os, re, subprocess, sys
os.environ.setdefault('OMP_NUM_THREADS', '1')
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ROOT, '../move-kit/tools'))
import numpy as np, soundfile as sf
from sounds import D, LIB, rush, low
from sound_words import *
RISE = [float(x) for x in re.findall(r'\{ rise = ([\d.]+)', open(ROOT + '/src/AuraKit/Look.luau').read())]
GAP = .11  # seconds of nothing before the blast: this makes it big, not more volume
T = 2.2    # every sound is built around this second
def RES(*n, q=70): return {'op': 'resonate', 'notes': list(n), 'q': q}
def TR(f, d): return {'op': 'trem', 'f': f, 'depth': d}
def BAND(f, o): return {'op': 'band', 'f': f, 'oct': o}
PI = lambda x: {'op': 'pitch', 'x': x}
A2, D3, E3, A3, D4, E4, A4 = 110, 146.8, 164.8, 220, 293.7, 329.6, 440
B = {}
def add(name, layers, lv, loop=0, long=3.2, phone=35): B[name] = (flat(layers), lv, loop, long, phone)

# ---- words of energy
def ship(t0, d, g, k=1., f='2035', a=1.35, lp=2600, **kw): return [L(f, a, d * (np.mean(k) if np.isscalar(k) else max(v for _, v in k)) + .3, t0, g, S(k), LP(lp), **{'fade': [d * .3, d * .3], **kw})]  # a machine from somewhere else glides by
def choir(t0, d, g, notes, env, a=8, q=80): return [L('0152', a, d * 1.1, t0, g, RES(*notes, q=q), S(1.), ENV(*env), W(1.6), hall=.2, fade=[.03, .03])]  # wind sings a chord
def volt(t0, d, g, k=.8, dens=None, n=26, seed=1): return [L('0950', .4, 3, t0, g, TAME(.4), GR(d, n, .07, (.7 * k, 1.25 * k), dens or [[0, .3], [d, 1]], seed), LP(3400), W(1.6), fade=[.02, .03])]  # electricity that jumps, never a steady buzz
def lick(t, g, k=1., i=0, p=0.): return [H('0952', [2.74, 2.94, 3.4, 8.14][i % 4], .22, t, g, S(1.18 * k), TAME(.45), DI(5, .4), HP(260), LP(4600), pan=p, room=.3, fade=[.001, .15]), H('1997' if i % 2 else '1998', 0, .25, t, g - 3, S(.62 * k), HP(200), LP(3800), pan=-p, room=.3, fade=[.001, .12]), H('3184', 14.22, .5, t, g - 6, S(1.7 * k), DI(8, .5), BAND(1300, 2.2), pan=p, fade=[.001, .3])]
def air(t, g, k=1., i=0, p=0.): f, a, d, v = [('0572', 7.42, .7, .62), ('0573', 9.3, .6, .6), ('2035', 1.4, 1.2, .95), ('1800', .06, .6, .5)][i % 4]; return [L(f, a, d, t - .05, g, S([[0, v * k * .8], [.18, v * k * 1.25], [.8, v * k * .7]]), LP(3000), W(1.6), pan=[[0, p], [.7, -p]], fade=[.07, .3])]
def dive(t, f0, f1, d, g): return [L_ for L_ in [{'name': 'dive', 'at': t, 'gain': g, 'src': {'gen': 'tone', 'f': [[0, f0], [d * .12, f0 * .62], [d * .4, (f0 * .3 + f1 * .7)], [d, f1]], 'dur': d, 'partials': [[1, 1], [2, .3], [3, .12]]}, 'chain': [DI(7, .5), ENV((0, 0), (d * .25, -3), (d, -40))], 'fade': [.003, d * .45]}]]

# ---- the gathering, a story in sound that follows the poses second by second: almost nothing at first, single events, then everything is pulled in, then silence
SURGE = [[float(v) for v in x.split(',')] for x in re.findall(r'surge = \{ ([\d., ]+) \}', open(ROOT + '/src/AuraKit/Look.luau').read())]
def drop(t, g, k=1.): return dive(t, 88 * k, 34, .9, g) + [H('2340', 0, 1.2, t, g - 4, S(.42 * k), DI(7, .5), LP(700), fade=[.01, .7])]  # something heavy settles, soft at the edge
def swell(t, d, g, k=1.): return [L('0152', 22, d * 1.7, t - .12, g, S([[0, .6 * k], [d * .35, 1.5 * k], [d, .7 * k]]), DI(6, .4), SW((0, 260), (d * .3, 2500), (d, 300)), ENV((0, -30), (d * .3, 0), (d * .6, -9), (d, -38)), W(1.8), fade=[.04, .3])]  # the fire rears up
def pull(t, d, n): return [  # everything flies towards him: rises, gets denser and brighter, and breaks off
         L('0722', 6, d, t, -13, TAME(), S([[0, .3], [d, .7 + .05 * n]]), SW((0, 300), (d * .6, 1100), (d, 3200)), ENV((0, -30), (d * .5, -10), (d * .92, 0), (d, -1)), fade=[.05, .012]),
         L('0152', 6, d * 2, t, -6, S([[0, .8], [d, 1.7]]), SW((0, 350), (d, 3200)), ENV((0, -26), (d * .5, -9), (d * .95, 0), (d, -1)), W(1.8), pan=[[0, -.6], [d * .4, .6], [d * .75, -.4], [d, 0]], fade=[.04, .012]),
         L('0671', 12.2, 1.5, t, -10, ST(4), GR(d, int(70 * d) + 20, .14, (.7, 1.6), [[0, .05], [d, 1]], n), SW((0, 600), (d, 3800)), ENV((0, -22), (d * .9, 0), (d, -1)), W(1.7), fade=[.04, .012]),
         L('1484', .1, d * .75, t + d, -10, S(.72), REV, LP(2600), ends=True, fade=[d * .4, .01]),
         {'name': 'climb', 'at': t, 'gain': -14 + n, 'src': {'gen': 'tone', 'f': [[0, 46], [d, 100 - 6 * n]], 'dur': d, 'partials': [[1, 1], [2, .35]]}, 'chain': [DI(6, .4), ENV((0, -20), (d * .9, 0), (d, -2))], 'fade': [.05, .012]}] + volt(t, d, -15, 1.05, [[0, .1], [d * .85, 1]], int(16 + 14 * d), n)
def charge(n):
    d = RISE[n - 1] - GAP
    x = choir(T, d, -13 + n, [73.4, A2, D3], [(0, -30), (d * .25, -10), (d * .8, -4), (d, -8)], q=60) + [L('0296', .5, min(8, d + .3), T, -13, S([[0, .7], [d, .95]]), DI(6, .5), SW((0, 160), (d, 500)), ENV((0, -26), (d * .3, -6), (d, 0)), fade=[.2, .012])]
    for i, s in enumerate(SURGE[n - 1]): k = 1.05 - .06 * i - .07 * n; x += swell(T + s, .75, -5 + i * .5, k) + air(T + s - .05, -8, k, i + n, .4 * (-1) ** i) + lick(T + s + .03, -13, k * 1.05, i, .6 * (-1) ** i) + choir(T + s - .1, .9, -10, ([D3, A3], [D3, D4], [A3, E4], [D4, A4])[(i + n) % 4], [(0, -26), (.2, 0), (.9, -34)], q=30) + drop(T + s, -15, 1.1)
    if n == 1: x += swell(T + 1.2, .7, -8, 1.25) + lick(T + 1.21, -10, 1.15, 1) + drop(T + 2.02, -5, 1.25) + stone(T + 2.02, -13, .7) + volt(T + 1.3, .7, -20, 1.2, [[0, .3], [.7, .8]], 12, 2) + pull(T + 1.55, d - 1.55, 1)
    if n == 2: x += rubble(T + .7, 1.6, -15, .6, 40) + groan(T + .5, 1.9, -23, .45) + drop(T + 2.05, -3, 1.) + lick(T + 2.09, -12, .9, 3) + pull(T + 2.2, d - 2.2, 2) + rubble(T + 2.4, d - 2.4, -15, .7, 34)
    if n == 3: x += lick(T + 1.24, -5, .8, 0) + ship(T + 1.24, .9, -11, [[0, 2.2], [.9, 1.]], fade=[.004, .5]) + drop(T + 1.25, -6, .9) + rubble(T + 2.6, 2.1, -13, .55, 60) + stone(T + 2.6, -10, .55) + low(T + 2.5, 2.4, -13) + groan(T + 2.7, 2., -23, .42) + choir(T + 2.6, 2.3, -7, [D3, A3, D4, E4], [(0, -26), (1.4, 0), (2.3, -20)]) + pull(T + 4.5, d - 4.5, 3) + rubble(T + 4.7, d - 4.7, -14, .7, 40) + drop(T + 4.72, -7, .8)
    return x
for n, lv in ((1, -7), (2, -4), (3, -2)): add(f'charge{n}', charge(n), lv, long=RISE[n - 1] - GAP)

# ---- the blast: crack, punch, weight, body, wall of air, electricity, tail. Each level has its own body, not only more volume.
def crack(t, g, k=.6): return [H('1808', 0, .3, t, g, S(k), DI(10, .4), LP(4200), fade=[.001, .2], room=.3), H('1997', 0, .25, t, g - 3, S(k * .8), DI(6, .4), LP(3600), fade=[.001, .15])]
def punch(t, g, k=.5): return [H('2340', 0, 1.6, t, g, S(k), DI(9, .5), LP(1700), fade=[.002, .7])]
def body(t, g, f='3180', a=4.1, d=2.2, mid=500, long=1.3): return [L(f, a, d, t, g, DI(16, .5), BAND(mid, 3.6), ENV((0, 0), (.18, -3), (long * .5, -11), (long, -36)), fade=[.003, .5], hall=.12)]
def wall(t, d, g): return [L('0152', 22, d * 1.4, t, g, S(1.15), DI(9, .5), SW((0, 4000), (d * .35, 1500), (d, 260)), ENV((0, -5), (.05, 0), (d * .5, -9), (d, -40)), W(1.9), fade=[.008, d * .4])]
def sky(t, g, k=1., p=0.): return [H('1808', 0, .3, t, g, S(.66 * k), DI(9, .4), LP(4000), pan=p, fade=[.001, .2], room=.4)] + body(t + .01, g - 4, '3115', 1.5, 2.2, 420, 1.3) + lick(t, g - 5, .85 * k, 2, p) + dive(t, 110 * k, 38, .7, g - 3)  # a bolt out of the sky
add('fist', crack(T, -5, .62) + punch(T, -2, .62) + dive(T, 125, 40, .9, -4) + stone(T, -10, .7) + lick(T + .02, -8, .9, 0, .4) + lick(T + .1, -12, 1.1, 1, -.5) + body(T, -11, '3184', 14.22, 1.2, 560, .8) + volt(T + .05, .7, -16, 1.1, [[0, 1], [.7, .05]], 18) + ship(T, 1.1, -15, [[0, 1.7], [1.1, .6]], fade=[.004, .8]), 0, long=1.5, phone=28)
add('burst1', crack(T, -2, .72) + punch(T, -1, .72) + dive(T, 135, 48, .8, -6) + body(T, -10, '3184', 14.22, 1.4, 620, .8) + wall(T + .01, .8, -9) + air(T + .03, -8, 1.1) + lick(T + .05, -11, 1.05, 0, .5) + lick(T + .16, -15, 1.2, 1, -.6) + ship(T, 1.2, -15, [[0, 1.8], [1.2, .7]], fade=[.004, .8]), -1, long=1.7, phone=30)
add('burst2', crack(T, -1, .58) + punch(T, 0, .56) + dive(T, 120, 38, 1.4, -4) + body(T, -8) + body(T + .1, -14, '3115', 1.5, 2.4, 420, 1.6) + wall(T + .01, 1.1, -10) + air(T + .02, -9, .8, 1) + air(T + .13, -9, .7, 2) + rubble(T + .12, 1.1, -17, .7, 34) + stone(T + .01, -12, .55)
    + lick(T + .07, -13, .95, 1, -.6) + lick(T + .2, -16, 1.05, 2, .7) + lick(T + .42, -20, 1.2, 3, -.3) + ship(T, 2, -11, [[0, 1.6], [2, .5]], fade=[.004, 1.3]) + choir(T + .15, 1.9, -19, [D3, A3, D4], [(0, -20), (.3, 0), (1.9, -40)]) + sky(T + .31, -11, 1.1, .6) + sky(T + .54, -14, .95, -.6) + swell(T + .1, 1.6, -9, .8), 2, long=2.9, phone=26)
add('burst3', crack(T, -1, .5) + crack(T + .055, -8, .42) + punch(T, 0, .46) + dive(T, 105, 30, 2.4, -2) + body(T, -7) + body(T + .06, -12, '3183', 7.5, 3, 300, 2.2) + body(T + .5, -19, '3182', 4.2, 3, 260, 2.4) + wall(T + .01, 1.6, -9) + air(T + .02, -9, .6, 3) + air(T + .16, -9, .55, 1) + rubble(T + .1, 1.8, -15, .6, 60)
    + stone(T + .01, -10, .48) + stone(T + .85, -22, .6, .5) + lick(T + .06, -12, .85, 0, .6) + lick(T + .19, -14, .95, 3, -.7) + lick(T + .36, -17, 1.1, 1, .3) + lick(T + .7, -21, 1.2, 2, -.5) + ship(T, 3.2, -9, [[0, 1.5], [.8, .55], [3.2, .42]], fade=[.004, 2])
    + choir(T + .5, 3, -14, [D3, A3, D4, E4, A4], [(0, -34), (1.1, 0), (1.7, -4), (3, -40)]) + sing(T + .4, 2.6, -17, .38, .56) + sky(T + .31, -8, 1.05, .6) + sky(T + .54, -11, .85, -.7) + sky(T + .77, -12, 1.1, .3) + sky(T + 1., -15, .9, -.4) + swell(T + .1, 2.2, -7, .7), 4, long=4.3, phone=24)

# ---- while it burns: the energy throbs and breathes. A flat hum or hiss is a machine or rain to the ear; this opens and closes `hz` times a second, every fourth
# time stronger, and swells `slow` times over the loop. All cycles fit into the loop, every level has its own length, so that nothing repeats together.
def wah(d, hz, lo, hi, deep=1.):
    p, e = [], []; n = int(round((d + 2.2) * hz))
    for i in range(n + 1): t = i / hz; a = 1. if i % 4 == 0 else (.55, .72, .5)[i % 4 - 1]; p += [[t, lo], [t + .3 / hz, lo + (hi - lo) * a], [t + .85 / hz, lo * 1.1]]; e += [[t, -9 * deep], [t + .28 / hz, -3 * (1 - a)], [t + .85 / hz, -9 * deep]]
    return [SW(*p), ENV(*e)]
def core(n, d, hz, slow, notes, lo, hi):
    m = d + 2.2; sl = slow / d
    return [L('0152', 8, m * 1.1, 1, -6, RES(*notes, q=60), DI(5, .4), *wah(d, hz, lo, hi), TR(sl, .5), W(1.6)),                          # the wind sings a chord, the throb opens it
            L('0296', .5, 8, 1, -9, S(.95 - .1 * n), LOOP(m, .8), DI(6, .5), *wah(d, hz, lo * .7, hi * .5, .8), TR(sl, .4)),              # didgeridoo: the chest of it
            L('1109', 13, 6, 1, -15, S(.5 - .06 * n), LOOP(m, 1.2), LP(1100), TR(sl * 2, .5)),                                            # singing bowl: a warm floor under it
            L('0152', 24, m * 1.1, 1, -13, {'op': 'flange', 'ms': 4, 'f': sl * 2}, *wah(d, hz, 500, 2600), TR(sl, .7), W(1.8))]             # air that is torn along
add('core1', core(1, 16 / 3, 3, 1, [D3, A3, D4], 260, 1300), -16, 16 / 3); add('core2', core(2, 24 / 3.8, 3.8, 2, [A2, D3, A3, E4], 230, 1700), -14, 24 / 3.8); add('core3', core(3, 32 / 4.4, 4.4, 2, [73.4, A2, D3, A3, D4], 200, 2100), -13, 32 / 4.4)
add('air', [L('0152', 21.5, 7, 1, -7, S(1.), {'op': 'flange', 'ms': 3, 'f': .5}, *wah(4, 2.5, 800, 2700, .45), W(1.8)), L('0671', 12.2, 2, 1, -12, GR(6.4, 90, .2, (.5, .95), None, 3), LP(2400), W(1.7)), L('0152', 8, 7, 1, -11, RES(D3, A3, D4, q=30), TR(.5, .5))], -11, 4.)
add('void', [L('0152', 8, 10, 1, -8, RES(D3, A3, D4, E4, A4, q=95), TR(2 / 6.5, .6), LP(2400), W(1.8), hall=.3), L('1109', 13, 6, 1, -10, S(.42), LOOP(8.8, 1.2), LP(1500), TR(3 / 6.5, .5)), L('2034', 5.5, 6, 1, -12, S(.8), LOOP(8.8, 1.), LP(420), DI(6, .5), TR(1 / 6.5, .5))], -15, 6.5)

# ---- things that happen now and then
for i, (k, g) in enumerate(((1., 0), (.84, 1), (1.16, -1), (.93, 0))):
    add(f'flare{i + 1}', air(T, -4, k, i, .5) + air(T + .1, -9, k * .8, i + 1, -.5) + [L('0152', 22, 1.4, T - .06, -6, S([[0, .8 * k], [.2, 1.6 * k], [.9, .8 * k]]), SW((0, 400), (.18, 2900), (.9, 400)), ENV((0, -26), (.16, 0), (.45, -8), (.95, -36)), W(1.7), fade=[.03, .3])]
        + choir(T - .06, 1., -7, ([D3, A3], [A3, E4], [D3, D4], [A2, D3])[i], [(0, -30), (.18, 0), (1., -36)], q=26) + [L('0296', 1 + i, .8, T - .05, -12, S(1.1 * k), DI(6, .5), LP(900), ENV((0, -24), (.18, 0), (.75, -34)), fade=[.03, .2])]
        + (lick(T + .12, -14, 1.05 * k, i, .5) + lick(T + .27, -19, 1.15 * k, i + 2, -.5) if i % 2 == 0 else volt(T + .1, .5, -22, 1., [[0, .3], [.2, 1], [.5, .1]], 14)), -9, long=1.1)
    add(f'zap{i + 1}', lick(T, -4, k, i) + [H(('1998', '2001', '1997', '2208')[i], (0, 0, 0, .2)[i], .3, T, -6, S((.8, .55, .45, .9)[i]), DI(5, .4), LP(3600), fade=[.001, .15])] + [lick(T + (.05, .09, .035, .12)[i], -9, 1.2 * k, i + 1, .4), lick(T + .06, -10, .9, i + 3), [], lick(T + .05, -12, 1.3, i + 2) + lick(T + .17, -13, 1., i)][i] + volt(T + .03, .3, -14, 1.2 * k, [[0, 1], [.3, .1]], 9, i + 3) + dive(T, 150 * k, 70, .2, -13), -12, long=(.45, .6, .4, .7)[i])
add('go', air(T + .04, -5, .75, 0, .6) + air(T + .14, -8, .6, 2, -.4) + [L('0152', 22, 1.8, T - .06, -7, S([[0, .7], [.3, 1.7], [1.2, .9]]), SW((0, 300), (.28, 2800), (1.2, 500)), ENV((0, -28), (.25, 0), (.6, -8), (1.2, -36)), W(1.8), fade=[.04, .4])] + choir(T - .05, 1.2, -9, [D3, A3, D4], [(0, -30), (.3, 0), (1.2, -36)], q=30) + lick(T + .2, -19, 1.1, 1), -7, long=1.3)
add('jump', air(T + .03, -5, .95, 0, .3) + air(T + .12, -8, 1.1, 2, -.3) + [L('0152', 22, 1.6, T, -7, S([[0, .8], [.5, 2.], [.9, 1.8]]), SW((0, 500), (.4, 3000), (.9, 900)), ENV((0, -14), (.12, 0), (.5, -9), (.95, -36)), W(1.7), fade=[.02, .4])] + choir(T, .9, -9, [D3, A3], [(0, -16), (.15, 0), (.9, -36)], q=30) + lick(T + .04, -17, 1.15, 0) + volt(T + .06, .5, -19, 1.2, [[0, 1], [.5, .1]], 12), -6, long=1.1)
add('land1', punch(T + .02, -7, .52) + dive(T + .01, 98, 42, .6, -5) + body(T + .03, -9, '3184', 14.22, 1., 380, .62) + air(T + .09, -14, .5, 2, .4) + stone(T + .04, -16, .5) + [L('0152', 22, 1.4, T + .02, -13, S([[0, 1.1], [1., .5]]), SW((0, 1300), (.8, 240)), ENV((0, -8), (.06, 0), (1., -36)), W(1.7), fade=[.02, .4])], -7, long=1.)
add('land2', crack(T, -8, .55) + punch(T, -3, .56) + dive(T, 115, 36, 1.1, -5) + body(T, -10, '3115', 1.5, 2, 420, 1.1) + stone(T, -9, .52) + rubble(T + .06, 1.1, -15, .7, 32) + wall(T + .01, 1.1, -9) + lick(T + .05, -16, .95, 3, .4) + ship(T, 1.2, -14, [[0, 1.4], [1.2, .5]], fade=[.004, .8]), 1, long=2., phone=26)
add('off', air(T + .05, -7, .8, 1, .4) + [L('0152', 22, 1.8, T, -7, S([[0, 1.5], [1.4, .5]]), SW((0, 2800), (.5, 1100), (1.4, 200)), ENV((0, -10), (.1, 0), (.6, -9), (1.4, -38)), W(1.7), fade=[.02, .5])] + choir(T, 1.6, -7, [D3, A3, D4], [(0, -12), (.12, 0), (.7, -9), (1.6, -40)], q=40)
    + [L('0296', .5, 1.6, T, -10, S([[0, 1.25], [1.4, .55]]), DI(6, .5), SW((0, 1200), (1.4, 160)), ENV((0, -14), (.1, 0), (1.4, -34)), fade=[.03, .5])] + lick(T + .26, -17, .9, 2, .5) + lick(T + .55, -21, .8, 0, -.5) + volt(T + .2, .8, -19, 1., [[0, 1], [.8, .05]], 14) + mist(T + .1, 1.2, -14), -9, long=1.8)


def share(y): F = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / D.R); s = F.sum() + 1e-12; return lambda a, b: F[(f >= a) & (f < b)].sum() / s
def bend(y, k): return np.fft.irfft(np.fft.rfft(y) * k(np.maximum(np.fft.rfftfreq(len(y), 1 / D.R), 1)), len(y))
def top(y): return D.rms(np.stack([y, y], 1), 4800).max() + 1e-9
def render(job):
    n, (LL, lv, loop, long, phone) = job; N = D.N(T + 9); d, w, h = (np.zeros((N, 2)) for _ in range(3))
    for l in LL: l.setdefault('sound', n)
    for l in D.spread(LL):
        y, i = D.layer(l, LIB); y = y[max(0, -i):]; i = max(0, i); y = y[:max(0, N - i)]; d[i:i + len(y)] += y; w[i:i + len(y)] += y * l.get('room', .1); h[i:i + len(y)] += y * l.get('hall', 0)
    if 'charge' not in n and 'loop' != loop:
        for src, sec, dark in ((w, 1., 3600), (h, 2.6, 2600)): q = D.room(sec, dark, 3); d = d + np.stack([D.fftconvolve(src[:, c], q[:, c])[:N] for c in (0, 1)], 1)
    d = D.flt(d, 30, 'hp'); d = d + .5 * D.flt(np.tanh(D.flt(d, 170, 'lp') * 4) / 4, 180, 'hp')  # what a phone cannot play gets a voice a phone can play
    y = d.mean(1); y = y[D.N(2):] if loop else y[D.N(T - (.004 if n not in ('go', 'jump') and 'flare' not in n else .06)):]; y = y[:D.N(loop + 1.) if loop else D.N(long)]
    for _ in range(9):  # soft for the ear
        s = share(y)
        if s(2500, 6000) < .17 and s(6000, 2e4) < .06: break
        y = bend(y, lambda f: 1 / (1 + .28 / (1 + (2300 / f) ** 6)))
    for _ in range(12):  # enough for a small speaker, but a blast keeps its weight
        if share(y)(260, 3200) * 100 > phone: break
        y = bend(y, lambda f: 1 / (1 + .22 / (1 + (f / 200) ** 5)))
    if loop:  # the end runs into the start
        m, j = D.N(loop), D.N(1.); k = np.linspace(0, 1, j); y = y[:m + j]; y[:j] = y[:j] * np.sqrt(k) + y[m:m + j] * np.sqrt(1 - k); y = y[:m]; e = np.sqrt(np.convolve(np.tile(y, 3) ** 2, np.ones(19200) / 19200, 'same'))[m:2 * m] + 1e-6; y = y * (np.median(e) / e) ** .35
    else: a, b = D.N(.002), D.N(.01) if 'charge' in n else min(len(y) // 2, D.N(.6 if long > 1.5 else .3)); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b) ** 1.4
    y = y * 10 ** (-12 / 20) / top(y); y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .34 * np.tanh((np.abs(y) - .6) / .34)), y)  # rounds the peak instead of cutting it: this is what the ear calls punch
    s = share(y); e = D.rms(np.stack([y, y], 1), 960); return n, y, round(10 ** ((lv + (-12 - 20 * np.log10(top(y)))) / 20), 3), loop, (len(y) / D.R, 100 * s(260, 3200), np.argmax(e) / D.R, 100 * s(20, 140))


if __name__ == '__main__':
    out = sys.argv[1]; pick = sys.argv[2:]; os.makedirs(out, exist_ok=True); jobs = [(n, b) for n, b in B.items() if not pick or any(p in n for p in pick)]
    with Pool(4) as p: done = p.map(render, sorted(jobs, key=lambda j: -len(j[1][0])), chunksize=1)
    done.sort(key=lambda x: list(B).index(x[0]))
    for n, y, v, loop, m in done: sf.write(f'{out}/{n}.wav', y, D.R, subtype='PCM_16'); print(f'{n:8s} {m[0]:4.1f} s  phone {m[1]:3.0f} %  deep {m[3]:3.0f} %  loudest at {m[2]:.2f} s  {len(B[n][0])} layers')
    if pick: sys.exit()
    parts, at, rows = [np.zeros(D.N(.1))], .1, []
    for n, y, v, loop, m in done: rows.append(f'\t{n} = {{ {at:.3f}, {len(y) / D.R:.3f}, {v:.3f}{", true" if loop else ""} }},'); parts += [y, np.zeros(D.N(.25))]; at += len(y) / D.R + D.N(.25) / D.R
    y = np.concatenate(parts); sf.write(f'{out}/_all.wav', y, D.R, subtype='PCM_16'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{out}/_all.wav', '-c:a', 'libvorbis', '-q:a', '6', f'{out}/AuraKit.ogg'], check=True); os.remove(f'{out}/_all.wav')
    path = ROOT + '/src/AuraKit/Tones.luau'; was = re.search(r'id = "(.*?)"', open(path).read()).group(1) if os.path.exists(path) else ''
    open(path, 'w').write('-- Made by tools/sounds.py. One file holds every sound of the aura: { starts at second, length, volume, loop? }. Put the id of the uploaded AuraKit.ogg into `id`; empty = silent.\n'
        '-- Recordings: BigSoundBank.com by Joseph Sardin, CC0.\nlocal list: { [string]: { any } } = {\n' + '\n'.join(rows) + f'\n}}\nreturn {{ id = "{was}", list = list }}\n')
    print(f'AuraKit.ogg {len(y) / D.R:.0f} s, {os.path.getsize(out + "/AuraKit.ogg") // 1024} KB')
