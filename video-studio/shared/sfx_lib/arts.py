"""Three more kinds of effects (smoke, wind and cloth live in veils.py now, their helpers puff, flaps and turning stay here), times fit VfxKit/Arts.luau, first versions (sand, gravity and light live in forces.py now) (0 s = start of the effect). One material each, no shared boom:
sand = millions of grains, heavy but soft | gravity = everything is sucked out, silence, then weight | light = bells and voices, no hit at all"""
from .base import *
from .kinds import P, swish, brush
def puff(v, f=900, n=.5, g=1): w = va(v); return st(sat(svf(pink(n, 3 + v) * ad(n, .004, n * .8), cv([[0, f * 2.2 * w], [.06, f * w], [n, f * .3]], n), .7), 9 * g), 15, .5)      # cotton: the top is missing on purpose
def flaps(sec, times, seed, f=900): return grains(sec, np.array(times), lambda q: svf(white(.075, int(q.integers(1e6))), cv([[0, f * q.uniform(.9, 1.5)], [.02, f * .55], [.075, f * .3]], .075), 1.1, 'bp') * ad(.075, .003, .06), seed)     # single flaps of a heavy cloth
def turning(sec, seed, f, rate, dep=.55, q=1.2): t = np.arange(N(sec)) / R; ph = TAU_ * np.cumsum(np.broadcast_to(cv(rate, sec) if isinstance(rate, list) else rate, t.shape)) / R; x = svf(pink(sec, seed), cv(f, sec) * (1 + .35 * np.sin(ph)), q, 'bp'); p = np.cos(ph) * dep; return np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1) * (1 + .4 * np.sin(ph))[:, None]      # wind that walks around the head
TAU_ = 2 * np.pi
def vowel(sec, notes, seed=1, a=.35, r=1.2):      # soft voices far away: saws through two slow vowels, many small mistunings
    y = sum(ssaw(np.full(N(sec), f), n=5, cents=16) * g for f, g in notes); y = svf(y, cv([[0, 420], [sec * .4, 900], [sec, 520]], sec), 1.6) + .5 * svf(y, cv([[0, 900], [sec * .5, 1500], [sec, 1000]], sec), 5, 'bp'); return st(y * cv([[0, 0], [a, 1], [sec - r, .8], [sec, 0]], sec), 17, .7)

@S('art_sand', 2.6, 'heavy', .36, 5, 2, 'the ground shivers, three waves of sand rear up, each one heavier, then it pours and trickles', 'arts', ['late'])
def f(v):
    w = va(v, .06); g = G(v + 31); hiss = lambda sec, seed, f, e: st(sat(svf(white(sec, seed) * np.clip(1 + flt(white(sec, seed + 5), 60, 'lp') / .04 * .4, .3, 2), cv(f, sec), .7, 'bp') * cv(e, sec), 7), 15, .8)
    y = put([[0, -8, mat('impact_sand', v, 1.6, sec=.6)]] + [[t, -5 + 2 * i, roll(1.3, 3 + v + i, 240 + 60 * i, 17, 1., .05), (-.4, 0, .3)[i]] for i, t in enumerate((0, .13, .27))] + [[t, -1 + 2 * i, hiss(.95 + .2 * i, 7 * i + v, [[0, 700], [.18, 3000 * w - 350 * i], [.9, 1000]], [[0, 0], [.16, 1], [.45, .7], [.95 + .2 * i, 0]]), (-.4, 0, .3)[i]] for i, t in enumerate((0, .13, .27))]
      + [[.36, 0, body(120 * w, 42, .06, .42, 14, .7)], [.36, -5, nb([[0, 1500 * w], [.12, 560], [.5, 260]], .42, .7, 10, 3 + v, .02)], [.95, -3, body(96 * w, 40, .05, .34, 13, .6)], [.93, 0, hiss(1.5, 41 + v, [[0, 1700], [.2, 2600 * w], [1.5, 3400]], [[0, 0], [.1, 1], [.5, .55], [1.5, 0]])], [1.15, -15, grains(1.4, np.sort(g.random(170)) ** 1.3 * 1.35, lambda q: svf(white(.012, int(q.integers(1e6))), q.uniform(3000, 8200), 3, 'bp') * ad(.012, .0006, .009), 5 + v)]], 2.6)
    return out(y, 2.6, .6, .08, 6500, 110)

