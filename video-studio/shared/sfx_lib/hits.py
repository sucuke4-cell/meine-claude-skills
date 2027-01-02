"""The three hits of block `hit` (roblox/vfx-kit/tools/vfx_recipe.py), one file per hit on the clock of the picture: 0 = fx:Emit(), .24 contact, .54 the second and bigger burst out of the floor, then after-shocks.
Made of the user's own recordings (bangs, snaps, whip: own.py) and synthesis, no foreign recording. One creature rule: each element has its own way in, own material and own tail; only the clock is shared."""
from .base import *
from .own import *
from .blasts import boom, fall as tone, dip, chest
from .bolts import spit
A, B = .24, .54
def ramp(y, pts): return y * cv(pts, len(y) / R)[:len(y), None]
def finish(y, sec, room, mix, lp, hp, v, street=-15):
    y = ramp(place(y, v, street, 1.5, sec=sec), [[0, 1], [1.5, 1], [2.5, .5], [sec, .04]])
    return ramp(hole(dip(out(y, sec, room, mix, lp, hp), B, 5, .08), A - .05, A), [[0, 1], [2.2, 1], [sec, .15]])      # real silence before the contact, a step back before the second burst
def blow(v, w=1., lead=0, g=0, lp=18000, k=0): return [[A, -4 - k, tick(v, 3100, 5)], [A, -3 + g, flt(own('bang', v + lead, 1.1 * w, sec=.5, t60=.5, drive=5), lp, 'lp')], [A, -6 + g, body(185 * w, 62, .03, .22, 13, .35)], [B, -2 - k, tick(v + 1, 2700, 6)], [B, 1.5 + g, flt(bang(v + lead + 2, 1.15 / w), lp, 'lp')]]      # contact = short and hard, second burst = bigger and deeper
ground = lambda v, seed, sec=2.2: [[B + .03, -13, debris(1.5, 46, seed + v, 500, 3200)], [B + .05, -5, roll(sec, seed + 3 + v, 380, 12, sec, .08)]]

@S('hit_magic', 3.2, 'heavy', B, 4, 3, 'power is pulled in, hard contact, lightning out of the body, big burst with bolts out of the floor, current jumps on, far roll', 'hits')
def f(v):
    w = va(v, .05); g = G(300 + v); up = ramp(zapp(.19, 3 + v, 1400, 6500, 110, .5), [[0, .05], [.12, .5], [.185, 1.2], [.19, 0]])
    bolts = [(A + .03 + .02 * i, -9, 1.25 + .1 * i, (-.5, .5, -.2, .4)[i]) for i in range(4)] + [(B + d, q, p, s) for d, q, p, s in ((.0, -5, .8, -.5), (.035, -6, .95, .5), (.07, -7, .7, -.1), (.12, -9, 1.1, .6), (.20, -11, 1.0, -.6), (.31, -13, 1.25, .3))]
    y = put([[0, -7, st(suck(.19, 260, 5600, 7 + v, 2., 220), 11, .6)], [0, -11, up], *blow(v, w, 1, -4)]
      + [[t, q, own('snap', v + i, p, sec=.16, drive=6), s] for i, (t, q, p, s) in enumerate(bolts)] + [[t + .004, q + 2, zapp(.2, 20 + i + 9 * v, 1700, 9500, 118 * w, .3, .22), s] for i, (t, q, p, s) in enumerate(bolts)]
      + [[B, -4, blast(.9, 12500, 4200, 900, 210, .7, 14, 4 + v, w)], [B, -6, body(165 * w, 42, .06, .6, 15, .8)], [B + .05, -9, flt(thunder(v, 250, 1900, 2.2, 700), 2600, 'lp')], *ground(v, 5),
         [B + .12, -11, ramp(spit(1.3, 46, 11 + v), [[0, 1], [.4, .7], [1.3, .1]])], [B, -3, zapp(.5, 31 + v, 1500, 9000, 110 * w, .25, .5)], [B + .3, -10, ramp(zapp(1.3, 37 + v, 1800, 8000, 110 * w, .55), [[0, 1], [1.3, .06]])], [B + .02, -18, ramp(st(sat(svf(sum(ssaw(f * np.ones(N(1.7)), n=5, cents=22, seed=v) for f in (220., 330., 440.)), cv([[0, 3600], [.5, 1500], [1.7, 500]], 1.7), 1.4) * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(cv([[0, 31], [1.7, 11]], 1.7)) / R))), 6), 9, .5), [[0, 1], [.5, .6], [1.7, .02]])], [B + .10, -22, twinkle(1.5, 15, 6, 15, 6 + v, .3, .8, [[0, 1], [1.5, .2]])]], 3.2)
    return finish(y, 3.2, 1.5, .13, 4200, 170, v, -22)

