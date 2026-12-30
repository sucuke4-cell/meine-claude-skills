"""The Great Bear (Stars.luau): seven stars are seven glass notes with a thin string between them, the figure is torn from the sky, it lands in water, breathes in and speaks: low brass and air, not a faked animal.
A moment of nothing, the paw comes down with the whole lake. Then the notes climb home. One star was forgotten: a falling whistle, a small bonk, two hops."""
from .base import *
from .own import own, bang
from .bolts import soft, ramp_, hole
from .marvels import roar, wet, fizz
from .wonders import gloop
from .puppet import tine, clack, two, nn
_bank = {}
def splash(v, sec=1.5, big=1.):   # a splash of our own: slap, a hollow that closes, sheets of water that rise and fall, drops, foam that fizzes out
    g = G(60 + v); q = 1 / big ** .5; sheet = lambda a, l, hi, k: st(sat(svf(white(l, k), cv([[0, hi], [l * .3, hi * .55], [l, hi * .22]], l), .55, 'lp') * cv([[0, 0], [.05 * l, 1], [.35 * l, .55], [l, 0]], l) * (1 + .45 * flt(white(l, k + 1), 38, 'lp') / .06).clip(.2, 1.8), 6), 14, .9)
    drops = [[.16 + (sec - .45) * g.random() ** 1.5, -13 - 9 * g.random(), gloop(.05 + .05 * g.random(), g.uniform(420, 1300) * q, g.uniform(1300, 3000) * q, 30 + i + v), g.uniform(-.7, .7)] for i in range(int(26 * big))]
    return put([[a, d, two(x), *p] for a, d, x, *p in [[0, 0, nb([[0, 7000], [.05, 2600], [.25, 700]], .22, .6, 12, 3 + v, .001)], [.012, -2, body(190 * q, 62 * q, .06, .22, 11, .4)], [.02, -1, sheet(0, .75 * sec, 5200 * q, 11 + v)], [.16, -5, sheet(0, .8 * sec, 7600, 21 + v)], [.05, -9, bubbles(.8, int(34 * big), 4 + v, 260, 1500) * fade(.8, 5)], [.3, -12, fizz(sec - .3, 260, 7 + v)], *drops]], sec)
def _score(v):
    from orchestra import S
    S.seed(70 + v); L = .03
    ev = [dict(t=a - L, inst='violins_trem', pitch=p, dur=1.5 - a, vel=.28 + .05 * i, pan=-.4 + .1 * i, attack=.10, release=.05) for i, (a, p) in enumerate(((.34, 'B4'), (.66, 'E5'), (.98, 'G5'), (1.30, 'B5')))]
    ev += [(1.52 + .045 * j, 'timpani', 'E3', .1, .25 + .5 * j / 13, .1) for j in range(13)] + [dict(t=1.5, inst='contrabass', pitch='B2', dur=.6, vel=.6, pan=.1, attack=.3, release=.04)]
    ev += [(2.14, 'timpani', 'E2', .9, 1., 0), (2.14, 'bass_drum', None, None, 1., 0)]
    ev += [dict(t=2.40, inst=i, pitch=p, dur=.56, vel=vel, pan=pan, attack=.06, release=.16) for i, p, vel, pan in (('tuba', 'E2', 1., .1), ('tuba', 'F2', .8, -.1), ('trombone', 'E2', 1., .25), ('trombone', 'B2', .9, -.2), ('horn', 'E3', 1., -.3), ('horn', 'B3', .9, .3), ('cellos', 'E3', .9, .2), ('contrabass', 'E2', .8, 0))] + [(2.38, 'gong', None, None, .45, 0), (2.40, 'timpani', 'E2', .6, .9, 0)]
    ev += [dict(t=3.20 - .005, inst=i, pitch=p, dur=.5, vel=1., pan=pan, release=.3) for i, p, pan in (('horn', 'E3', -.2), ('horn', 'B3', -.1), ('trombone', 'E3', .2), ('tuba', 'E2', 0), ('cellos', 'E3', .3))] + [(3.20, 'gong', None, None, .6, 0), (3.20, 'timpani', 'E2', .9, 1., 0), (3.20, 'bass_drum', None, None, 1., 0)]
    ev += [dict(t=4.18, inst=i, pitch=p, dur=1.05, vel=.34, pan=pan, attack=.35, release=.45) for i, p, pan in (('violins', 'E5', -.4), ('violins', 'B5', -.2), ('cellos', 'E3', .3), ('cellos', 'G#3', .2))]
    x = S.room(S.render(ev, dur=6.2), size=.85, mix=.30)[:N(6.0)]; return x / (np.abs(x).max() + 1e-9)
