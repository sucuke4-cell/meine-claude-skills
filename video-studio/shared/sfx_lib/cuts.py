"""Three sword arts, times fit VfxKit/Cuts.luau (0 s = start of the effect).
water = the blade never stops: one long swish with water in it that dips and climbs with the sword, the strike, a wave that rolls away with somebody in it, foam drains, drops
ink = a breath, steel leaves the wood, three strokes of a dry brush left to right, then winter: nothing but drops on snow. The blade slides home, one click, and everything tears at once
prism = a leap, stone breaks, glass notes run up a scale to the target and shut. A key turns, one clear tone swells, a breath of nothing, all of it breaks, colours ring on"""
from .base import *
from .kinds import P, swish, brush, wet
from .arts import puff
from .wonders import creak, gloop, TAU
from .marvels import fizz, roar
def rip(sec, seed, f=1500, w=1.):      # thick paper torn in one pull: fibres give way one after the other, faster and faster
    n = N(sec); g = G(seed); t = np.sort(g.random(int(260 * sec))) ** .75 * sec; x = np.zeros(n); i = np.minimum((t * R).astype(int), n - 1); np.add.at(x, i, g.uniform(.4, 1, len(i)) * g.choice([-1, 1], len(i))); x = 6 * x + .30 * white(sec, seed + 1) * np.clip(1 + flt(white(sec, seed + 2), 90, 'lp') / .04 * .6, 0, 2.4)
    return st(sat(svf(x, cv([[0, f * w], [sec * .8, f * 2.6 * w], [sec, f * 2 * w]], sec), .8, 'bp') * cv([[0, 0], [.004, .9], [sec * .8, 1], [sec, 0]], sec), 9), 9, .5)
def slide(sec, seed, f0, f1, e): return st(sat(svf(white(sec, seed) * (.7 + .3 * np.clip(flt(white(sec, seed + 3), 130, 'lp') / .05, -1, 2)), cv([[0, f0], [sec, f1]], sec), 5, 'bp') * cv(e, sec), 6) + .22 * modal(sec, np.array([2310., 3870, 5480]), [.5, .35, .2], [1, .6, .4])[:N(sec)] * cv(e, sec), 6, .3)      # steel along lacquered wood

