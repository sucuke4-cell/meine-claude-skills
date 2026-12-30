"""Speed lightning (Speed.luau): the sound shows the same trick as the picture. While she runs everybody else's time stands, so the world gets dull and far away and only she is sharp.
The blows are dull too, they have not "arrived" yet. Then it is quiet. The lightning comes too late: the whole way cracks once from start to end, the five blows are heard again, now open and hard, and the bang."""
from .base import *
from .own import own, bang, snap, thunder
from .arts import flaps
from .bolts import spit, soft, ramp_, hole

def rain(sec, seed, n=95):    # drops on stone and in puddles, each its own place: a hiss alone sounds like a radio
    g = G(seed); y = grains(sec, np.sort(g.random(int(sec * n))) * (sec - .06), lambda q: (lambda d: svf(white(d, int(q.integers(1e6))), float(q.uniform(1800, 6500)), 2.2) * ad(d, .0008, d * .7) * q.random() ** 2)(float(q.uniform(.008, .03))))
    return y * .5 + bubbles(sec, int(sec * 11), seed + 1, 900, 2800) * .35 + st(flt(pink(sec, seed + 2), 2400, 'hp'), 11, .9) * .05

two = lambda y: y if y.ndim == 2 else np.stack([y, y], 1)
def moves(y, pan):            # places a long sound along her way: [[s, -1..1]...], also a little quieter behind him
    p = cv(pan, len(y) / R); y = two(y); m = y.mean(1); return np.stack([m * np.cos((p + 1) * np.pi / 4), m * np.sin((p + 1) * np.pi / 4)], 1) * 1.3 + y * .15

