"""Three kinds of lightning (Bolts.luau), as long as the effects: every moment of Bolts.TIMES has its own sound. Bangs and snaps come from the user's own recordings (own.py)."""
from .base import *
from .own import own, bang, snap
soft = lambda y, s: y * cv([[0, 1], [len(y) / R - s, 1], [len(y) / R, 0]], len(y) / R)[:, None] ** 1.5   # the last echo dies away inside the file
ramp_ = lambda y, e: y * cv(e, len(y) / R)[:, None]

def spit(sec, n, seed):    # real current spits: many tiny snaps from the user's own recordings at uneven times, each with its own size and side
    g = G(seed); at = np.sort(g.random(n)) * (sec - .05); return put([[a, -14 * g.random() ** 1.5, own('snap', int(g.integers(5)), g.uniform(1.1, 2.6), sec=float(g.uniform(.015, .06)), hp=700, drive=5), g.uniform(-.7, .7)] for a in at], sec)

@S('bolt_sky', 4.7, 'heavy', 1.72, 5, 2, 'spear flies and sticks, air hums, steps of the feeler, one bang that tears the air, two weaker ones, thunder rolls away, embers', 'bolts')
def f(v):
    T = 1.72; w = va(v, .04); far = lambda s, k, t: own('bang', v + k, s, t60=t, lp=520, drive=3)
    pre = ramp_(zapp(T - 1.02, 3 + v, 1200, 5200, 100, .55), [[0, .02], [.4, .3], [T - 1.06, 1], [T - 1.02, 0]]); hum = st(sat(svf(saw(50. * 2, .74) + saw(50.3 * 2, .74, .3), cv([[0, 300], [.74, 1900]], .74), 2.5) * cv([[0, .03], [.70, 1], [.74, 0]], .74), 8), 9, .5)
    y = put([[.14, -14, air(.24, .2, [[0, 500], [.24, 2600]], seed=3 + v)], [.34, -10, own('whip', v, 1.15, sec=.25)], [.36, -13, nb([[0, 3600], [.17, 1500]], .15, 1.6, 8, 5 + v, .02)], # arm, release, flight
      [.52, -5, body(230 * w, 90, .02, .14, 13, .3)], [.52, -8, own('snap', v + 1, .62, drive=4)], [.525, -13, steel(420, 2600, 9, .5, 7 + v, (331, 655), beat=.01)], [.54, -15, debris(.5, 12, 6 + v, 500, 2400)],   # sticks and trembles
      [.95, -17, roll(1.0, 9 + v, 260, 9, 3., .5)], [1.0, -17, hum], [1.02, -14, pre]]
      + [[at, -12 + 1.3 * i, own('snap', v + i, 1.25 - .05 * i, sec=.09, hp=900), (-.5, .4, -.3, .3, -.15, 0)[i]] for i, at in enumerate((1.22, 1.31, 1.39, 1.47, 1.54, 1.61))] + [[at + .006, -17 + i, zapp(.05, 20 + i + v, 2400, 9000, 130, .2, .06), (-.5, .4, -.3, .3, -.15, 0)[i]] for i, at in enumerate((1.22, 1.31, 1.39, 1.47, 1.54, 1.61))]
      + [[T, 0, tick(v, 3000, 6)], [T, -1, crack(v, 1500 * w, 60, 16)], [T, 2, bang(v, 1.15)], [T, -3, blast(1.3, 14000, 4600, 950, 200, 1., 14, 4 + v, w)], [T, -4, body(170 * w, 40, .07, .8, 15, .9)], [T + .006, -6, zapp(.34, 13 + v, 1800, 9500, 118, .4, .4)],
      [T + .07, -6, own('bang', v + 2, 1.3, sec=.3, hp=1200), .45], [T + .12, -8, own('bang', v + 4, 1.1, sec=.3, hp=900), -.45],
      [T + .21, -4, bang(v + 1, .85), -.2], [T + .47, -10, bang(v + 2, .75), .25], [T + .10, -13, debris(1.6, 44, 5 + v, 600, 3400)], [T + .72, -13, body(120, 60, .02, .2, 12, .3)],     # he falls at +0.70
      [T + .35, -7, far(.33, 1, 3.)], [T + .85, -9, far(.27, 3, 3.4), -.4], [T + 1.4, -13, far(.22, 6, 3.), .4], [T + .1, -5, roll(2.8, 4 + v, 380, 11, 3., .2)],                            # thunder: near = hard, far = low and uneven
      [T + .3, -21, ramp_(bed('fire_crackle', 2.4, 2.2, v=v) if 'fire_crackle' in OLD else fire(2.4, 7 + v), [[0, 0], [.3, 1], [2.4, .05]])]], 4.7)
    y = soft(out(y, 4.7, 2.2, .15, 3600, 140), .9); return hole(y, T - .03, T)

