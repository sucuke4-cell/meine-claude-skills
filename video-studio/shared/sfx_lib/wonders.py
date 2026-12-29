"""Four living materials, times fit VfxKit/Wonders.luau (0 s = start of the effect) and the figures of vfx-kit/tools/preview/bodies.py.
grow = stick-slip creak of green wood, soil, leaves, a plucked note per flower | forge = anvil, thick bubbles, then a hiss that cools down to single metal ticks, glass-hard break | sound = clap answered by the plate: the note of its figure, sand hops | still = the world is switched off, only a clock and muffled blows, everything at once after the snap"""
from .base import *
from .kinds import P, swish, brush
from .arts import puff, flaps, turning, vowel
def creak(sec, pulses, seed, f=1., q=1., e=None):      # green wood, resonances above 450 Hz and uneven pulses: lower and even it is heard as a voice: it sticks and slips. single pulses (their rate runs through `pulses`) ring in the resonances of the stem
    g = G(seed); r = np.cumsum(cv(pulses, sec)) / R; at = np.searchsorted(r, np.arange(1, r[-1])); at = at + (g.normal(0, .3, len(at)) * R / np.maximum(cv(pulses, sec)[np.minimum(at, len(r) - 1)], 5)).astype(int); x = np.zeros(N(sec)); at = at[(at > 0) & (at < len(x) - 9)]; x[at] = g.uniform(.4, 1, len(at)); x[at + 3] = -.5
    y = sum(svf(x, np.full(len(x), h * f * (1 + .05 * np.sin(np.arange(len(x)) / R * 9 + h))), 9 * q, 'bp') * a for h, a in ((470, .7), (930, 1), (1610, .9), (2480, .6), (3900, .4)))
    return st(sat(y / (np.abs(y).max() + 1e-9) * cv(e or [[0, .2], [sec * .3, 1], [sec * .8, .8], [sec, 0]], sec), 9), 15 + seed % 7, .6)
def gloop(d, f0, f1, seed=1): return st(sat(sine(cv([[0, f0], [d * .55, f0 * .8], [d, f1]], d)) * ad(d, .012, d * .8) + .25 * svf(pink(d, seed), cv([[0, 500], [d, 1500]], d), 3, 'bp') * ad(d, .01, d * .5), 9), 13, .5)      # one thick bubble: low, then its skin opens upwards
def palm(v, w=1): return put([[0, 0, nb([[0, 1900 * w], [.02, 1250 * w], [.12, 800]], .055, 1., 13, 3 + v, .0006)], [.0035, -4, nb([[0, 2700 * w], [.08, 1500]], .035, 1.3, 11, 5 + v, .0005)], [.008, -7, nb([[0, 1100 * w], [.1, 700]], .06, 1.6, 10, 7 + v, .0005)], [0, -5, tick(v, 2300, 3)], [0, -9, body(260 * w, 150, .015, .06, 10, .2)]], .3)      # two hollow hands: three short bursts a few ms apart
def plate(sec, f, seed, t60=1.6, wob=0.): t = np.arange(N(sec)) / R; return st(sat(sum(np.sin(TAU * f * h * t * (1 + .0006 * np.sin(TAU * 5 * t)) + i) * a * np.exp(-6.9 * t / (t60 / (1 + .5 * i))) for i, (h, a) in enumerate(((1, 1), (2.01, .55), (2.92, .4), (4.1, .22), (5.43, .12)))) * (1 + wob * np.sin(TAU * 6.5 * t)) * np.minimum(t / .006, 1), 5), 16, .8)
TAU = 2 * np.pi

