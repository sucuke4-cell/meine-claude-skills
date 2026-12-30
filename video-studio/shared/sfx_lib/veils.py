"""Smoke, wind and cloth in full length (Veils.luau): every moment of Veils.TIMES has its own sound. The three share nothing but the ground:
smoke = cotton, all treble missing until the palm | wind = three soft parries, then air that walks round the head faster and faster | cloth = flaps, one crack like a whip, creaking, unrolling
Hits, cracks and the ground come from the user's own recordings (own.py)."""
from .base import *
from .kinds import swish
from .arts import puff, flaps, turning
from .own import own, bang, snap, thunder
from .bolts import soft, ramp_
gate = lambda y, a, b: y * cv([[0, 1], [a - .012, 1], [a, 0], [b, 0], [b + .004, 1], [9, 1]], len(y) / R)[:, None]      # a short hole before the hit
thud = lambda v, w=1., g=0: put([[0, g, body(118 * w, 44, .04, .26, 13, .6)], [0, g - 5, own('bang', v + 6, .55, t60=.3, lp=1500, drive=4)], [.004, g - 9, nb([[0, 900], [.10, 300]], .10, .8, 10, 3 + v)]], .6)    # a body falls
swell = lambda y, a=.07: y * cv([[0, 0], [a, 1], [len(y) / R, 1]], len(y) / R)[:, None]      # no edge at the start: smoke breathes in, a shot does not
rustle = lambda sec, n, seed, lo=1600, hi=4600: grains(sec, np.sort(G(seed).random(n)) * (sec - .08), lambda q: svf(white(.06, int(q.integers(1e6))), q.uniform(lo, hi), 1.5, 'bp') * ad(.06, .01, .045), seed)

wave = lambda sec, at, seed, f=900: put([[a, -abs(((i * 7 + seed) % 4) - 1.5), nb([[0, f * .5], [.045, f * (2.2 + .25 * (i % 3))], [.10, f * 1.1], [.20, f * .4]], .16, .8, 9, seed + 3 * i, .035, wd=.5), (-.4, .4, 0)[i % 3]] for i, a in enumerate(at)], sec)      # one flap of heavy silk swells, snaps softly and falls: about a quarter of a second, never a click

