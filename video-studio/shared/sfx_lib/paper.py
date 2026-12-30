"""Paper (Paper.luau): everything is made of real paper noise: short dry crackles that come in groups, a sheet that flaps, folds that snap shut one after the other and climb while the dragon grows.
Its voice is a throat with paper in it. The bite is two books slammed together. In the end the pages come down for a long time and one plucked string is left."""
from .base import *
from .own import own, snap, bang
from .arts import flaps
from .bolts import soft, ramp_, hole
from .puppet import two, nn, pluck
def rustle(sec, n, seed, lo=1400, hi=8200, body_=700, dens=1.):   # a sheet that is moved: crackles in groups over a soft wide band, no even hiss
    g = G(seed); c = np.sort(g.random(max(2, n // 9))) ** dens * (sec - .05); t = np.sort(np.clip(np.concatenate([k + g.normal(0, .022, 9) for k in c]), 0, sec - .04))
    y = grains(sec, t, lambda q: (lambda d: svf(white(d, int(q.integers(1e6))), float(np.exp(q.uniform(np.log(lo), np.log(hi)))), 1.3) * ad(d, .0004, d * .8) * q.random() ** 1.6)(float(q.uniform(.004, .022))))
    bed_ = flt(pink(sec, seed + 3), body_, 'hp') * .05 * np.clip(.4 + flt(white(sec, seed + 4), 9, 'lp') / .012 * .4, 0, 1.6); return sat(two(y) * .9 + two(bed_), 4)
def fold(v, f=1900): return put([[0, 0, nb([[0, f * 2.4], [.03, f]], .05, 1.2, 9, 30 + v)], [0, -4, tick(v, f * 1.6, 3)], [.018, -8, nb([[0, f * 1.4], [.05, f * .5]], .06, 1., 7, 60 + v)]], .16)   # one crease pressed flat: hiss up to the edge, then the click
def throat(sec, seed, f): y = growl(sec, [[0, f * .92], [sec * .3, f * 1.12], [sec, f * .7]], seed, 31, ((0, 460, 980), (.35, 780, 1400), (1, 360, 760)), 13) * cv([[0, .02], [min(.06, sec * .3), 1], [sec * .7, .8], [sec, .01]], sec)[:, None]; return y
@S('paper_dragon', 6.2, 'heavy', 4.05, 5, 2, 'a clap, a scroll cracks open, pages whirl, folds snap shut faster and faster, a dragon of paper roars, dives, bites like two books, flies over with flapping sheets, goes into the ground, pages rain down', 'paper')
def f(v):
    CL, OU, RO, DI, BI, SL = .30, .95, 1.98, 2.36, 2.66, 4.05; w = va(v, .04); g = G(50 + v)
    folds = [[t, -15 + 7 * i / 34, fold(v + i, 1300 + 60 * i), .5 * np.sin(i * 1.3)] for i, t in enumerate(OU - .30 + 1.25 * (np.arange(34) / 34) ** .82)]          # they climb and get closer
    beat = lambda t0, n, d, a, f_=900: [[t0 + d * i + .012 * g.random(), a + 2 * g.random(), flaps(.14, [.0, .035], 80 + i + v, f_ * (1 + .1 * (i % 3))), .4 * (-1) ** i] for i in range(n)]
    arc = np.sort(g.random(70)) ** 1.5 * 1.9
    y = put([[a, g_, two(x), *p] for a, g_, x, *p in [[0, -32, air(6., 1., [[0, 700], [6., 600]], .7, 4 + v)], [.02, -17, own('whip', v, .8, sec=.2, lp=2200)],
      [CL, 2, own('bang', v + 1, 1.25, sec=.2, lp=5200)], [CL, 0, own('snap', v, .8, drive=5)], [CL, -5, body(230 * w, 96, .02, .12, 12, .3)], [CL + .02, -5, flaps(.4, [.0, .04, .09, .16], 5 + v, 1500)], [CL + .03, -5, rustle(.75, 150, 6 + v)], [CL + .05, -9, air(.7, .2, [[0, 700], [.25, 2600], [.7, 1100]], 1., 7 + v)],
      [.62, -9, rustle(1.2, 170, 9 + v, 1800, 9000)], *beat(.60, 9, .075, -13, 1300), *folds, [OU, -3, body(118, 58, .06, .35, 11, .4)], [OU, -4, flaps(.35, [0, .05, .11, .19], 11 + v, 800)], [OU, -7, air(.9, .25, [[0, 300], [.3, 1500], [.9, 600]], .9, 12 + v)], [OU + .06, -11, throat(.7, 13 + v, 92)],
      [RO - .22, -10, st(suck(.215, 300, 2600, 14 + v), 11, .6)], [RO, 0, throat(.62, 15 + v, 78 * w)], [RO, -4, throat(.58, 16 + v, 117 * w)], [RO, -5, ramp_(rustle(.6, 260, 17 + v, 900, 6500), [[0, .4], [.08, 1], [.6, .2]])], [RO, -3, body(98, 50, .05, .4, 12, .5)], [RO + .02, -8, blast(.6, 7000, 2400, 800, 260, .5, 11, 18 + v, w)], *beat(RO + .02, 7, .06, -10, 1500),
      [DI - .02, -4, air(.36, .29, [[0, 500], [.28, 3400], [.36, 1500]], 1.1, 19 + v, d=6)], *beat(DI + .02, 6, .045, -9, 1700), [DI + .02, -11, ramp_(throat(.3, 20 + v, 104), [[0, .3], [.28, 1], [.3, 0]])],
      [BI, 1, own('bang', v + 2, .95, sec=.2)], [BI, 0, own('bang', v + 4, 1.4, sec=.15, lp=4200)], [BI + .016, -1, own('snap', v + 2, .6, drive=6)], [BI, -1, body(176 * w, 54, .04, .26, 14, .5)], [BI, -3, rustle(.4, 200, 21 + v, 900, 5200)], [BI + .03, -9, debris(.5, 18, 22 + v, 900, 3800)],
      [BI + .1, -5, air(1.2, .3, [[0, 700], [.35, 1900], [.8, 900], [1.2, 1700]], 1., 23 + v)], *beat(BI + .16, 14, .088, -7, 850), [BI + .12, -11, rustle(1.25, 130, 24 + v)], *[[2.98 + .21 * i, -6, own('whip', v + i, .75 + .05 * i, sec=.2, lp=3000), .5 * (-1) ** i] for i in range(4)], *[[2.98 + .21 * i, -9, throat(.16, 25 + i + v, 88 + 6 * i), .3 * (-1) ** i] for i in range(4)],
      [3.70, -6, air(.36, .32, [[0, 400], [.34, 3000]], 1.1, 27 + v, d=6)], [3.88, -9, st(suck(.145, 300, 4200, 28 + v), 11, .6)],
      [SL, 0, tick(v, 2400, 6)], [SL, 2, bang(v + 3, .85)], [SL, 0, blast(1.0, 9000, 3000, 800, 170, .7, 13, 29 + v, w)], [SL, 0, body(150 * w, 38, .06, .7, 15, .9)], [SL + .01, -2, flaps(.4, [0, .03, .07, .12, .18, .26], 30 + v, 1100)], [SL + .02, -3, rustle(.7, 330, 31 + v, 900, 7000)],
      *[[SL + .03 + .47 * (i / 28) , -8 - .12 * i, fold(v + 40 + i, 2600 - 55 * i), .5 * np.sin(i * 1.7)] for i in range(28)], [SL + .06, -7, body(92, 44, .05, .4, 12, .4)], [SL + .06, -11, debris(.8, 24, 32 + v, 500, 2600)],
      *[[SL + .25 + a, -13 - 5 * a, flaps(.12, [0, .04], 200 + i + v, 1100 + 500 * g.random()), 1.4 * g.random() - .7] for i, a in enumerate(arc)], [SL + .3, -13, ramp_(rustle(1.7, 150, 33 + v, 2200, 9500), [[0, 1], [1.7, .2]])],
      [5.02, -14, own('snap', v, 1.0, sec=.06, lp=4000)], [5.24, -15, own('snap', v + 1, 1.05, sec=.06, lp=4000)], [5.40, -6, pluck(nn(62), 1.1, v, 2600)], [5.40, -13, pluck(nn(74), .8, v + 1, 3200)], [5.56, -9, pluck(nn(69), .9, v + 2, 2600)]]], 6.2)
    y = soft(out(y, 6.2, 1.0, .11, 5200, 180), .6); return hole(y, SL - .025, SL)