@S('wonder_grow', 3.7, 'normal', .43, 5, 2, 'soil breaks open and runs to the target, green wood creaks upwards and pulls tight, one plucked note per flower, a warm chord, then it dries and crackles down', 'wonders', ['late'])
def f(v):
    w = va(v, .06); g = G(v + 3); wh = [(.98 + .075 * ((i * 2 + n * 3) % 9), i, n) for i in range(1, 6) for n in (1, 2)]; sc = P(-2, 0, 3, 5, 7, 10, 12, 15, 17, 19); wh.sort()
    y = put([[0, -4, roll(.62, 5 + v, 420, 21, .5, .03)], [.02, -4, brush(.46, 3 + v, 900)], [0, -7, debris(.7, 46, 7 + v, 300, 1900)]] + [[.05 + .055 * i, -9 + i, mat('step_mud', v + i, 1.7, cut=.01, sec=.25), -.5 + .15 * i] for i in range(6)]
      + [[.43, 0, mat('stone_break', v, 1.3, cut=.01, sec=.9)], [.43, -2, body(135 * w, 50, .045, .24, 13, .5)], [.43, -5, puff(v, 1100, .5)]]
      + [[.44 + .05 * i, -5 - .6 * i, creak(.66 + .05 * i, [[0, 20 + 4 * i], [.3, 48 + 9 * i], [.66, 22]], 11 * v + i, w * (.75 + .16 * i)), (-.5, .5, -.2, .3, 0)[i]] for i in range(5)] + [[.48, -9, air(.62, .3, [[0, 500], [.3, 2300 * w], [.62, 800]], .8, 5 + v)], [.5, -10, grains(.7, np.sort(g.random(60)) * .62, lambda q: svf(white(.05, int(q.integers(1e6))), q.uniform(1700, 4600), 1.5, 'bp') * ad(.05, .008, .035), 7 + v)]]
      + [[1.02, -2, creak(.24, [[0, 48], [.12, 26], [.24, 16]], 31 + v, w * .8, 1.3, [[0, 1], [.12, .8], [.24, 0]])], [1.03, -5, body(190 * w, 92, .02, .1, 12, .4)], [1.3, -17, creak(1.1, [[0, 7], [.5, 11], [1.1, 6]], 37 + v, w * .9)]]
      + [[t, -7 + .25 * k, st(modal(.9, np.array([1, 2., 3.01, 4.2]) * sc[k] * .5, [.8, .45, .25, .12], [1, .35, .18, .08]) * ad(.9, .002, .8), 9 + k, .5), -.6 + .13 * k] for k, (t, i, n) in enumerate(wh)] + [[t, -13, nb([[0, 520], [.03, 1500], [.07, 900]], .05, 2.2, 6, 60 + k, .004), -.6 + .13 * k] for k, (t, i, n) in enumerate(wh)]
      + [[1.12, -5, vowel(1.75, [(note(-14), .8), (note(-2), 1), (note(3), .8), (note(7), .7), (note(12), .4)], 5 + v, .55, .9)], [1.6, -15, air(1., .4, [[0, 2600], [.4, 4200], [1., 2200]], .7, 21 + v)], [1.6, -21, twinkle(1., 13, 12, 20, 3 + v)]]
      + [[2.58, -9, creak(.7, [[0, 30], [.3, 18], [.7, 8]], 41 + v, w * 1.5, 1.2)], [2.62, -1, grains(.95, np.sort(g.random(110)) ** 1.3 * .85, lambda q: svf(white(.012, int(q.integers(1e6))), q.uniform(1400, 4200), 2.4, 'bp') * ad(.012, .0005, .009), 23 + v)], [2.95, -4, mat('body_fall', v, 1.6, sec=.6)], [2.7, -8, brush(.8, 29 + v, 2600)]], 3.7)
    return out(y, 3.7, 1.1, .13, 7200, 130)