@S('speed_run', 6.9, 'heavy', 4.60, 5, 2, 'lightning wakes in the shoes, the world gets dull, she starts with a crack, races round him, five dull blows, soles brake, silence; then the late lightning cracks along the way, five hard blows, one bang, thunder, rain', 'speed')
def f(v):
    SL, GO, B, EX, ST, LT, BO, LA = .32, .72, (2.24, 2.42, 2.60, 2.78, 2.98), 3.06, 3.72, 4.22, 4.60, 5.66; w = va(v, .04)
    wet = rain(6.9, 3 + v); wet = two(wet); t = np.arange(len(wet)) / R; slow = np.clip(np.interp(t, [0, SL, SL + .25, LT - .02, LT + .05, 6.9], [0, 0, 1, 1, 0, 0]), 0, 1)[:, None]
    world = wet * (1 - slow) + flt(wet, 420, 'lp') * slow * .8
    way = [[0, -.1], [.25, .1], [.6, .45], [.95, .1], [1.25, -.3], [1.5, -.4], [2.4, .1], [3.0, .6]]
    rush = moves(air(1.62, .16, [[0, 700], [.16, 3400], [.9, 2300], [1.25, 3000], [1.62, 1600]], 1.0, 21 + v, wd=.4), way)
    cur = moves(ramp_(zapp(2.5, 31 + v, 1500, 8200, 104 * w, .42), [[0, .2], [.08, 1], [1.4, .8], [2.3, .55], [2.5, 0]]), way)
    feet = [[GO + .125 * i + .02 * (i % 3), -13 + (i % 2), own('snap', v + i, .92 + .07 * (i % 4), sec=.05, hp=500, drive=4), float(np.interp(.125 * i, [q[0] for q in way], [q[1] for q in way]))] for i in range(1, 12)]
    dull = lambda y, f=700: flt(two(y), f, 'lp')
    pan = (-.5, .5, .1, -.1, -.3)
    blows = [q for i, a in enumerate(B) for q in ([a, -5 + .6 * i, dull(body(150 * w * (1 + .05 * i), 52, .03, .22, 14, .5), 520), pan[i]], [a, -9, dull(own('bang', v + i, 1.1 + .06 * i, sec=.16), 1300), pan[i]], [a, -15, own('snap', v + i, 1.3 + .1 * i, sec=.05, hp=1600), pan[i]], [a - .07, -17, own('whip', v + i, 1.35, sec=.12), pan[i]])]
    # soles on wet stone: a narrow band that judders, falls a little and dies with her speed
    n = N(.66); g = G(41 + v); grip = np.clip(.55 + flt(g.standard_normal(n), 46, 'lp') * 7, .05, 1.4); band = svf(pink(.66, 8 + v), cv([[0, 2050 * w], [.3, 1650], [.66, 900]], .66), 7) + .6 * svf(white(.66, 9 + v), cv([[0, 3300 * w], [.66, 1900]], .66), 5)
    brake = st(sat(band * grip * cv([[0, 0], [.05, 1], [.45, .7], [.66, 0]], .66), 8), 9, .3)
    late = [[LT + .26 * i / 9, -9 + .7 * i, own('snap', v + i, 1.5 - .05 * i, sec=.10, hp=600, drive=5), -.75 + 1.1 * i / 9] for i in range(10)]
    hard = [q for i in range(5) for q in ([LT + .02 + .075 * i, -4 + .7 * i, bang(v + i, 1.35 - .07 * i), pan[i]], [LT + .02 + .075 * i, -5 + .5 * i, body(190 * w + 14 * i, 60, .02, .12, 13, .5), pan[i]])]
    y = put([[a, g_, two(x), *p] for a, g_, x, *p in [[0, -11, world], [.10, -19, own('whip', v, .8, sec=.2, lp=1500)], [.12, -20, flaps(.3, [.02, .1, .2], 4 + v, 700)], [.12, -11, ramp_(spit(.60, 46, 5 + v), [[0, .15], [.35, .6], [.60, 1.3]])], [.30, -15, ramp_(zapp(.42, 12 + v, 1200, 6200, 92, .5), [[0, .05], [.38, 1], [.42, 0]])],
      [SL, -12, st(body(118, 34, .26, .7, 9, .2), 9, .3)], [SL + .02, -14, st(sat(svf(pink(.55, 14 + v), cv([[0, 2600], [.35, 300], [.55, 160]], .55), 1.4) * ad(.55, .02, .4), 8), 11, .7)], *heart(.46, -17),                 # time gets thick
      [GO - .16, -13, st(suck(.155, 500, 5200, 4 + v), 9, .5)], [GO, -1, tick(v, 3000, 6)], [GO, 0, bang(v + 2, 1.0)], [GO, -3, own('snap', v + 3, .7, drive=6)], [GO, -5, body(180 * w, 48, .05, .5, 14, .7)], [GO + .01, -8, nb([[0, 6200], [.14, 2200], [.6, 500]], .6, .9, 9, 6 + v)], [GO + .05, -17, debris(.8, 22, 7 + v, 700, 3600)],
      [GO + .02, -3, rush], [GO + .03, -6.5, cur], *feet, [1.95, -15, dull(roll(1.7, 9 + v, 200, 6, 3., .3), 260)], *blows,
      [EX + .06, -9, brake], [EX + .06, -13, spit(.6, 34, 15 + v) * fade(.6)], [EX + .02, -12, air(.62, .05, [[0, 2600], [.62, 500]], seed=17 + v)], [EX + .1, -16, debris(.7, 18, 11 + v, 1400, 5000)], [ST, -14, dull(own('bang', v + 6, .9, sec=.14), 900)],
      *heart(3.84, -13), [3.98, -12, st(suck(.23, 300, 6200, 5 + v), 10, .6)],                                                                                       # she stands. nothing. then the air is pulled in
      *late, [LT, -10, moves(zapp(.36, 51 + v, 1800, 9600, 122, .3), [[0, -.8], [.36, .1]])], *hard,
      [BO, 0, tick(v, 2800, 6)], [BO, 2, bang(v + 4, .95)], [BO, -1, crack(v, 1600 * w, 60, 16)], [BO, -3, blast(1.1, 14000, 4400, 900, 190, .9, 14, 4 + v, w)], [BO, -3, body(168 * w, 38, .07, .8, 15, .9)], [BO + .006, -6, zapp(.3, 23 + v, 1800, 9600, 116, .4)],
      [BO + .10, -7, own('bang', v + 1, 1.25, sec=.25, hp=1000), .5], [BO + .17, -9, own('bang', v + 5, 1.15, sec=.25, hp=900), -.5], [BO + .06, -11, debris(1.5, 46, 5 + v, 600, 3600)], [BO + .12, -2, flt(thunder(v + 3, 320, 2500, 2.1, 1400), 2400, 'lp')],
      [LT + .10, -13, flaps(1.4, list(np.sort(G(6 + v).random(26)) * 1.3), 5 + v, 1100)], [LA, -6, body(112, 46, .03, .24, 13, .5)], [LA, -10, own('bang', v + 7, .9, sec=.18, lp=2600)], [LA + .02, -17, debris(.5, 12, 8 + v, 500, 2600)],
      [5.9, -23, spit(.7, 9, 25 + v)]]], 6.9)
    y = soft(out(y, 6.9, 1.6, .12, 4200, 160), .8); return hole(hole(y, GO - .025, GO), BO - .025, BO)