@S('veil_smoke', 4.8, 'heavy', 2.62, 5, 2, 'fingers snap, he turns to cotton, men rise out of the fog, a fist goes through one of them, silence, a palm, smoke blows away', 'veils')
def f(v):
    A, M_, F_, W, H = .42, 1.0, 1.72, 2.02, 2.62; w = va(v, .05)
    y = put([[.06, -14, air(.32, .28, [[0, 300], [.32, 900]], seed=3 + v)], [.30, -15, own('snap', v, 1.1, sec=.12, lp=5200, drive=3)],
      [A - .05, -2, swell(puff(v, 1500 * w, .8))], [A - .05, -5, swell(mat('smoke_burst', v, 1.6, cut=.004, sec=1.2))], [A, -3, nb([[0, 2600 * w], [.25, 1500], [.9, 500]], .5, .6, 6, 19 + v, .06, wd=.8)], [A - .04, -3, air(.95, .10, [[0, 700], [.10, 2600 * w], [.95, 500]], .7, 17 + v, wd=.8)], [A, -13, body(150 * w, 66, .03, .12, 9, .5)], [A + .06, -9, roll(1.3, 5 + v, 420, 7, 2., .1)]]
      + [[A + .10 + .035 * i, -9 - .5 * i, puff(v * 11 + i, 1500 - 70 * i, .22), (-.6, .5, -.3, .6, -.1, .4, 0)[i]] for i in range(7)]
      + [[t, -5, ramp_(puff(v + 7 + i, 760, .55)[::-1], [[0, .1], [.5, 1.], [.55, .3]]), s] for i, (t, s) in enumerate(((M_ - .40, .15), (M_ - .22, .6)))] + [[M_ + .02, -6, puff(v + 3, 900, .4), .15], [M_ + .18, -8, puff(v + 4, 800, .4), .6]]
      + [[M_ - .05, -13, st(svf(pink(1.9, 60 + v), cv([[0, 380], [.9, 560], [1.9, 330]], 1.9) * (1 + .3 * np.sin(np.arange(N(1.9)) / R * 9)), 5, 'bp') * cv([[0, 0], [.3, 1], [1.5, .8], [1.9, 0]], 1.9), 16, .7)]]      # they breathe
      + [[F_ - .22, -10, swish(v, 1, 1900, .26, .18, 1.)], [F_, 0, puff(v + 9, 1900 * w, .5)], [F_, -8, flaps(.3, [0., .04, .09, .15], 9 + v, 700)], [F_ + .01, -7, body(210 * w, 90, .02, .12, 11, .5)], [F_ + .05, -9, air(.55, .06, [[0, 1500], [.55, 380]], .9, 13 + v, wd=.6), .5]]      # through him: no bone, only air
      + [[W - .16, -9, puff(v + 12, 900, .4)[::-1], -.4], [W + .02, -13, own('snap', v + 2, .8, sec=.07, lp=2400), -.3], [H - .34, -10, suck(.33, 220, 3000, 7 + v, 1.6, 0)],
      [H, 0, tick(v + 1, 2900, 6)], [H, 2, bang(v + 1, 1.02)], [H, -1, own('snap', v + 1, .62, drive=6)], [H, -2, body(190 * w, 50, .05, .5, 15, .6)], [H + .01, 0, nb([[0, 5200], [.06, 1900], [.30, 700], [.7, 260]], .55, .8, 12, 9 + v)], [H + .03, -4, mat('smoke_burst', v + 1, 2.4, cut=.004, sec=1.2)],
      [H + .06, -9, roll(1.5, 6 + v, 380, 11, 1.6, .05)], [H + .10, -17, chime([392 * w, 587 * w], 1.1, 2.0, .7)],      # the lanterns swing
      [3.28, -6, thud(v, w), .5], [3.44, -12, thud(v + 1, 1.1), .6], [3.3, -20, rustle(1.3, 40, 8 + v), .2]], 4.8)
    y = soft(out(y, 4.8, 1.0, .12, 5200, 170), .9); return gate(y, H - .035, H)