@S('hit_fire', 3.2, 'heavy', B, 4, 3, 'air is sucked in, contact lights it, the big fire blast rolls up, flames lick, embers pop', 'hits')
def f(v):
    w = va(v, .05); g = G(400 + v)
    y = put([[0, -7, st(suck(.19, 180, 2500, 7 + v, 1.2), 11, .6)], [.0, -12, ramp(fire(.19, 9 + v), [[0, .1], [.18, 1], [.19, 0]])], *blow(v, w * .95, 4, -14, 1300, 14), [A, -2, boom(.5, 1700 * w, 300, .36, 12 + v, .05, .02, 3200)], [A + .01, -3, fire(.5, 14 + v, .4, .03)],
      [B, 0, boom(2.2, 1700 * w, 260, 1.6, 2 + v, .12, .022, 3000)], [B + .006, -3, tone(1.7, [[0, 230 * w], [.14, 116], [.34, 58], [1.7, 36]], 1.5)], [B + .01, 0, fire(2.5, 5 + v, 2.3, .09)], [B, -11, blast(.7, 6000, 2600, 700, 200, .5, 13, 6 + v, w)], [B, -6, chest(1.7, 1.4)], *ground(v, 15, 2.5),
      [B + .16, -5, boom(.9, 1150 * w, 200, .7, 31 + v, .02, .01), .3], [B + .16, -12, own('bang', v + 6, .6, sec=.6, t60=.5, lp=1500), .3]]
      + [[B + .25 + .2 * i, -4 - 1.5 * i, air(.34, .12, [[0, 500], [.12, 1500 - 120 * i], [.34, 420]], 1., 40 + i + v, kind=pink), (-.5, .5, -.3, .4)[i]] for i in range(4)]      # tongues of flame, each one passes on another side
      + [[float(t), -18 - 5 * float(g.random()), own('snap', int(g.integers(5)), float(g.uniform(.55, 1.)), sec=.05, lp=3800), float(g.uniform(-.7, .7))] for t in B + .35 + 1.5 * np.sort(g.random(16))], 3.2)
    return finish(y, 3.2, 1.5, .12, 2800, 130, v, -20)

@S('hit_ice', 3.2, 'heavy', B, 4, 3, 'cold air is drawn in, contact cracks, blocks of ice break out of the floor one after the other, splinters fall, frost settles', 'hits')
def f(v):
    w = va(v, .05); g = G(500 + v); ice = lambda q, f0, t6: modal(t6 * 1.3, np.array([1., 1.43, 1.97, 2.89]) * f0 * q.uniform(.94, 1.06, 4), np.array([1., .7, .45, .3]) * t6, np.array([1, .7, .5, .35]), int(q.integers(9999)), .002)
    grow = np.r_[B + .005 + .30 * (np.arange(11) / 11) ** 1.25]
    y = put([[0, -9, st(suck(.19, 900, 6800, 7 + v, 1.6), 11, .6)], [0, -14, ramp(grains(.19, np.sort(g.random(12)) ** .6 * .15, lambda q: ice(q, q.uniform(1500, 3200), .05), 4 + v), [[0, .3], [.19, 1]])], *blow(v, w * 1.08, 2, -7)]
      + [[A + .004 + .028 * i, -6 - i, own('snap', v + i, .75 + .09 * i, sec=.2, drive=5), (-.4, .4, -.1)[i]] for i in range(3)]
      + [[float(t), 1 - .5 * i, own('snap', v + i, (.50, .62, .55, .74, .58, .82, .66, .9, .7, .98, .8)[i] * w, sec=.28, drive=6, lp=7500), (-.5, .5, -.2, .6, -.6, .25, -.35, .45, 0, -.5, .5)[i]] for i, t in enumerate(grow)]
      + [[float(t) + .004, -9 - .5 * i, st(sat(ice(g, float(g.uniform(700, 1700)), .12), 9), 9, .5), (.5, -.5)[i % 2]] for i, t in enumerate(grow[::2])]
      + [[B, -5, blast(.6, 11000, 3600, 1000, 260, .42, 14, 4 + v, w)], [B, -10, body(150 * w, 46, .05, .35, 15, .6)], [B, -11, chest(.7, .5)], [B + .04, -9, flt(own('bang', v + 5, .5, sec=1.2, t60=1.), 1500, 'lp')], [B + .03, -9, debris(1.5, 60, 25 + v, 900, 5200)], [B + .05, -15, roll(1.5, 28 + v, 420, 12, 1.1, .05)],
         [B + .22, -11, ramp(grains(1.5, np.sort(g.random(34)) ** 1.4 * 1.4, lambda q: ice(q, np.exp(q.uniform(np.log(900), np.log(2900))), q.uniform(.04, .11)) * q.uniform(.3, 1), 8 + v), [[0, 1], [1.5, .25]])],      # splinters land: dark and crooked, never two clean notes
         [B + .10, -12, ramp(air(1.9, .25, [[0, 5200], [.5, 3400], [1.9, 1500]], .8, 50 + v, wd=.7), [[0, 1], [1.9, .3]])]], 3.2)
    return finish(y, 3.2, 1.6, .15, 6000, 170, v, -27)
