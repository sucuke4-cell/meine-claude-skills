"""Cuts and lightning of different kinds, times fit VfxKit/Cuts.luau and Bolts.luau (0 s = start of the effect). Each kind has its own material, so each sounds different with closed eyes:
water = swish that turns into a wave | ink = dry brush, paper, then almost silence | prism = ice grows, glass breaks | sky = one hard thunder | arc = current that crawls | black = low growl, tearing, reversed air"""
from .base import *
P = lambda *i: [note(j) for j in i]          # P(0)=440 A, 1=C, 2=D, 3=E, 4=G, 5=A ...
def swish(v, s=1, f=5200, n=.22, at=.07, q=1.1): w = va(v); return air(n, at, [[0, f * .32 * w], [at * .8, f * 1.5 * w], [at, f * .75 * w], [n * .75, f * w], [n, f * .5]], q, 3 + v, wd=.4, d=7)      # pitch dips and comes back: a blade
wet = lambda sec, seed, f=1900, a=.05: st(sat(svf(pink(sec, seed) * np.clip(1 + flt(white(sec, seed + 7), 34, 'lp') / .03 * .5, .15, 2.2), cv([[0, f * 1.9], [.12, f], [sec, f * .32]], sec), .8, 'bp') * ad(sec, a, sec * .9), 6), 13, .6)
def brush(sec, seed, t0=2600): n = N(sec); br = np.clip(flt(white(sec, seed + 3), 170, 'lp') / .06 * .8 + .5, 0, 2.2); return st(sat(svf(white(sec, seed) * br, cv([[0, t0 * .7], [sec * .35, t0 * 1.7], [sec, t0]], sec), 1., 'bp') * cv([[0, .02], [sec * .22, 1], [sec * .6, .7], [sec, .002]], sec), 6), 8, .4)      # bristles that rattle over paper

@S('cut_water', 1.5, 'normal', .16, 4, 2, 'blade that becomes a wave: swish, heavy water, splash on stone, drops', 'kinds')
def f(v):
    w = va(v); y = put([[0, -2, swish(v, 1, 4300)], [.03, 0, wet(1.2, 4 + v, 1900 * w, .09)], [.06, -4, bed('water_flow', 1.35, 2.2, v=v) * cv([[0, 0], [.12, 1.4], [.5, .8], [1.35, 0]], 1.35)[:, None]], [.02, -9, air(.8, .13, [[0, 900], [.13, 3400], [.8, 1200]], .8, 9 + v)], [.17, 0, mat('water_burst', v, 1.9, cut=.012, sec=1.1)], [.17, -3, nb([[0, 3600 * w], [.07, 1300], [.5, 520]], .42, .7, 9, 2 + v, .004)], [.17, -13, body(180 * w, 66, .04, .2, 11)], [.26, -10, bubbles(1.1, 34, 3 + v, 420, 1700) * fade(1.1, 9)], [.36, -15, grains(1., np.sort(G(v + 4).random(20)) ** 1.4 * .9, lambda q: chirp(q.uniform(900, 1500), q.uniform(2200, 3600), .03, .3), 6 + v) * fade(1., 12)]], 1.5)
    return out(y, 1.5, .7, .1, 8000)

@S('cut_ink', 1.6, 'normal', .1, 4, 2, 'brush stroke as a cut: thin blade, dry bristles over paper, wet slap, then room to breathe', 'kinds')
def f(v):
    w = va(v); y = put([[0, -1, swish(v, 1, 7600, .17, .05, 1.5)], [.03, 0, brush(.36, 5 + v, 2700 * w)], [.05, -2, brush(.62, 15 + v, 1700 * w)], [.13, -2, nb([[0, 2300 * w], [.05, 760], [.2, 420]], .2, .8, 12, 7 + v, .002)], [.13, -9, body(170 * w, 62, .04, .22, 12, .5)], [.125, -9, tick(v, 2600, 3)], [.2, -15, grains(.6, np.sort(G(v + 2).random(9)) * .5, lambda q: svf(white(.04, int(q.integers(1e6))), q.uniform(500, 1300), 3, 'bp') * ad(.04, .001, .03), 4 + v)],      # blots land
      [.13, -9, st(modal(1.3, np.array([196., 294, 392.5, 589]), [1.2, 1., .8, .5], [1, .7, .5, .25]) * ad(1.3, .02, 1.2), 13, .5)]], 1.6)      # a far string, one tone, like a plucked koto under it
    return out(y, 1.6, 1.4, .15, 5200, 260)