@S('wonder_forge', 3.7, 'heavy', .30, 7, 2, 'a heavy hammer swings and hits, a glowing crack runs, thick metal is thrown up, hisses, ticks while it cools, then the steel breaks', 'wonders')
def f(v):
    w = va(v, .05); g = G(v + 9); H, U, B = .30, .50, 2.62; an = np.array([392., 1041, 1712, 2530, 3390, 4460]) * w
    y = put([[.06, -5, air(.25, .22, [[0, 260], [.2, 1500 * w], [.25, 700]], 1., 3 + v)], [H, 0, tick(v, 2600, 5)], [H, 1, body(150 * w, 41, .05, .34, 15, .7)], [H, -3, blast(.6, 7000, 2100, 620, 160, .4, 13, 5 + v, w)], [H, -3, st(modal(1.6, an, [1.4, 1.1, .7, .45, .3, .2], [1, .8, .55, .4, .25, .15]) * ad(1.6, .0006, 1.4), 9, .5)], [H, -5, mat('impact_stone', v, 1.9, cut=.008, sec=.6)]]
      + [[H + .03 + .035 * i, -7 + i, crack(v + i, 1500 + 90 * i, 40, 12), -.4 + .16 * i] for i in range(5)] + [[H + .02, -7, fire(.3, 5 + v)]]
      + [[U, 0, blast(1.1, 5200, 1500, 520, 130, .75, 14, 7 + v, w)], [U, 0, body(118 * w, 36, .07, .6, 15, .9)], [U, -3, mat('fire_burst', v, 1.7, cut=.01, sec=1.3)]] + [[U + .02 + .055 * i, -4 - .5 * i, gloop(.17 + .02 * (i % 3), (150, 210, 120, 260, 175, 230, 140)[i] * w, 480 + 70 * i, 3 + i), (-.4, .3, 0, .5, -.5, .2, -.1)[i]] for i in range(7)] + [[U + .1, -7, bubbles(.9, 24, 5 + v, 170, 620)]]
      + [[.85 + .07 * i + .03 * g.random(), -14 - .3 * i, put([[0, 0, body(320, 160, .012, .05, 9, .2)], [.01, -2, nb([[0, 5200], [.22, 2600]], .16, .8, 7, 50 + i, .004)]], .25), g.uniform(-.7, .7)] for i in range(9)]
      + [[.95, -3, st(sat(svf(white(1.7, 9 + v), cv([[0, 5600], [.5, 3900], [1.7, 1900]], 1.7), .7, 'bp') * cv([[0, 0], [.12, 1], [.6, .5], [1.7, 0]], 1.7) * np.clip(.8 + flt(white(1.7, 4), 24, 'lp') / .02 * .2, .3, 1.5), 7), 15, .7)], [.6, -8, fire(1.3, 15 + v)]]
      + [[t, -9 - 3 * g.random(), st(modal(.3, np.array([1, 1.52, 2.36]) * g.uniform(1500, 3400), [.22, .12, .06], [1, .5, .3]) * ad(.3, .0005, .25), 7, .4), g.uniform(-.6, .6)] for t in 1.15 + 1.4 * np.sort(g.random(15)) ** .8] + [[1.9, -10, creak(.6, [[0, 22], [.6, 12]], 51 + v, 1.7, 2.)]]
      + [[B, 0, tick(v + 1, 3400, 4)], [B, -1, mat('glass_break', v, 1.7, cut=.01, sec=1.)], [B, -2, st(modal(1.1, an * np.array([1.6, 1.33, 1.21, 1.4, 1.3, 1.2]), [.9, .7, .5, .35, .25, .2], [1, .9, .8, .6, .4, .3]) * ad(1.1, .0005, .9), 11, .5)], [B, -3, body(170 * w, 60, .03, .2, 13, .4)]]
      + [[B + .16 + .55 * q ** .8, -8 - 7 * q, st(modal(.4, np.array([1, 1.48, 2.2, 3.1]) * g.uniform(900, 2300), [.3, .2, .1, .06], [1, .7, .4, .2]) * ad(.4, .0006, .35), 8, .4), g.uniform(-.7, .7)] for q in np.sort(g.random(16))], 3.7)
    return out(y, 3.7, .8, .1, 8200, 110)