@S('veil_wind', 5.0, 'heavy', 2.80, 5, 2, 'three punches are turned aside with a soft hand, the air follows, a whirl lifts him and gets faster, silence, it opens and throws him, leaves rustle down', 'veils')
def f(v):
    P, C, O, L_ = (.50, .82, 1.16), 1.42, 2.80, 3.40; w = va(v, .05); D_ = O - C
    e = cv([[0, 0], [.10, .5], [.5, .8], [D_ - .05, 1.25], [D_, 0]], D_)[:, None]; rate = [[0, 1.4], [D_, 4.6]]; ph = 2 * np.pi * np.cumsum(cv(rate, D_)) / R
    real = lambda name, k, o: (lambda x: np.stack([x * np.sqrt((1 - .6 * np.cos(ph + o)) / 2), x * np.sqrt((1 + .6 * np.cos(ph + o)) / 2)], 1) * (1 + .45 * np.sin(ph + o))[:, None])(bed(name, D_, k, v=v).mean(1)[:N(D_)])
    y = put([[t - .15, -9, swish(v + i, 1, 2300 + 300 * i, .24, .13, 1.), (.4, -.1, .3)[i]] for i, t in enumerate(P)] + [[t, -7 + i, own('snap', v + i, .72 + .06 * i, sec=.12, lp=4200, drive=3), .1] for i, t in enumerate(P)] + [[t, -8 + i, body((190 + 25 * i) * w, 95, .02, .10, 11, .4)] for i, t in enumerate(P)]
      + [[t + .01, -5 + 1.5 * i, air(.55, .10, [[0, 900], [.10, 2600 + 400 * i], [.55, 600]], 1.6, 21 + v + i, wd=.7), (-.6, .6, -.5)[i]] for i, t in enumerate(P)]      # the air goes on where the hand stops
      + [[C - .20, -6, air(.34, .28, [[0, 400], [.28, 3200 * w], [.34, 1500]], 1.4, 31 + v)], [C, -5, body(120 * w, 58, .05, .3, 12, .6)], [C, -4, puff(v + 3, 1500, .5)], [C, 1, real('wind_cold', 2.6, 0) * e * 2.2], [C, -4, real('wind_plain', 2.2, 2.1) * e * 2.],
      [C, -3, turning(D_, 3 + v, [[0, 420], [.5, 900 * w], [D_, 1900 * w]], [[0, 1.4], [D_, 4.6]], .7, 2.2) * e], [C, -2, st(sat(svf(pink(D_, 71 + v), cv([[0, 330], [.6, 620 * w], [D_, 1150 * w]], D_) * (1 + .10 * np.sin(ph)), 14, 'bp') * e[:, 0], 9), 8, .7)], [C, -6, st(sat(svf(pink(D_, 73 + v), cv([[0, 520], [.6, 930 * w], [D_, 1760 * w]], D_) * (1 + .10 * np.sin(ph + 2)), 16, 'bp') * e[:, 0], 9), 11, .8)], [C + .1, -24, st(sine(cv([[0, 300], [D_ - .1, 760 * w]], D_ - .1)) * cv([[0, 0], [.4, .4], [D_ - .14, 1], [D_ - .1, 0]], D_ - .1), 5, .4)], [C + .1, -12, roll(D_ - .1, 8 + v, 300, 14, 9., .3) * cv([[0, .5], [D_ - .16, 1], [D_ - .1, 0]], D_ - .1)[:, None]], [C + .2, -17, rustle(1.15, 60, 5 + v)]]
      + [[O, -3, tick(v, 2600, 5)], [O, 2, bang(v + 2, .92)], [O, -2, body(170 * w, 46, .06, .6, 14, .7)], [O, 2, nb([[0, 6200], [.08, 2600], [.4, 900], [1.1, 300]], .8, .8, 12, 15 + v)], [O + .06, -6, flt(thunder(v + 1, 500, 2000, 2., 1000), 1500, 'lp')], [O + .02, -5, air(.75, .12, [[0, 1200], [.12, 3600], [.75, 500]], 1.2, 41 + v, wd=.8), .5],
      [L_, -3, thud(v, w), .5], [L_ + .20, -10, thud(v + 1, 1.15), .6], [L_ + .02, -14, debris(.6, 16, 6 + v, 400, 1800), .5], [O + .3, -15, rustle(1.8, 90, 7 + v)], [3.0, -21, turning(1.9, 23 + v, [[0, 700], [1.9, 420]], .8, .7, 1.5) * cv([[0, 0], [.3, 1], [1.9, 0]], 1.9)[:, None]]], 5.0)
    y = soft(out(y, 5.0, .9, .10, 6500, 130), .9); return gate(y, O - .045, O)