@S('cut_prism', 1.8, 'normal', .62, 4, 2, 'crystals run along the cut, a held breath, all break one after the other', 'kinds')
def f(v):
    g = G(v + 11); w = va(v, .04); P5 = P(5, 8, 10, 12, 15, 17, 20)
    y = put([[0, -4, swish(v, 1, 8200, .16, .04, 1.6)]] + [[.03 + .17 * i / 8, -7 + .4 * i, crack(v * 9 + i, 2600 + 330 * i, 18, 12), .5 * (-1) ** i] for i in range(9)] + [[.035 + .17 * i / 6, -10, st(modal(.7, f * w * np.array([1, 2.76, 5.4]), [.6, .3, .12], [1, .5, .3]), 7, .5), (i - 3) * .15] for i, f in enumerate(P5)]
      + [[.24, -20, twinkle(.36, 10, 14, 20, 3 + v)]] + [[.62, 0, mat('glass_break', v, 2.6, 'weight', cut=.014, sec=1.)], [.62, -3, tick(v, 5200, 4)], [.62, -4, body(290 * w, 96, .025, .16, 13)], [.62, -4, steel(2200, 11000, 22, .5, 3 + v)], [.665, -4, mat('ice_break', v, 2.4, 'weight', cut=.014, sec=.9), -.25], [.70, -6, crack(v + 3, 3300, 28, 13), .3], [.74, -11, grains(.95, np.sort(g.random(34)) ** 1.6 * .8, lambda q: modal(.16, q.uniform(2600, 9800, 2), [.13, .08], [1, .6], int(q.integers(999))), 3 + v) * fade(.95, 16)]], 1.8)
    return out(y, 1.8, 1.3, .14, 11500, 700)

@S('bolt_sky', 3., 'heavy', .42, 5, 2, 'warning buzz, one hard strike, stones, thunder rolls away', 'kinds')
def f(v):
    T = .42; w = va(v, .04); pre = zapp(T - .03, 3 + v, 1400, 6200, 92, .5) * cv([[0, .05], [T - .03, 1]], T - .03)[:, None]
    y = put([[0, -11, pre], [0, -12, st(suck(T - .04, 200, 4200, 3 + v, 2, 300), 9, .5)], [T, 0, tick(v, 3000, 6)], [T, 0, crack(v, 1500 * w, 60, 16)], [T, 1, blast(1.3, 14000, 4600, 950, 200, 1., 14, 4 + v, w)], [T, -2, mat('thunder_strike', v, 1.9, cut=.011, sec=2.3)], [T, -4, body(170 * w, 44, .06, .6, 15, .8)], [T + .08, -4, crack(v + 5, 1050, 40, 14), .4], [T + .17, -5, crack(v + 7, 1350, 34, 14), -.4], [T, -1, zapp(.4, 9 + v, 1500, 8200, 104, .3, .3)],
      [T + .15, -13, debris(1.5, 46, 5 + v, 700, 3600)], [T + .06, -2, roll(2.4, 4 + v, 420, 12, 2.4, .1)]], 3.)
    y = out(y, 3., 1.8, .15, 3600, 150); return hole(y, T - .035, T)