@S('cut_water', 3.8, 'heavy', .80, 5, 2, 'one long swish with water in it that follows the sword, the strike, a wave rolls away with somebody in it, foam drains, drops from the blade', 'cuts')
def f(v):
    w = va(v, .05); g = G(v + 61); H = .80
    way = [[0, 700], [.10, 2400 * w], [.26, 1500], [.42, 3300 * w], [.58, 1900], [.72, 2700], [.80, 4600 * w], [.86, 1200]]; e = [[0, 0], [.10, .55], [.26, .30], [.42, .62], [.58, .26], [.70, .5], [.785, 1], [.86, 0]]      # loud where the blade is fast
    y = put([[0, -6, st(sat(svf(white(.86, 3 + v), cv(way, .86), 1.2, 'bp') * cv(e, .86), 7), 8, .4), 0], [0, 1, bed('water_flow', .95, 2.4, v=v) * cv([[0, 0], [.10, .8], [.26, .5], [.42, 1], [.60, .6], [.80, 1.1], [.95, 0]], .95)[:, None]], [.02, -9, st(sat(svf(pink(.9, 7 + v) * np.clip(1 + flt(white(.9, 9 + v), 34, 'lp') / .03 * .5, .15, 2.2), cv([[0, 500], [.42, 1500 * w], [.9, 800]], .9), .8, 'bp') * cv(e + [[.9, 0]], .9), 6), 13, .6)], [.05, -14, bubbles(.7, 26, 3 + v, 420, 1500)], [0, -8, mat('step_leaves', v, 1.6, sec=.3)], [.66, -7, mat('step_leaves', v + 1, 1.6, sec=.3)],
             [H, -6, tick(v, 2400, 4)], [H, -5, body(150 * w, 46, .05, .3, 11, .6)], [H, 6, mat('water_burst', v, 2.2, cut=.012, sec=1.2)], [H, 5, mat('impact_water', v + 1, 1.9, cut=.008, sec=.6)], [H + .03, 3, mat('water_in', v, 2.), .2], [H, -7, mat('punch_heavy', v, 1.6, cut=.008, sec=.4)],
             [H + .02, -1, bed('waterfall', 1.5, 2., v=v) * cv([[0, 0], [.10, 1.2], [.7, .7], [1.5, 0]], 1.5)[:, None], .2], [H + .10, 0, mat('water_burst', v + 1, 1.8, cut=.012, sec=1.3), .4], [H + .30, -1, mat('swim', v, 2.), .4], [H + .34, -2, mat('impact_water', v, 1.8, cut=.008, sec=.5), .5], [1.62, -4, mat('body_fall', v, 1.7, sec=.5), .5], [1.62, 2, mat('impact_water', v + 1, 1.9, cut=.008, sec=.6), .5], [1.64, -9, body(120 * w, 48, .04, .2, 11, .4), .4],
             [1.2, -7, st(sat(svf(white(2.2, 19 + v), cv([[0, 4600], [2.2, 2300]], 2.2), .6, 'bp') * cv([[0, 0], [.2, 1], [1., .35], [2.2, 0]], 2.2), 5), 19, .95)], [1.3, -9, fizz(1.9, 260, 21 + v, late=1.35) * cv([[0, 1], [1., .5], [1.9, 0]], 1.9)[:, None]]]
      + [[1.10 + .21 * i + .30, -12 - .8 * i, gloop(.05, g.uniform(620, 980), g.uniform(1500, 2400), 30 + i), -.5] for i in range(1, 8)] + [[2.2, -14, mat('step_water', v, 1.6, sec=.4), .5]], 3.8)
    return hole(out(y, 3.8, .9, .10, 8200, 120), .770, .794)

