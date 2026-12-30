"""Sixteen ready sounds made from the user's own bangs, snaps and whip (own.py), for any game or film. No other recording is needed, so this group builds everywhere.
Every one stands in the real street of the recordings (place): the echo starts at once, is different left and right and the treble rings as long as it does outdoors."""
from .base import *
from .own import own, bang, snap, place, fall, thunder
ramp = lambda y, e: y * cv(e, len(y) / R)[:, None]
def end(y, sec, s=.5): y = pad(y, sec); return y * cv([[0, 1], [sec - s, 1], [sec, 0]], sec)[:, None] ** 1.5       # the last echo dies away inside the file
def spray(sec, n, seed, lo=1.1, hi=2.6, late=1.6, hp=700, fall=14):      # many tiny pieces of the snaps, dense first, then rarer
    g = G(seed); return put([[a, -fall * a / sec - 7 * g.random(), own('snap', int(g.integers(5)), g.uniform(lo, hi), sec=float(g.uniform(.02, .07)), hp=hp, drive=4), g.uniform(-.8, .8)] for a in np.sort(g.random(n)) ** late * (sec - .08)], sec)

@S('cannon_shot', 3., 'heavy', 0, 5, 3, 'big gun: hard edge, deep body, the shot rolls through the street', 'bangs')
def f(v):
    w = va(v, .06); y = put([[0, -4, tick(v, 2600, 6)], [0, 1, bang(v, 1.55 * w)], [.012, -4, own('bang', v + 1, .38 * w, lp=700, drive=7)], [.03, -12, nb([[0, 2600], [.5, 300]], .5, .8, 9, 3 + v)], [.11, -10, own('bang', v + 4, .7, lp=2400), .4]], 2.8)
    return end(place(fall(y, 0, 10, 2.6), v, -13, 2., 5200), 3., 1.)

@S('thunder_near', 6., 'final', 0, 5, 2, 'lightning strikes beside you: the air tears, one bang, then it rolls off over the houses', 'bangs')
def f(v):
    y = put([[0, -1, tick(v, 3200, 6)], [0, 1, spray(.3, 40, 4 + v, .9, 2.2, 1.3, 700, 3)], [0, -1, thunder(v, 300, 500, .8, 160)], [.01, 1, fall(bang(v + 1, 1.3), 0, 5, 2.6)], [0, -5, body(130, 38, .08, .7, 14, .8)], [.12, -1, flt(thunder(v, 300, 2500, 5.4, 1600), 1100, 'lp')], [.21, -7, fall(bang(v + 2, .95), 0, 7, 1.6), -.3], [.47, -10, fall(bang(v + 4, 1.), 0, 7, 1.8), .35]], 5.6)
    return end(place(y, v + 1, -13, 2.2, 4000), 6., 2.)

@S('thunder_far', 7., 'light', .3, 3, 3, 'thunder behind the hills: no crack, low, uneven, long', 'bangs', ['late'])
def f(v):
    y = ramp(flt(flt(thunder(v, (1500, 1900, 1300)[v % 3], 4500, 6.2), 620, 'lp'), 1500, 'lp'), [[0, 0], [.25, 1], [9, 1]]); return end(place(y, v + 1, -12, 2.6, 700), 7., 2.)

@S('meteor_hit', 4., 'final', .95, 5, 2, 'something falls out of the sky: roar comes down, nothing for a moment, the ground answers', 'bangs')
def f(v):
    T = .95; way = ramp(st(sat(own('bang', v + 1, .24, sec=1.2)[::-1][:N(T - .06)].mean(1), 5)), [[0, 0], [.5, .35], [T - .1, 1], [T - .06, .9]]); wind = air(T - .06, T - .1, [[0, 3400], [T - .06, 700]], .9, 6 + v)
    y = put([[0, -11, way], [0, -13, wind], [T, -3, tick(v, 2200, 6)], [T, 2, fall(bang(v + 3, 1.8), 0, 6, 4.)], [T + .015, -3, own('bang', v + 5, .3, lp=560, t60=1.8, drive=8)], [T + .10, -7, own('bang', v, .75, lp=2600, t60=1.2), -.4], [T + .26, -9, own('bang', v + 2, .6, lp=1700, t60=1.4), .45], [T + .06, -11, debris(1.9, 60, 7 + v, 300, 2600)], [T + .1, -12, spray(1.4, 34, 5 + v, .5, 1.1)]], 3.8)
    return end(hole(place(y, v, -15, 2., 4200), T - .05, T), 4., 1.3)