def star(m, v, sec=1.3): return put([[0, 0, tine(m, sec, v)], [0, -7, chime([nn(m + 12), nn(m + 19)], sec * .8, 3.51, .8, .02)], [0, -12, steel(5200, 11500, 5, .16, 3 + v + m)]], sec)
@S('great_bear', 6.0, 'heavy', 3.20, 5, 2, 'seven glass notes, a pull, faces gather, a heavy landing in water, low brass and breath, nothing, a paw brings down the whole lake, notes climb home, a small star falls on a head', 'stars')
def f(v):
    if v not in _bank: _bank[v] = _score(v)
    w = va(v, .03); T7 = (.34, .50, .66, .82, .98, 1.14, 1.30); N7 = (76, 79, 83, 86, 88, 91, 95); g = G(4 + v); PULL, LAND, ROAR, B, UP, BO = 1.50, 2.14, 2.42, 3.20, 4.20, 5.20
    pings = [q for i, (a, m) in enumerate(zip(T7, N7)) for q in ([a, -3 + .3 * i, star(m, v + i), -.5 + .16 * i], [a - .05, -19, own('whip', v + i, 1.9, sec=.07), -.5 + .16 * i], [a + .02, -14, gloop(.06, 700 + 90 * i, 2100 + 160 * i, 30 + i + v), -.4 + .15 * i])]
    gather = [[1.56 + .56 * u ** .8, -15 + 5 * u, clack(v + i, 900 + 1500 * g.random()), g.uniform(-.5, .4)] for i, u in enumerate(np.linspace(0, 1, 20))]
    home = [[UP + .10 + .115 * i, -8 - .5 * i, star(m, v + 9 + i, 1.2), -.3 + .1 * i] for i, m in enumerate((76, 80, 83, 88, 92, 95, 100))]
    y = put([[a, gg, two(x), *p] for a, gg, x, *p in [[0, 1, _bank[v]], *pings, *gather,
      [PULL - .07, -5, own('whip', v, .8, sec=.2), -.3], [PULL, -4, blast(.4, 7600, 2600, 900, 400, .3, 6, 3 + v)], [PULL + .02, -8, air(.62, .55, [[0, 3600], [.35, 1500], [.62, 500]], 1.0, 4 + v)], [PULL + .02, -7, roar(.60, 3 + v, [[0, 240], [.6, 900]], [[0, 0], [.4, .6], [.55, 1], [.60, 0]])],
      [LAND, 0, bang(v, .85)], [LAND, 0, body(112 * w, 38, .07, .5, 14, .7)], [LAND, -1, splash(v, 1.0, .9)],
      [ROAR, -11, roar(.62, 8 + v, [[0, 260], [.12, 780 * w], [.4, 640], [.62, 320]], [[0, 0], [.07, 1], [.42, .8], [.62, 0]], .9)], [ROAR + .02, -14, steel(3800, 9800, 9, .5, 7 + v)],
      [2.90, -9, air(.20, .18, [[0, 400], [.2, 1200]], .9, 5 + v), -.3], [3.03, -3, own('whip', v + 1, .6, sec=.10), .2],
      [B, 3, bang(v + 1, 1.0)], [B, 1, body(140 * w, 34, .07, .8, 15, .8)], [B, 3, splash(v + 5, 1.9, 1.6), .25], [B, -4, blast(.9, 8200, 2400, 700, 180, .6, 11, 7 + v), .2], [B + .005, -7, steel(2600, 9800, 12, .5, 8 + v), .2], [B + .30, -6, splash(v + 9, 1.4, 1.1), .45], *[[B + .7 + .13 * i, -15 - i, gloop(.06, 560 + 120 * i, 1700 + 200 * i, 50 + i + v), g.uniform(-.2, .7)] for i in range(5)],
      *home, [UP + .1, -11, air(1.1, .5, [[0, 700], [1.1, 4200]], 1.1, 9 + v)], [UP, -12, debris(.7, 22, 5 + v, 2200, 8000)],
      [BO - .42, -9, st(chirp(2500, 900, .41) * np.linspace(.3, 1, N(.41)), 9, .5), .3], [BO, -1, clack(v + 3, 520), .35], [BO, -5, body(260 * w, 150, .02, .10, 9, .3), .35], [BO, -5, star(88, v + 3, .7), .35], [BO + .40, -9, star(91, v + 4, .5), .3], [BO + .62, -14, star(95, v + 5, .4), .25]]], 6.0)
    y = soft(out(y, 6.0, .9, .13, 5600, 200), .7); return hole(y, B - .06, B)