@S('bolt_arc', 1.9, 'normal', .1, 4, 2, 'current jumps from post to post, crawls, spits, breaks off', 'kinds')
def f(v):
    w = va(v, .05); L = 1.4; hum = st(sat(svf(saw(61. * 2, L) + saw(61.4 * 2, L, .3), 700 + 420 * np.sign(np.sin(T * 27 * np.arange(N(L)) / R)), 2) * cv([[0, 0], [.03, 1], [L - .05, .8], [L, 0]], L), 10), 9, .4)
    y = put([[.1, -17, hum], [.1, -5, bed('electric_loop', 1.35, 2.4, v=v)], [.1, 0, zapp(1.35, 5 + v, 1700, 9500, 122 * w, .55) * cv([[0, 1.2], [.4, .8], [1.3, .7], [1.35, 0]], 1.35)[:, None]]] + [[.1 + .13 * i, -1.5 * i, crack(v * 5 + i, (3300 + 500 * i) * w, 26, 14), (-.4, 0, .4)[i]] for i in range(3)] + [[.1 + .13 * i, -3, tick(v + i, 4200, 4), (-.4, 0, .4)[i]] for i in range(3)]
      + [[.5 + .11 * i + a, -8, crack(v * 7 + i + 20 + int(a * 9), 4100 - 300 * i, 15, 13), (-.5, -.1, .2, .5)[i]] for i in range(4) for a in (0, .4)] + [[.1, -8, grains(1.4, np.sort(G(v + 4).random(38)) * 1.33, lambda q: chirp(8200, 1100, .012, .4), 3 + v)], [.1, -9, body(230 * w, 88, .02, .12, 13, .2)], [1.45, -4, tick(v + 4, 3600, 4)], [1.45, -8, st(chirp(2600, 240, .16, 1.1))]], 1.9)
    return out(y, 1.9, .7, .12, 8000, 300)

@S('bolt_black', 2.4, 'heavy', .42, 5, 2, 'the floor growls and tears, thorns shoot up, air runs backwards, ash', 'kinds')
def f(v):
    T = .42; w = va(v, .05)
    y = put([[0, -5, growl(T, [[0, 52], [T, 92]], 3 + v, 31) * cv([[0, .1], [T - .02, 1], [T, 0]], T)[:, None]], [.05, -9, grains(T - .06, np.sort(G(v).random(16)) * (T - .1), lambda q: svf(white(.05, int(q.integers(1e6))), q.uniform(500, 2100), 3, 'bp') * ad(.05, .0006, .04), 5 + v)],
      [T, -1, tick(v, 2300, 5)], [T, 0, blast(1.1, 5200, 1900, 560, 170, .8, 15, 6 + v, w)], [T, -1, st(sat(svf(ssaw(cv([[0, 190 * w], [.1, 82], [1.2, 55]], 1.2), n=5, cents=34), cv([[0, 3600], [.12, 1100], [1.2, 260]], 1.2), 2.2) * ad(1.2, .001, 1.), 12), 11, .5)], [T, -3, body(140 * w, 40, .07, .7, 15, .8)]]
      + [[T + .028 * i, -3 - .8 * i, nb([[0, 1300 + 420 * i], [.05, 3600 + 300 * i], [.16, 900]], .15, 1.5, 13, 5 + v * 9 + i), (-.5, .4, -.2, .5, 0, -.4)[i]] for i in range(6)] + [[T + .3, -8, st(suck(.42, 260, 2600, 7 + v, 1.6, 240), 11, .6)], [T + .72, -9, nb([[0, 1900], [.2, 500]], .22, 1., 11, 31 + v, .004)], [T + .1, -8, zapp(.7, 13 + v, 700, 3000, 74, .5, .6)], [T + .1, -5, roll(1.8, 5 + v, 360, 15, 1.7, .08)], [T + .5, -19, debris(1.2, 30, 8 + v, 1200, 4600)]], 2.4)
    y = out(y, 2.4, 1.5, .15, 2800, 130); return hole(y, T - .03, T)