@S('wonder_sound', 3.3, 'heavy', 1.62, 5, 2, 'three claps. The plate answers each one with the note of its figure, higher and fuller every time, sand hops; before the third all sound is pulled in; a gong hums behind', 'wonders')
def f(v):
    w = 1; C = (.22, .82, 1.62); F = (note(-9), note(-5), note(-2)); g = G(v + 13); y = []
    for i, c in enumerate(C):
        p = (0, 1, 3)[i]; L = (.75, .85, 1.68)[i]
        y += [[c, 1 + p, palm(v * 5 + i, 1 + .02 * i)], [c + .012, -8 + p, plate(L, F[i], 3 + i, (1.1, 1.3, 2.2)[i], .12)], [c + .03, -9 + p, plate(L - .05, F[i] * 2, 5 + i, .9, .3)], [c, -6 + p, body((120, 132, 150)[i], (70, 62, 40)[i], .05, (.16, .2, .55)[i], 13, .5)], [c + .09, -13 + p, grains(.5, np.sort(g.random(44)) ** 1.4 * .42, lambda q: svf(white(.018, int(q.integers(1e6))), q.uniform(2400, 5600), 1.8, 'bp') * ad(.018, .0008, .013), 7 * i + v)]]
        y += [[c + .02, -6 + p, st(sat(svf(ssaw(cv([[0, F[i] * 2], [.35, F[i] * 1.9]], .36), n=3, cents=14), cv([[0, 3600], [.36, 500]], .36), 2.5) * (.55 + .45 * np.sign(np.sin(TAU * 22 * np.arange(N(.36)) / R))) * cv([[0, 1], [.3, .4], [.36, 0]], .36), 8), 21 + i, .8)]]      # the bars in the air: a buzz cut into slices
    y += [[1.34, -6, air(.25, .24, [[0, 400], [.24, 3400], [.25, 3000]], 1.2, 5 + v)], [1.62, -1, blast(1.2, 6200, 1900, 560, 130, .8, 13, 9 + v)], [1.64, -3, st(modal(1.66, np.array([98., 147.6, 196.7, 247, 311.6, 419, 560, 733]), [1.7, 1.6, 1.5, 1.2, 1., .7, .5, .35], [.8, 1, .8, .6, .5, .35, .25, .15]) * cv([[0, .2], [.05, 1], [1.4, .5], [1.66, 0]], 1.66), 8, .7)], [1.74, -4, st(modal(1.5, np.array([1245., 1661, 2217, 2960]) * .75, [1., .8, .5, .3], [1, .6, .4, .2]) * cv([[0, 0], [.2, 1], [1.5, 0]], 1.5), 9, .8)]]
    y += [[2.35, -5, mat('body_fall', v, 1.7, sec=.6), .4], [2.35, -11, brush(.4, 31 + v, 1500), .4], [2.58, -13, mat('body_fall', v + 1, 1.5, sec=.4), .5]]
    return hole(out(put(y, 3.3), 3.3, 1.5, .14, 8200, 120), 1.585, 1.618)

