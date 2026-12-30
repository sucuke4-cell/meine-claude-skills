"""The wild deck (Cards.luau): paper and thin air. Every card has the same little flick, so the ear knows: now something comes. What comes is each time another material: fire, ice, lightning, glass, a second he.
Two steps that become one, a breath of nothing, a cut from both sides, cards that rain. The last card gets a soft chord that asks a question and no answer."""
from .base import *
from .own import own, bang
from .bolts import soft, ramp_, hole
from .marvels import roar, fizz
from .puppet import tine, clack, two, nn
def flick(v, f=1., g=0): return put([[0, 0, nb([[0, 5200 * f], [.03, 2300 * f]], .045, .9, 8, 3 + v, .0006)], [.004, -4, st(modal(.05, [820 * f, 1760 * f, 3100 * f], [.02, .013, .008], [1, .6, .5]), 7, .4)], [.012, -9, own('snap', v, 1.8 * f, sec=.03, lp=8000)]], .12)   # one card leaves the thumb
def shuffle(v, sec, n, up=1.35): return put([[sec * (i / n) ** .85, -5 + 3 * np.sin(np.pi * i / n), flick(v + i, .85 * up ** (i / n)), -.4 + .8 * i / n] for i in range(n)], sec + .2)
def reveal(v, m): return put([[0, 0, two(flick(v, .7))], [-0., -5, two(own('whip', v, 1.2, sec=.14))], [.03, -6, two(tine(m, .7, v))], [.03, -10, two(tine(m + 7, .6, v))]], .8)
def ice(v, sec, n): g = G(20 + v); return put([[sec * (i / n) ** .8, -7 + 5 * i / n, st(modal(.16, g.uniform(1500, 5200) * np.array([1, 1.47, 2.31]), [.07, .04, .02], [1, .6, .4]), 9, .5), g.uniform(-.3, .5)] for i in range(n)] + [[sec * (i / n) ** .8 + .004, -9, own('snap', v + i, 1.3 + .4 * g.random(), sec=.05, lp=9000), g.uniform(-.3, .5)] for i in range(0, n, 2)], sec + .3)
def crackle(v, sec): g = G(40 + v); return put([[a, -3 - 9 * g.random(), nb([[0, 9000], [.02, 3000]], .03, .8, 14, int(g.integers(999)), .0004), g.uniform(-.2, .6)] for a in np.sort(g.random(22)) * sec], sec + .1)
_bank = {}
def _score(v):
    from orchestra import S
    S.seed(90 + v); L = .03
    ev = [(a - L, 'contrabass_pizz', p, .25, .7, 0) for a, p in ((.10, 'D2'), (.40, 'A2'), (.70, 'D2'))]
    ev += [(a - L, i, p, .16, vel, pan) for a, c in ((.92, ('D4', 'F4', 'A4')), (1.52, ('E4', 'G4', 'Bb4')), (2.10, ('F4', 'A4', 'C5')), (2.80, ('G4', 'Bb4', 'D5')), (3.32, ('A4', 'C#5', 'E5'))) for (i, vel, pan), p in zip((('trumpet', .75, .1), ('horn', .8, -.2), ('violins_spic', .9, -.4)), c)]
    ev += [(a - L, 'contrabass_pizz', p, .3, .9, .1) for a, p in ((.92, 'D2'), (1.52, 'E2'), (2.10, 'F2'), (2.80, 'G2'), (3.32, 'A2'))] + [(a, 'timpani', p, .3, .6, .1) for a, p in ((.92, 'D3'), (2.10, 'F3'), (3.32, 'A2'))]
    ev += [dict(t=3.48, inst='violins_trem', pitch=p, dur=.44, vel=.6, pan=-.3, attack=.12, release=.02) for p in ('A5', 'C#5')] + [(3.56 + .05 * j, 'timpani', 'A2', .08, .3 + .07 * j, .1) for j in range(7)]
    ev += [dict(t=4.0 - .005, inst=i, pitch=p, dur=.36, vel=1., pan=pan, release=.22) for i, p, pan in (('trumpet', 'D5', .1), ('trumpet', 'A4', .2), ('horn', 'F4', -.2), ('trombone', 'D3', .3), ('tuba', 'D2', 0), ('violins', 'D6', -.4), ('cellos', 'D3', .3))] + [(4.0, 'crash', None, None, .9, -.1), (4.0, 'bass_drum', None, None, 1., 0), (4.0, 'timpani', 'D3', .7, 1., .1)]
    ev += [dict(t=4.88, inst=i, pitch=p, dur=.82, vel=.42, pan=pan, attack=.18, release=.12) for i, p, pan in (('violins_trem', 'G#5', -.4), ('violins_trem', 'D5', -.2), ('cellos', 'E3', .3), ('cellos', 'Bb3', .2))] + [(5.90 - L, 'violins_pizz', 'D5', .2, .7, .2), (5.90 - L, 'contrabass_pizz', 'D2', .3, .8, 0)]
    x = S.room(S.render(ev, dur=6.4), size=.55, mix=.18)[:N(6.2)]; return x / (np.abs(x).max() + 1e-9)