@S('veil_cloth', 5.1, 'heavy', .92, 5, 2, 'silk flies out and flaps, one crack and he is wrapped, it creaks while he pulls, she turns and he spins out of it, silk settles, he sits down in the powder', 'veils')
def f(v):
    Q, X, Y, Z, D = .16, .92, 2.02, 2.86, 4.12; w = va(v, .05); g = G(v + 21); spin_ = np.cumsum(np.linspace(.085, .036, 14)) - .085
    creak = lambda sec, n, seed, lo, hi: grains(sec, np.sort(G(seed).random(n)) ** .8 * (sec - .05), lambda q: svf(white(.02, int(q.integers(1e6))), q.uniform(lo, hi), 5, 'bp') * ad(.02, .001, .014), seed)
    silk = lambda sec, seed, e, f0=3000, f1=5200: st(sat(svf(white(sec, seed), cv([[0, f0], [sec, f1]], sec), .9, 'bp') * cv(e, sec) * (1 + .3 * np.sin(np.arange(N(sec)) / R * 70)), 5), 9, .6)
    y = put([[Q - .10, -8, swish(v, 1, 2600, .3, .10, .9), -.3], [Q, -5, silk(X - Q, 5 + v, [[0, .2], [.15, 1], [.6, .7], [X - Q, .1]]), .1], [Q, -2, wave(.74, (0., .17, .30, .40, .49, .57), 7 + v)], [Q, -5, air(.76, .55, [[0, 700], [.55, 2400 * w], [.76, 1200]], 1.0, 27 + v, wd=.7), .2]]
      + [[X - .24 + .085 * i, -7 + i, flaps(.12, [0., .03], 40 + i + v, 1300 + 250 * i), (-.4, .5, -.3)[i]] for i in range(3)]      # three times round him, higher every time
      + [[X, 0, tick(v, 3000, 6)], [X, 0, mat('whip_crack', v, 1.8, cut=.012, sec=.6)], [X, 1, own('snap', v, .9, drive=7)], [X, -1, bang(v + 3, .72)], [X, -4, body(210 * w, 78, .03, .16, 13, .5)], [X + .03, -12, chime([1568 * w, 2093 * w], .5, 2.4, .7)],
      [X + .12, -9, creak(.95, 46, 9 + v, 500, 1700)], [X + .20, -17, silk(.8, 15 + v, [[0, 0], [.3, 1], [.8, .2]], 1500, 2200)], [1.60, -4, own('snap', v + 2, .7, sec=.12, drive=4)], [1.60, -7, body(170 * w, 80, .02, .12, 11, .4)], [1.62, -8, creak(.34, 30, 12 + v, 700, 2300)], [1.74, -11, suck(.26, 300, 3400, 7 + v, 1.6, 0)],
      [Y, -2, own('snap', v + 3, .75, drive=6)], [Y, -4, flaps(.2, [0., .04, .09], 19 + v, 1100)], [Y, -3, body(180 * w, 70, .03, .2, 12, .5)], [Y + .01, -2, nb([[0, 3600], [.12, 1300], [.4, 600]], .3, .9, 10, 8 + v)]]
      + [[Y + .06, -2, wave(.80, tuple(spin_[::2]), 60 + v)]] + [[Y + .05, -6, turning(.85, 7 + v, [[0, 700], [.7, 2400 * w], [.85, 900]], [[0, 3.], [.85, 7.]], .8, 1.8) * cv([[0, 0], [.2, .7], [.75, 1], [.85, .1]], .85)[:, None]],
      [Z, -3, own('snap', v + 4, 1.15, sec=.1, drive=4)], [Z, -4, mat('whip_crack', v + 1, 2., cut=.012, sec=.35)], [Z + .05, -8, silk(1.1, 25 + v, [[0, .2], [.2, 1], [1.1, 0]], 4200, 2200)], [Z + .15, -5, wave(1.1, (.0, .20, .44, .74), 29 + v, 620)],
      [3.25, -17, st(sine(cv([[0, 520], [.2, 660], [.4, 500], [.6, 640], [.75, 420]], .75)) * cv([[0, 0], [.08, 1], [.6, .6], [.75, 0]], .75), 5, .4), .5],      # he is dizzy
      [D, -2, thud(v, w), .5], [D, -3, puff(v + 5, 1300, .6), .5], [D + .03, -12, debris(.7, 26, 8 + v, 1200, 3800), .5]], 5.1)
    y = soft(out(y, 5.1, .7, .09, 7000, 180), .7); return gate(y, X - .03, X)