@S('cut_ink', 4.2, 'normal', 1.96, 4, 2, 'a breath, steel leaves the wood, three strokes of a dry brush, winter silence with drops of ink on snow, the blade slides home, one click and everything tears', 'cuts', ['late'])
def f(v):
    w = va(v, .04); g = G(v + 71); C = 1.96; still = cv([[0, .3], [.32, .3], [.40, 0], [.9, .6], [1.9, .8], [1.93, 0], [2.3, 0], [3., .8], [4.2, 0]], 4.2)
    y = put([[0, -23, bed('wind_cold', 4.2, 1.6, v=v) * still[:, None]], [.02, -11, air(.30, .24, [[0, 600], [.24, 1700 * w], [.30, 900]], 1.5, 3 + v)], [.20, -6, tick(v + 2, 3400, 2), -.3], [.202, -13, st(modal(.2, np.array([1900., 3120, 5230]) * w, [.09, .06, .03], [1, .6, .4]), 5, .3), -.3],
             [.335, -3, slide(.075, 5 + v, 2600, 6800 * w, [[0, .2], [.06, 1], [.075, 0]]), -.3], [.345, 0, air(.22, .05, [[0, 1100], [.05, 5400 * w], [.22, 1500]], .9, 7 + v), .1], [.36, -4, mat('step_snow', v, 1.8, cut=.01, sec=.35), .2], [.36, -7, body(140 * w, 60, .03, .14, 11, .4)], [.40, -12, st(modal(1.3, np.array([2093., 3136, 4699, 6270]) * w, [1.1, .8, .5, .3], [1, .6, .4, .25]), 9, .5), .3]]
      + [[t, a, z, p] for t, a, z, p in ((.44, 0, brush(.20, 5 + v, 2500 * w), -.5), (.51, 0, brush(.20, 15 + v, 3000 * w), .5), (.58, 0, brush(.26, 25 + v, 1900 * w), 0))] + [[t + .03, -5, nb([[0, 1900 * w], [.05, 700], [.12, 420]], .08, .8, 11, 7 + i, .002), p] for i, (t, p) in enumerate(((.44, -.5), (.51, .5), (.58, 0)))]
      + [[.95 + .22 * i + .12, -8 - i, nb([[0, 1500 * f_], [.02, 620 * f_], [.07, 420]], .035, 1.4, 9, 40 + i, .0008), .2] for i, f_ in enumerate((1., 1.2, .9, 1.1))]
      + [[1.03, -4, swish(v, 1, 5200, .12, .05, 1.4), .4], [1.165, -5, wet(.16, 9 + v, 2100, .004), .6]] + [[1.17 + .022 * i, -9 - i, nb([[0, 2100], [.02, 900], [.06, 600]], .03, 1.4, 9, 50 + i, .0008), .6] for i in range(4)]
      + [[1.50, -10, slide(.42, 11 + v, 4800, 2500 * w, [[0, 0], [.05, .5], [.30, .35], [.38, .7], [.42, 0]]), .3]]
      + [[C, 5, tick(v, 3300, 3), .2], [C, 3, tick(v + 1, 1500, 4), .2], [C, 0, st(modal(.5, np.array([1480., 2630, 4120, 6900]) * w, [.16, .11, .07, .04], [1, .8, .6, .4]) * ad(.5, .0004, .3), 5, .3), .2], [C, -15, st(modal(1.9, np.array([196., 294, 392.5, 589]) * 1.5, [1.6, 1.2, .9, .6], [1, .7, .5, .25]) * ad(1.9, .002, 1.7), 13, .5)]]      # one plucked string under the click
      + [[C + .055 + .045 * i, 3 - i, rip(.34, 60 + 7 * i + v, (1500, 1900, 1250)[i], w), (-.5, .5, 0)[i]] for i in range(3)] + [[C + .055, 0, body(125 * w, 42, .05, .4, 12, .7)], [C + .055, -4, blast(.7, 6200, 1900, 640, 170, .4, 10, 9 + v, w)], [C + .06, -2, wet(.5, 13 + v, 2300, .004)], [C + .07, -8, air(1.1, .10, [[0, 900], [.10, 2600], [1.1, 500]], .7, 21 + v)]]
      + [[C + .20 + .035 * i, -8 - .5 * i, nb([[0, 1600 * f_], [.02, 700 * f_], [.08, 420]], .04, 1.3, 9, 70 + i, .0008), g.uniform(-.7, .7)] for i, f_ in enumerate((1., .8, 1.2, .9, 1.1, .85, 1.))]
      + [[2.52, -7, mat('step_snow', v + 1, 1.6, cut=.01, sec=.35), -.2], [2.52, -9, mat('body_fall', v + 1, 1.2, sec=.4), -.2], [2.98, -5, mat('step_snow', v + 2, 1.7, cut=.01, sec=.4), -.2], [2.98, -5, body(118 * w, 56, .03, .16, 11, .4)], [2.985, -8, nb([[0, 900], [.05, 420]], .05, 1.2, 9, 81, .001)]], 4.2)
    return hole(out(y, 4.2, 1.5, .13, 6200, 240), 1.925, 1.955)