@S('wild_deck', 6.2, 'heavy', 4.0, 5, 2, 'cards spring from hand to hand, five cards are turned over: fire, ice, lightning, a wall of glass that stops a lump of ice, a double; two runners cut through him from both sides, cards rain, a last card that nobody sees', 'cards')
def f(v):
    if v not in _bank: _bank[v] = _score(v)
    w = va(v, .03); g = G(6 + v); F, FH, I, IH, B, TH, ST, TW, C, SI, LA = .92, 1.14, 1.52, 1.76, 2.17, 2.70, 2.95, 3.32, 4.0, 4.42, 4.90
    rain = [[C + .18 + 1.1 * g.random(), -13 - 7 * g.random(), flick(int(g.integers(99)), g.uniform(.6, 1.1)), g.uniform(-.7, .7)] for _ in range(16)]
    y = put([[a, d, two(x), *p] for a, d, x, *p in [[0, -1, _bank[v]], [.08, -2, shuffle(v, .55, 22), -.2], [.72, -9, own('whip', v, 1., sec=.2), -.2],
      *[[a - .02, -1, reveal(v + i, m), -.15] for i, (a, m) in enumerate(((F, 74), (I, 76), (2.10, 77), (2.80, 79), (TW, 81)))],
      [F + .04, -1, roar(.55, 3 + v, [[0, 700], [.16, 1900 * w], [.55, 420]], [[0, 0], [.04, .8], [.2, 1], [.55, 0]], .8), .1], [F + .04, -8, crackle(v, .7), .3], [FH, -2, bang(v, .8), .35], [FH, -3, body(140 * w, 60, .04, .2, 12, .4), .35], [FH, -4, blast(.4, 5200, 1500, 520, 240, .28, 9, 4 + v), .35],
      [I + .02, -3, ice(v, .24, 13), .1], [I, -11, air(.32, .22, [[0, 3000], [.32, 6500]], 1.2, 5 + v), .1], [IH, -3, steel(2400, 9800, 11, .4, 4 + v), .35], [IH, -5, body(190 * w, 80, .03, .14, 11, .3), .35], [IH, -5, own('snap', v + 1, .8), .35],
      [B, 1, nb([[0, 11000], [.05, 5200], [.2, 1800]], .16, .7, 15, 6 + v, .0004), .25], [B, -1, bang(v + 1, 1.3), .3], [B, -4, body(150 * w, 52, .04, .3, 13, .5), .3], [B + .02, -5, crackle(v + 3, .36), .3], [B + .02, -13, st(sat(sine(np.full(N(.34), 112.)) * ad(.34, .004, .3), 18), 9, .4), .3],
      [2.52, -6, own('snap', v + 2, .7), .4], [2.60, -1, steel(1900, 8200, 14, .35, 9 + v), .4], [2.60, -4, debris(.6, 26, 7 + v, 1400, 7000), .4], [TH - .06, -6, own('whip', v + 3, .8, sec=.2), .3], [2.76, -9, chime([nn(86), nn(93)], .5, 3.51, .9, .03), -.2],
      [ST, 0, steel(1300, 9000, 16, .55, 10 + v), -.1], [ST, -1, bang(v + 2, 1.1), -.1], [ST, -4, body(230 * w, 96, .03, .2, 12, .4), -.1], [ST + .02, -5, debris(.5, 24, 8 + v, 1800, 8200), .1], [ST + .02, -9, chime([nn(81), nn(88)], .7, 3.51, .8, .02), -.1],
      [TW + .02, -8, st(chirp(300, 1250, .22) * np.linspace(.2, 1, N(.22)) + .7 * chirp(309, 1290, .22) * np.linspace(.2, 1, N(.22)), 9, .6), .1], [3.50, -7, chime([nn(90), nn(90.3), nn(97)], .6, 3.51, .9, .03), .5],
      *[[3.80 + .045 * i, -8 + i, own('bang', v + i, 1.4, sec=.05, lp=2600), (-.5, .5)[i % 2]] for i in range(3)], [3.80, -9, air(.13, .12, [[0, 500], [.13, 3400]], 1., 7 + v)],
      [C - .02, 0, own('whip', v + 4, .75, sec=.2), .3], [C + .03, 0, own('whip', v + 5, .9, sec=.2), -.3], [C, 2, bang(v + 3, 1.0)], [C, 1, body(150 * w, 40, .06, .6, 15, .7)], [C + .004, -2, steel(2200, 9800, 14, .6, 11 + v)], [C, -3, blast(.6, 8200, 2600, 760, 200, .4, 11, 8 + v)], *rain,
      [SI, -5, own('bang', v + 5, .85, sec=.25, lp=3200), .0], [SI, -5, body(130 * w, 56, .03, .2, 11, .4), .0], [4.52, -7, shuffle(v + 5, .42, 16, 1.6), .2], [4.64, -10, fizz(.4, 90, 9 + v), -.5],
      [LA - .02, -4, reveal(v + 9, 86), .2], [5.24, -12, air(.24, .16, [[0, 900], [.24, 2400]], 1.1, 9 + v), .2], [5.55, -3, flick(v + 7, .8), .2], [5.55, -7, own('snap', v + 4, 1.2), .2], [5.78, -8, own('whip', v + 1, 1.7, sec=.1), .2], [5.88, -5, tine(98, .5, v), .25]]], 6.2)
    y = soft(out(y, 6.2, .9, .13, 5600, 200), .65); return hole(y, C - .07, C - .02)