@S('art_gravity', 3.3, 'heavy', 1.68, 6, 2, 'deep pull that rises, stones, everything is sucked in, true silence, then the weight comes back', 'arts')
def f(v):
    T0, T = 1.48, 1.68; w = va(v, .04); L = T0
    y = put([[0, -9, st(sat(ssaw(cv([[0, 36], [.6, 44], [1.05, 49], [L, 110]], L), n=5, cents=26) * cv([[0, 0], [.4, .8], [L - .02, 1], [L, 0]], L), 9), 9, .5)], [0, -13, turning(L, 5 + v, [[0, 240], [1., 520], [L, 2600 * w]], [[0, .8], [1., 2.2], [L, 9]], .8, 2) * cv([[0, 0], [.4, .6], [L - .01, 1.2], [L, 0]], L)[:, None]], [.1, -13, debris(1.2, 26, 3 + v, 420, 1900)], [1.0, -4, st(suck(T0 - 1.0, 180, 5200, 4 + v, 2.4, 260), 13, .7)], [T0 - .02, -9, st(chirp(900, 60, .05, .5))],
      [T, 1, blast(1.5, 7500, 2300, 620, 120, 1.1, 14, 5 + v, w)], [T, 0, body(150 * w, 34, .08, .95, 15, .9)], [T, -1, tick(v, 1900, 5)], [T, -3, mat('stone_break', v, 2., cut=.01, sec=1.2)], [T + .02, -3, roll(1.55, 9 + v, 300, 11, 1.5, .05)], [T, -9, st(modal(1.5, np.array([55., 82.6, 147, 233]) * 2, [1.4, 1.1, .7, .4], [1, .7, .4, .25]), 11, .6)], [T + .25, -9, debris(1.2, 40, 13 + v, 500, 3000)]], 3.3)
    y = out(y, 3.3, 1.6, .13, 3400, 130); return hole(y, T0, T)

@S('art_light', 3.8, 'normal', .62, 4, 2, 'one small bell, the shafts come down as a run of bells, a soft chord of voices opens, single glints', 'arts', ['late'])
def f(v):
    w = 1; run = P(3, 5, 8, 10); t = (.30, .38, .46, .54)
    y = put([[0, -9, chime([note(-4), note(3)], 1.6, 2., .8)], [.05, -21, twinkle(.6, 9, 10, 18, 3 + v)]] + [[t[i], -7 + i, chime([f, f * 1.5], 1.3, 2., .7), (-.4, .4, -.15, .5)[i]] for i, f in enumerate(run)] + [[a, -17, air(.16, .1, [[0, 7000], [.1, 3400], [.16, 2000]], 1.4, 5 + i), (-.4, .4, -.15, .5)[i]] for i, a in enumerate(t)]
      + [[.62, -2, chime(P(-9, -2, 3, 7, 10, 15), 2.6, 2., .9, .012)], [.55, -1, vowel(2.9, [(note(-21), .8), (note(-9), 1), (note(-2), .9), (note(3), .8), (note(7), .7), (note(10), .4)], 3 + v)], [.62, -14, st(modal(2.4, np.array([110., 165, 220.5]), [2.2, 1.6, 1.2], [1, .6, .4]) * ad(2.4, .02, 2.2), 7, .4)], [.60, -15, air(1.4, .12, [[0, 1500], [.12, 5200], [1.4, 2400]], .7, 9 + v)], [.9, -17, twinkle(2.2, 17, 12, 24, 7 + v, .3)]], 3.8)
    return out(y, 3.8, 2.4, .24, 9000, 180)