@S('cut_prism', 4.2, 'heavy', 2.06, 5, 2, 'a leap, the floor breaks, glass notes run up to the target and shut around it, a key turns, one tone swells, a breath of nothing, everything breaks and the colours ring on', 'cuts', ['late'])
def f(v):
    g = G(v + 81); w = va(v, .04); B, C, T, X = .66, 1.04, 1.82, 2.06; run = P(3, 5, 8, 10, 12, 15, 17, 20, 22, 24, 27, 29, 32)
    glass = lambda f, t60, seed: st(modal(t60 * 1.2, f * np.array([1, 2.32, 4.25, 6.63]), [t60, t60 * .5, t60 * .3, t60 * .15], [1, .55, .35, .2]) + .10 * modal(t60 * 1.2, np.array([f * 1.004]), [t60 * .9], [1]), 7, .5)
    y = put([[.02, -6, mat('step_gravel', v, 1.6, sec=.3), -.3], [.05, -7, air(.45, .25, [[0, 500], [.25, 1500 * w], [.45, 900]], 1., 3 + v)], [.18, -15, twinkle(.36, 12, 14, 24, 5 + v)], [.44, -1, swish(v, 1, 6400, .24, .17, 1.2)], [.52, -9, chime(P(20, 24, 27), .5, 2.3, .8, .012)],
             [B, 1, tick(v, 2700, 4)], [B, 0, body(165 * w, 44, .05, .35, 14, .7)], [B, 1, mat('stone_break', v, 1.8, cut=.01, sec=.8)], [B, -2, mat('impact_stone', v, 1.8, cut=.01, sec=.5)], [B, -3, steel(1800, 9000, 18, .5, 3 + v)]]
      + [[B + .03 + .27 * (i + .6) / 13, -5 + .15 * i, crack(v * 13 + i, 2100 + 260 * i, 18, 11), .5 * (-1) ** i] for i in range(13)] + [[B + .03 + .27 * (i + .6) / 13, -9, glass(run[i] * w, .55, i), (i - 6) * .1] for i in range(13)]
      + [[C, 0, mat('ice_break', v, 2.2, cut=.014, sec=.5), .2], [C, -4, crack(v + 3, 1700, 30, 13), .3], [C, -5, body(210 * w, 90, .025, .14, 12, .4)], [C, -8, glass(P(8)[0] * w, .9, 1)], [C, -9, glass(P(15)[0] * w, .9, 2)]]
      + [[t, -15, creak(.12, [[0, 60], [.12, 150]], 30 + i, 2.6, 2.4), p] for i, (t, p) in enumerate(((1.26, .3), (1.47, -.2), (1.63, .4)))]
      + [[T - .02, 0, tick(v + 1, 1900, 4), -.4], [T - .02, -3, st(modal(.4, np.array([820., 1610, 2870, 4300]) * w, [.18, .12, .08, .05], [1, .8, .6, .4]), 6, .4), -.4], [T, -3, st(sat(sum(np.sin(TAU * f * np.arange(N(.215)) / R) * a for f, a in zip(P(8, 15, 20, 24, 27), (1, .8, .7, .5, .4))) * cv([[0, 0], [.17, 1], [.215, .9]], .215), 6), 10, .6)], [T, -6, air(.215, .21, [[0, 1500], [.21, 7200], [.215, 7000]], 1.2, 13 + v)]]
      + [[X, 1, tick(v, 4600, 4)], [X, 5, mat('glass_break', v, 2.6, cut=.014, sec=1.4)], [X, -1, body(230 * w, 62, .035, .28, 13, .5)], [X, -4, blast(.9, 11000, 4200, 1300, 300, .5, 12, 7 + v, w)], [X + .035, 3, mat('glass_break', v + 1, 2.4, cut=.014, sec=1.3), -.3], [X + .05, 0, mat('ice_break', v + 1, 2.4, cut=.014, sec=.9), .3], [X + .09, -3, crack(v + 5, 3300, 34, 13), .3]]
      + [[X + .02 + .038 * i, -7 - .3 * i, glass(f, 1.7 - .1 * i, 9 + i), (i - 3) * .22] for i, f in enumerate(P(8, 12, 15, 17, 20, 24, 27))]      # seven colours, seven notes: a chord that opens from low to high
      + [[X + .15 + 1.1 * q, -11 - 8 * q, glass(g.uniform(1700, 5200), .28, int(q * 99)), g.uniform(-.8, .8)] for q in np.sort(g.random(30)) ** 1.25] + [[X + .3, -15, twinkle(1.4, 24, 16, 28, 7 + v, .16, 1.5)], [2.86, -2, mat('body_fall', v, 1.7, sec=.5), .5], [2.87, -8, mat('step_gravel', v + 1, 1.5, sec=.4), .5]], 4.2)
    return hole(out(y, 4.2, 1.6, .15, 11000, 200), 2.026, 2.054)