@S('bolt_arc', 3.9, 'heavy', 1.30, 5, 2, 'four lamps go out one after the other, the current is pressed into the hand, the palm holds him in it, he flies, the lamps come back', 'bolts')
def f(v):
    H, G_ = 1.30, 1.84; w = va(v, .05); hops = (.04, .17, .30, .43); L = G_ - H; pan = (.7, .35, -.05, -.4)
    hum = lambda s, f, a, b, lv=10: st(sat(svf(saw(f, s) + saw(f * 1.007, s, .3), 700 + 420 * np.sign(np.sin(T * 27 * np.arange(N(s)) / R)), 2) * cv([[0, a], [s, b]], s), lv), 9, .4)
    ball = spit(.84, 40, 3 + v) * .9 + bed('electric_loop', .84, 2.4, v=v) * .7; up = cv([[0, .35], [.4, .6], [.76, 1.2], [.82, 1.3], [.84, 0]], .84)[:, None]
    y = put([[a, -4 + .8 * i, own('snap', v + i, 1. + .06 * i, drive=5), pan[i]] for i, a in enumerate(hops)] + [[a, -17, chirp(1500 + 200 * i, 180, .13, 1.2), pan[i]] for i, a in enumerate(hops)] + [[a + .01, -9, zapp(.13, 5 + v + i, 1700, 9500, 122 * w, .4, .18), pan[i]] for i, a in enumerate(hops)] + [[a, -15, grains(.5, np.sort(G(v + i).random(9)) * .4, lambda q: chirp(7600, 1800, .012, .4), 3 + v + i), pan[i]] for i, a in enumerate(hops)]
      + [[.54, -4, own('snap', v + 4, .8, drive=6)], [.54, -7, body(260 * w, 110, .02, .16, 13, .2)], [.46, -4, ball * up], [.46, -20, hum(.84, 122., .3, 1.)], [.72, -8, st(suck(.52, 240, 5200, 7 + v, 2, 320), 11, .6)], [.75, -24, st(sat(fm(cv([[0, 170], [.5, 760]], .5), 2.01, 1.4) * cv([[0, .05], [.46, 1], [.5, 0]], .5), 5), 7, .5)]]
      + [[H, 0, tick(v + 1, 3300, 6)], [H, 1, bang(v + 2, .8)], [H, -2, crack(v + 9, 2400 * w, 40, 15)], [H, -4, body(200 * w, 58, .05, .4, 14, .5)], [H, -1.5, zapp(L, 15 + v, 1700, 9500, 122 * w, .3) * cv([[0, 1.3], [.1, .8], [L - .03, 1.], [L, 0]], L)[:, None]], [H, -3, (spit(L, 60, 11 + v) + .6 * bed('electric_loop', L, 2.6, v=v + 1)) * cv([[0, 1.2], [L - .02, 1], [L, 0]], L)[:, None]], [H, -20, hum(L, 122., 1., 1.)]]
      + [[H + a, -9, own('snap', v + i, 1.5, sec=.07, hp=1200), (-.4, .3, -.1, .5, 0)[i]] for i, a in enumerate((.09, .17, .26, .35, .44))]
      + [[G_, 1, bang(v + 5, .9)], [G_, -3, own('snap', v + 2, .7, drive=6)], [G_ + .02, -10, nb([[0, 5200], [.12, 1700], [.5, 420]], .5, .9, 9, 21 + v)], [G_ + .05, -8, roll(1.3, 6 + v, 320, 13, 1.4, .05)], [G_ + .10, -17, debris(.9, 20, 8 + v, 2400, 8000)], [2.50, -9, body(120, 58, .02, .2, 12, .3)], [2.5, -15, nb([[0, 1600], [.25, 500]], .22, 1., 8, 41 + v)],
      [1.95, -22, air(1.4, .3, [[0, 3200], [1.4, 1500]], seed=33 + v, wd=.3)], [2.62, -20, zapp(.66, 44 + v, 3000, 9000, 90, .75) * cv([[0, 1], [.66, .3]], .66)[:, None]]]
      + [[2.5 + .16 * i + d, -13 - 2 * j, own('snap', v + i + j, 1.7, sec=.05, hp=1500), pan[3 - i]] for i in range(4) for j, d in enumerate((0, .06, .13))] + [[2.62 + .16 * i, -19, st(sat(saw(100. * 2, 1.0) * cv([[0, 0], [.02, 1], [1., 0]], 1.0), 6), 7, .4) * .5, pan[3 - i]] for i in range(4)], 3.9)
    y = soft(out(y, 3.9, .9, .13, 7000, 260), .5); return hole(y, H - .03, H)