@S('bomb_buried', 2.6, 'heavy', 0, 4, 3, 'explosion under the ground: dull push, earth rains down', 'bangs')
def f(v):
    w = va(v, .06); y = put([[0, 0, fall(own('bang', v, .48 * w, lp=1700, drive=8), 0, 8, 1.8)], [0, -6, body(140 * w, 40, .07, .4, 14, .7)], [0, -5, own('bang', v + 2, .9, lp=3400, t60=.8)], [.05, -8, nb([[0, 1500], [.5, 260]], .5, .8, 9, 9 + v)], [.28, -14, debris(1.7, 90, 4 + v, 350, 2600)], [.3, -15, spray(1.4, 26, 8 + v, .45, .9, 1.2, 300)]], 2.5)
    return end(place(y, v + 1, -18, 1.4, 2600), 2.6, .8)

@S('fist_giant', 1.5, 'heavy', 0, 5, 4, 'one punch with the pressure of a cannon behind it', 'bangs')
def f(v):
    w = va(v, .08); y = put([[0, -2, tick(v, 3000, 5)], [0, 0, own('snap', v, .55 * w, drive=7)], [0, 1, own('bang', v, .72 * w, sec=.26, t60=.45, drive=6)], [0, -3, body(190 * w, 50, .05, .28, 15, .6)], [.01, -7, nb([[0, 5200], [.3, 900]], .28, .9, 10, 3 + v)], [.05, -11, air(.5, .05, [[0, 1800], [.5, 380]], seed=5 + v)]], 1.2)
    return end(place(y, v, -13, .8), 1.5, .5)

@S('stomp_echo', 2., 'normal', 0, 4, 4, 'a heavy foot between houses: low hit, dust, the walls answer', 'bangs')
def f(v):
    w = va(v, .08); y = put([[0, 0, own('bang', v + 3, .62 * w, t60=.5, lp=2600, drive=8)], [0, -5, body(150 * w, 44, .05, .3, 14, .6)], [0, -6, own('snap', v, .6, drive=6)], [.03, -9, debris(.7, 22, 5 + v, 700, 3000)]], 1.); return end(place(y, v, -9, 1.3, 3000), 2., .7)

@S('gate_burst', 2.2, 'heavy', 0, 5, 3, 'a gate is kicked open: bar breaks, wood bursts, the hall answers', 'bangs')
def f(v):
    g = G(30 + v); y = put([[0, -1, own('snap', v, .42, drive=7)], [0, 0, own('bang', v, .62, sec=.5, t60=.7, lp=3000, drive=6)], [0, -4, body(170, 58, .05, .3, 13, .6)]] + [[a, -5 - 6 * a, own('snap', int(g.integers(5)), g.uniform(.3, .62), lp=3600, drive=6), g.uniform(-.6, .6)] for a in np.sort(g.uniform(.03, .55, 9))] + [[.5, -8, own('bang', v + 5, .5, sec=.4, t60=.4, lp=900), .3], [.08, -14, debris(1., 30, 6 + v, 500, 2200)]], 1.7)
    return end(place(fall(y, .1, 5, 2.4), v + 2, -13, 1.4, 3600), 2.2, .7)

@S('rock_split', 1.8, 'normal', 0, 5, 4, 'a rock cracks in two: one hard break, small breaks run after it', 'bangs')
def f(v):
    g = G(40 + v); y = put([[0, 0, own('snap', v, .5, drive=7)], [0, -1, own('bang', v, 1.1, sec=.2, t60=.3, hp=500, drive=6)], [0, -5, body(210, 80, .03, .16, 13, .4)]] + [[a, -5 - 8 * a, own('snap', int(g.integers(5)), g.uniform(.55, 1.), sec=.14, drive=5), g.uniform(-.7, .7)] for a in np.cumsum(g.uniform(.03, .1, 8))] + [[.05, -9, debris(1.1, 46, 3 + v, 700, 3600)]], 1.4); return end(place(y, v, -15, .9), 1.8, .6)

@S('shield_shatter', 1.9, 'heavy', 0, 5, 3, 'a shield of light breaks: bright bang, splinters fly to both sides', 'bangs')
def f(v):
    y = put([[0, -2, tick(v, 4200, 6)], [0, 0, own('bang', v, 1.45, sec=.4, t60=.6, hp=300, drive=6)], [0, -4, body(260, 90, .03, .2, 13, .4)], [.005, -2, spray(1.2, 70, 6 + v, 1.7, 3.4, 1.9, 2200, 12)], [.01, -13, steel(2600, 9200, 16, .7, 7 + v)], [.02, -10, nb([[0, 9000], [.4, 3000]], .4, .8, 9, 8 + v)]], 1.6); return end(place(y, v, -14, 1.1), 1.9, .6)

