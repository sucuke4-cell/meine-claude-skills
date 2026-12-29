"""Explosions in three sizes, times fit VfxKit/Blast.luau (0 s = start of the effect). Rules: skills/sfx-designer/references/anime-toene.md, part "Explosions".
Every layer carries a number: the same six steps as the picture (1 flash, 2 fire, 3 following bursts, 4 smoke, 5 stones and sparks, 6 pressure). ONLY = n builds the first n (lesson film)."""
from .base import *
ONLY = 99; pick = lambda L, sec: put([l[1:] for l in L if l[0] <= ONLY], sec)
def boom(s, f0, f1, t60, seed, hold=0, a=.0008, top=2600, d=12): return st(flt(sat(svf(white(s, seed), cv([[0, f0], [.03, f0 * .7], [.25, f0 * .34], [s, f1]], s), .8) * ad(s, a, t60, hold), d, 'hard'), top, 'lp'), 9, .3)      # the low-pass comes AFTER the clipper: the clipper makes new highs
def fall(sec, pts, t60, d=24, hp=52): y = sat(sine(cv(pts, sec), p0=.25) * ad(sec, .006, t60, .06), d); return flt(flt(y, hp, 'hp'), 1400, 'lp')      # one falling tone, driven hard, fundamental thinned out: loud on a phone too
def dip(y, at, g=5, s=.09):                                                 # everything steps back for a moment, then the next burst hits: this makes it a second burst and not a louder first one
    t = np.arange(len(y)) / R; return y * db(-g * np.clip(np.minimum((t - at + s) / .03, (at - t) / .003), 0, 1) if ONLY > 2 else 0 * t)[:, None]
def chest(sec, t60, hold=.1): return st(flt(sat(svf(pink(sec, 9), cv([[0, 215], [sec, 150]], sec), .9, 'bp') * ad(sec, .002, t60, hold), 10), 700, 'lp'), 11, .3)

@S('blast_small', 1.2, 'normal', 0, 4, 3, 'small fire burst: dark puff, body, licking flame', 'blast')
def f(v):
    w = va(v); y = pick([[1, 0, -15, tick(v, 3300, 4)], [2, 0, 0, boom(.5, 1050 * w, 230, .42, 2 + v, .05, .004, 2200)], [2, .004, -5, fall(.4, [[0, 190 * w], [.06, 105], [.4, 62]], .3, 16)],
     [2, .02, -6, fire(.8, 4 + v, .6, .05)], [4, .06, -9, roll(1., 3 + v, 420, 13, .8, .08)], [5, .1, -17, debris(.7, 14, 3 + v, 900, 4200)], [6, 0, -7, chest(.5, .4, .02)]], 1.2)
    return out(y, 1.2, .7, .12, 3500, 160)

@S('blast_fire', 3.4, 'heavy', 0, 4, 2, 'fire blast: hard falling tone, dark roar, two bursts from other places, long roll', 'blast')
def f(v):
    w = va(v, .05); y = pick([[1, 0, -13, tick(v, 3300, 5)], [1, .002, -16, st(chirp(6000, 260, .03, .7))],
     [2, .008, -2, fall(2., [[0, 240 * w], [.14, 120], [.33, 60], [.41, 48], [2., 35]], 1.9)], [2, 0, 0, boom(2.4, 1150 * w, 210, 1.5, 2 + v, .05)], [2, .02, -4, fire(2.6, 5 + v, 2.4, .10)], [2, 0, -11, real('1138@.02 d.3 sp.9 dr10 hp100 lp2500 f.001/.2', v)],
     [3, .24, 1, boom(1.3, 1500 * w, 200, .9, 21 + v, .03, .006), -.3], [3, .24, -5, body(165, 46, .05, .5, 14, .8), -.2], [3, .46, -1, boom(1.2, 1250 * w, 190, .9, 31 + v, .03, .008), .32], [3, .46, -8, body(140, 44, .05, .5, 14, .8), .2],
     [4, .06, -3, roll(3.2, 4 + v, 430, 13, 3.2, .12)], [4, .08, -11, real('1342@.35 d2 sp.8 dr4 lp2800 f.05/1.2', v)],
     [5, .24, -15, debris(1.8, 60, 5 + v, 900, 5000)], [6, .004, -6, sub(98, 36, 1.7, 10)], [6, 0, -3, chest(2.2, 1.9)]], 3.4)
    return out(dip(dip(y, .24), .46, 4), 3.4, 1.7, .15, 2600, 130, .025)

@S('blast_giant', 7., 'final', .6, 4, 1, 'giant explosion: light is sucked in, nothing, then blast after blast and a long roll', 'blast', ['late'])
def f(v):
    H = .6; g = lambda k, t, *a: [k, H + t, *a]
    y = pick([[1, 0, -13, st(suck(.42, 180, 2600, 3, 1.4, 180))], g(1, 0, -14, tick(v, 3200, 5)),
     g(2, 0, 0, boom(5.2, 1200, 160, 4.8, 2, .12)), g(2, .006, -2, fall(4., [[0, 220], [.16, 118], [.4, 60], [.6, 46], [4., 33]], 3.6)), g(2, .03, -5, fire(4.5, 6, 4.2, .14)), g(2, 0, -10, real('1138@.02 d.3 sp.8 dr10 hp100 lp2500 f.001/.2')), g(2, 0, -9, real('1807@.0 d.2 sp.4 dr8 hp90 lp2500 f.001/.2')),
     *[g(3, t, q, boom(1.5, fr, 180, t6, 20 + i, .02, .012), p) for i, (t, q, fr, t6, p) in enumerate([(.22, -1.5, 1700, .8, -.32), (.45, -1.5, 1500, .9, .32), (.82, -2, 1350, 1., 0), (1.3, -4, 1100, 1.2, -.2), (1.85, -7, 900, 1.3, .2)])], g(3, .45, -7, body(150, 42, .06, .6, 14, .9)), g(3, .82, -8, body(130, 40, .06, .6, 14, .9)),
     g(4, .05, -1, roll(6.2, 5, 420, 13, 7., .12)), g(4, .05, -9, real('1342@.35 d2 sp.7 dr4 lp3000 f.05/1.4')), g(5, .35, -15, debris(3., 100, 6, 900, 5200)),
     g(6, .004, -5, sub(98, 34, 3.4, 10)), g(6, 0, -1, chest(5.2, 5., .25))], 7.)
    y = pad(rev(y, 2.6, .03, 2200, 120, mix=.16), 7.); return hole(y, .425, H)