@S('wonder_still', 4.4, 'heavy', 3.02, 6, 2, 'the world is switched off (its sound slows down and falls), a big clock ticks alone, muffled blows that give no echo, a snap, all blows land at once and the world is back', 'wonders', ['late'])
def f(v):
    w = va(v, .04); g = G(v + 17); A0, G0 = .02, 3.02
    tk = lambda f, k=1.: put([[0, 0, st(modal(.34, np.array([1, 1.71, 2.83, 4.4]) * f, [.26, .16, .08, .04], [1, .6, .5, .3]) * ad(.34, .0006, .28), 8, .4)], [0, -5, tick(3, 2600, 2)], [.012, -9, body(230 * k, 140, .01, .06, 9, .2)]], .4)
    mute = lambda x, f: np.stack([flt(flt(x[:, c], f, 'lp'), f * 1.6, 'lp') for c in (0, 1)], 1)
    blow = lambda i: put([[0, 0, mat('punch_heavy', v + i, 1.4, cut=.008, sec=.5)], [0, -2, body(130 * w, 52, .035, .2, 13, .5)]], .6)
    y = put([[A0, -1, tick(v, 2100, 4)], [A0, -2, body(170 * w, 40, .06, .4, 13, .6)], [A0, -3, st(sat(svf(ssaw(cv([[0, 392], [.12, 300], [.5, 58]], .55), n=5, cents=18), cv([[0, 5200], [.5, 240]], .55), 1.2) * cv([[0, 1], [.4, .6], [.55, 0]], .55), 8), 15, .8)], [A0, -8, turning(.6, 5 + v, [[0, 3800], [.55, 240]], [[0, 12], [.6, .8]], .7, 1.4) * ad(.6, .003, .5)[:, None]], [A0 + .03, -9, chime([note(7), note(7) * 1.031], .8, 2., 1.)]]
      + [[.62 + .48 * i, -8, tk(1180 if i % 2 else 940), .3 if i % 2 else -.3] for i in range(5)] + [[.62 + .48 * i + .09, -19, tk(1180 if i % 2 else 940), -.3 if i % 2 else .3] for i in range(5)]
      + [[.3, -23, plate(2.6, 1318., 3, 5., .4) * cv([[0, 0], [.6, 1], [2.3, 1], [2.6, 0]], 2.6)[:, None]], [.3, -14, st(svf(brown(2.7, 3 + v), np.full(N(2.7), 130.), 1.2) * cv([[0, 0], [.5, 1], [2.5, 1], [2.7, 0]], 2.7), 9, .5)]]
      + [[t, -13, mute(mat('step_concrete', v + i, 1.4, cut=.01, sec=.3), 520)] for i, t in enumerate((.62, 1.1, 1.52))] + [[t, -4, mute(blow(i), 420), (-.2, .2, 0)[i]] for i, t in enumerate((1.70, 1.89, 2.09))] + [[t + .01, -13, chime([note(10 + 2 * i)], .35, 2., 1.2)] for i, t in enumerate((1.70, 1.89, 2.09))]
      + [[2.74, -10, st(svf(white(.28, 3), cv([[0, 600], [.28, 5200]], .28), 1.4, 'bp') * cv([[0, 0], [.27, 1], [.28, 0]], .28), 8, .6)]]
      + [[G0, 0, nb([[0, 2600 * w], [.05, 1600]], .03, 1.6, 12, 5 + v, .0004)], [G0, -2, tick(v, 2900, 5)], [G0, 0, blow(5)], [G0 + .05, 0, blow(6), -.2], [G0 + .11, 2, blow(7), .2], [G0 + .11, 0, blast(1.1, 7600, 2300, 640, 140, .8, 14, 9 + v, w)], [G0 + .11, 0, body(150 * w, 38, .06, .55, 15, .9)], [G0 + .11, -3, mat('glass_break', v, 1.6, cut=.01, sec=.9)], [G0 + .02, -5, chime(P(3, 7, 10, 15), 1.3, 2., 1., .018)]]
      + [[G0 + .02, -5, st(sat(svf(ssaw(cv([[0, 58], [.16, 392], [.3, 392]], .3), n=5, cents=18), cv([[0, 300], [.16, 4600], [.3, 1500]], .3), 1.2) * cv([[0, .3], [.14, 1], [.3, 0]], .3), 8), 15, .8)], [3.2, -13, turning(1.2, 25 + v, [[0, 1500], [1.2, 700]], [[0, 2], [1.2, .6]], .5) * cv([[0, 0], [.2, 1], [1.2, 0]], 1.2)[:, None]]]
      + [[3.76, -3, mat('body_fall', v, 1.7, sec=.6), .4], [3.76, -9, mat('impact_stone', v, 1.6, cut=.01, sec=.4), .4], [4.0, -11, mat('body_fall', v + 1, 1.5, sec=.35), .5]], 4.4)
    return hole(out(y, 4.4, 1.3, .12, 8000, 120), 2.985, 3.016)