@S('rail_shot', 2.2, 'heavy', .42, 5, 3, 'charged shot: it sucks the air in, nothing, a needle of sound, the echo runs down the street', 'bangs')
def f(v):
    T = .42; y = put([[0, -9, ramp(st(suck(T - .04, 300, 6200, 5 + v, 1.8, 300), 11, .6), [[0, .1], [T - .04, 1]])], [.1, -12, spray(T - .15, 14, 7 + v, 1.5, 3, .5, 1200, 0)], [T, -2, tick(v, 4200, 6)], [T, 0, own('snap', v, 1.2, drive=7)], [T, 1, own('bang', v, 1.7, sec=.5, t60=.7, hp=250, drive=7)], [T, -4, body(320, 60, .05, .25, 14, .6)], [T + .004, -7, zapp(.35, 9 + v, 2200, 9500, 118, .4, .3)]], 1.3)
    return end(hole(place(y, v + 1, -9, 1.6), T - .04, T), 2.2, .8)

@S('spark_short', 1.1, 'normal', 0, 5, 4, 'a cable is torn: one hard snap, current spits', 'bangs')
def f(v):
    y = put([[0, 0, own('snap', v, .85, drive=7)], [0, -5, own('bang', v, 2., sec=.12, t60=.2, hp=900, drive=5)], [.02, -4, spray(.8, 40, 9 + v, 1.2, 2.8, 1.5, 900, 10)], [.01, -8, zapp(.5, 11 + v, 1700, 9500, 112, .4, .35)]], .95); return end(place(y, v, -17, .7), 1.1, .3)

@S('whip_wave', 1.3, 'normal', .16, 4, 4, 'a whip of wind: it swings, cracks, the echo comes back', 'bangs')
def f(v):
    T = .16; w = va(v, .08); y = put([[0, -13, air(T + .02, T, [[0, 700], [T, 4200]], 1.3, 5 + v)], [T, -1, own('whip', 0, 1.3 * w, sec=.3, hp=500, drive=5)], [T, 0, own('snap', v, 1.35 * w, drive=6)], [T, -7, own('bang', v, 2.1, sec=.12, hp=900, t60=.2)]], .7); return end(place(y, v, -11, .9), 1.3, .4)

@S('barrage', 2.4, 'heavy', 1.12, 5, 3, 'a dozen quick hits, ever closer, the last one ends it', 'bangs')
def f(v):
    g = G(20 + v); at = np.cumsum(np.linspace(.13, .062, 11)); at = at / at[-1] * .98; T = 1.12
    y = put([[a, -9 + 5 * i / 10, own('bang', v + i, g.uniform(1., 1.5), sec=.12, t60=.22, drive=5), (-1) ** i * g.uniform(.2, .6)] for i, a in enumerate(at)] + [[a, -10, own('snap', v + i, g.uniform(.7, 1.1), sec=.06, drive=5), (-1) ** i * .4] for i, a in enumerate(at)] + [[T, -2, tick(v, 2800, 6)], [T, 3, fall(bang(v + 6, 1.25), 0, 9, 1.8)], [T + .1, -10, own('bang', v + 1, .7, lp=2400, t60=1.), .4]], 2.2)
    return end(hole(place(y, v, -13, 1.6), T - .05, T), 2.4, .8)

@S('reverse_burst', 2.4, 'heavy', 1., 5, 3, 'time runs backwards into one point, silence, then it bursts', 'bangs')
def f(v):
    T = 1.; b = own('bang', v, .8, sec=1.)[::-1]; k = N(T - .07); y = put([[0, -5, ramp(b[-k:], [[0, 0], [.4, .3], [T - .08, 1], [T - .07, .9]])], [.45, -10, spray(.46, 22, 5 + v, 1., 2.2, .5, 900, 0)[::-1]], [T, -2, tick(v, 3300, 6)], [T, 2, fall(bang(v + 1, 1.1), 0, 9, 1.9)], [T + .01, -9, nb([[0, 6400], [.5, 600]], .5, .9, 9, 4 + v)]], 2.2); return end(hole(place(y, v, -14), T - .07, T), 2.4, .9)

@S('firework', 3.4, 'normal', .9, 4, 3, 'rocket climbs, bursts high over the houses, the sparks crackle down', 'bangs')
def f(v):
    T = .9; y = put([[0, -10, own('snap', v, .7, drive=4)], [.02, -13, air(T - .1, .35, [[0, 900], [T - .1, 5200]], 1.6, 3 + v)], [T, 0, fall(own('bang', v, 1.05, drive=4), 0, 9, 1.8)], [T, -3, fall(own('bang', v + 2, .6, lp=900, drive=5), 0, 8, 1.8)], [T + .3, -9, spray(1.8, 120, 6 + v, 1.8, 3.4, 1.1, 1800, 10)]], 3.1); return end(place(y, v, -13, 2., 6000), 3.4, 1.)