@S('bolt_black', 4.5, 'heavy', .86, 5, 2, 'palm on stone, the ground tears towards him, thorns shoot up one by one, silence with a heartbeat, the fist closes, everything breaks, ash', 'bolts')
def f(v):
    P, C, X = .40, .86, 2.36; w = va(v, .05); rng_ = [P + .01 + .33 * (i + .5) / 9 + .02 for i in range(9)]
    y = put([[.12, -15, air(.28, .24, [[0, 300], [.28, 1300]], seed=3 + v)], [P, -7, own('bang', v + 6, .62, t60=.5, drive=6)], [P, -7, body(150 * w, 44, .05, .45, 15, .7)], [P, -9, tick(v, 1900, 5)], [P + .01, -11, ramp_(growl(.46, [[0, 52], [.46, 96]], 3 + v, 31), [[0, .3], [.40, 1], [.46, .2]])], [P + .01, -8, ramp_(zapp(.46, 13 + v, 500, 2600, 64, .3), [[0, .5], [.42, 1], [.46, 0]])]]
      + [[a, -8 + .5 * i, own('snap', v + i, .78 - .02 * i, drive=5), (-.4, .4)[i % 2]] for i, a in enumerate(rng_)] + [[a, -11 + .4 * i, nb([[0, 900 + 130 * i], [.05, 2600 + 160 * i], [.16, 600]], .15, 1.5, 13, 5 + v * 9 + i), (-.4, .4)[i % 2]] for i, a in enumerate(rng_)]
      + [[C - .1 + .018 * i, -6, own('snap', v + i, .95 + .05 * i, sec=.12, drive=6), (-.5, .4, -.2, .5, 0, -.4, .3, -.1)[i]] for i in range(8)] + [[C, 3, bang(v + 3, 1.05)], [C, 0, tick(v, 2600, 6)], [C, -7, st(sat(svf(ssaw(cv([[0, 190 * w], [.1, 82], [.9, 55]], .9), n=5, cents=34), cv([[0, 3600], [.12, 1100], [.9, 260]], .9), 2.2) * ad(.9, .001, .45), 12), 11, .5)], [C, -5, steel(700, 5200, 14, .5, 9 + v, (613,), beat=.012)],
      [C + .1, -19, roll(1.3, 5 + v, 240, 8, 3., .3)], [C + .2, -20, st(fm(cv([[0, 58], [1.25, 61]], 1.25), 1.5, 1.2) * cv([[0, 0], [.4, 1], [1.2, .8], [1.25, 0]], 1.25), 9, .4)]]
      + heart(1.24, -3) + heart(1.80, -2) + [[a, -18, zapp(.1, 50 + i + v, 900, 4200, 70, .4, .12), (-.4, .5, .1, -.3, .3)[i]] for i, a in enumerate((1.06, 1.31, 1.52, 1.77, 2.03))]
      + [[2.08, -10, st(suck(.26, 260, 3200, 7 + v, 1.6, 240), 11, .6)], [X, 0, tick(v + 2, 2600, 6)], [X, -2, bang(v + 7, .95)], [X, -2, own('snap', v + 3, .55, drive=7)], [X, -7, body(150 * w, 42, .06, .5, 15, .7)], [X + .01, -5, grains(1.1, np.sort(G(40 + v).random(46)) ** 2.0 * 1.0, lambda q: modal(.12, np.array([1., 2.76, 5.4]) * q.uniform(900, 3400), np.array([.1, .06, .03]), np.array([1, .6, .4]), int(q.integers(999)), 0.) * .5, 6 + v)]]
      + [[X + .05 + .055 * i, -10 - i, own('snap', v + i, 1.1 + .12 * i, sec=.10), (-.5, .5, -.2, .3, -.4, .2)[i]] for i in range(6)] + [[X + .08, -15, debris(1.4, 34, 8 + v, 900, 4800)], [2.76, -9, body(110, 52, .02, .24, 12, .35)], [2.77, -14, nb([[0, 900], [.3, 300]], .28, 1., 9, 31 + v, .004)], [X + .1, -9, roll(1.6, 15 + v, 300, 12, 1.7, .05)], [X + .4, -20, air(1.6, .4, [[0, 1500], [1.6, 500]], seed=61 + v)]], 4.5)
    y *= cv([[0, 1], [C + .16, 1], [C + .42, .42], [2.10, .42], [X - .03, .8], [X, 1], [4.5, 1]], len(y) / R)[:, None]       # the held breath: half as loud
    y = soft(out(y, 4.5, 1.5, .14, 3200, 130), 1.0); return hole(hole(y, C - .02, C), X - .03, X)
