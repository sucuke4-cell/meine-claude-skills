"""Bow, energy blaster, toy guns, launcher, what a shot hits: 23 sounds"""
from .base import *
@S('bow_draw', 1., 'quiet', 0, 3)
def f(v): s = .75; w = va(v); cr = svf(white(s, 3 + v), w * cv([[0, 900], [s, 2600]], s), 4, 'bp') * (np.sin(T * np.cumsum(cv([[0, 28], [s, 90]], s)) / R) > .55) * cv([[0, .15], [s - .1, 1], [s, .02]], s); return out(put([[0, 0, mat('bow_draw', v, 2.6)], [0, -9, grains(s, np.sort(np.r_[.001, .012, G(v + 3).random(46) ** .8 * (s - .05)]), lambda q: svf(white(.02, int(q.integers(1e6))), q.uniform(1400, 3600), 7, 'bp') * ad(.02, .0004, .014), v) * cv([[0, .5], [.1, .35], [s - .1, 1], [s, .02]], s)[:, None]]], .82) * cv([[0, 1], [.66, 1], [.82, 0]], .82)[:, None], 1., .2, .05)
@S('bow_shot', .8, 'normal', .02, 4)
def f(v):
    w = va(v); y = put([[.012, -3, tick(v, 4200, 3)], [.012, -5, st(sat(modal(.35, np.array([148, 297, 446, 601, 905]) * w, [.22, .16, .1, .08, .05], [1, .8, .6, .4, .3], v), 8))], [.012, -2, crack(v, 2100 * w, 18, 12)], [.015, 0, air(.55, .035, [[0, 2600], [.035, 8200 * w], [.55, 1500]], 1.3, 4 + v, d=7)], [0, -3, mat('bow_shot', v, 2.4)]], .8); return out(y, .8, .4, .09)
@S('arrow_hit', .7, 'normal', 0, 4, 4)
def f(v):
    w = va(v); t = np.arange(N(.45)) / R; y = put([[0, -2, tick(v, 4800, 3)], [0, 0, crack(v, 2600 * w, 22, 13)], [0, -1, mat('arrow_hit', v, 2.4, 'air twang', cut=.011)], [0, -7, body(260 * w, 120, .015, .08, 13, .15)], [.012, -18, st(sat((sine(np.full(N(.45), 196. * w)) + .6 * sine(np.full(N(.45), 531. * w))) * (.5 + .5 * np.cos(T * 34 * t)) * ad(.45, .002, .24), 7))]], .7); return gate(y, .35, .12, .35, 6500)
@S('blaster_shot', .7, 'normal', 0, 4)
def f(v):
    w = va(v, .12); s = .3; y = put([[0, -1, tick(v, 4600, 4)], [0, -1, crack(v, 3200 * w, 22, 14)], [0, 0, nb([[0, 9800 * w], [.05, 3600], [s, 900]], .24, 1.6, 12, 3 + v)], [0, -8, st(sat(fm(w * cv([[0, 3600], [.05, 1100], [s, 260]], s), .5, cv([[0, 4], [s, .6]], s)) * ad(s, .0005, .22), 8))], [0, -6, body(260 * w, 82, .02, .13, 15)], [0, -4, mat('blaster_shot', v, 2.4, 'glide', cut=.009)], [.01, -11, zapp(.25, 3 + v * 5, 2200, 9500, 180, .4, .2)]], .7); return out(gate(echo(y, .09, 3, .22, (900, 8000)), .4, .13, .35, 7000), .7, .5, .06)
@S('blaster_big', 1.5, 'heavy', 0, 5, 3)
def f(v):
    w = va(v, .06); s = .8; y = put([[0, 0, tick(v, 3600, 5)], [0, 0, blast(.9, 12500, 4600, 1000, 260, .65, 15, 3 + v, w)], [0, -3, st(sat(fm(w * cv([[0, 4200], [.06, 900], [s, 90]], s), .5, cv([[0, 5], [s, 1]], s)) * ad(s, .0005, .55), 9))], [0, -5, body(280 * w, 56, .045, .35, 17)], [0, -9, sub(112, 38, .6)], [0, -5, mat('blaster_big', v, 2.3, 'glide', cut=.011)], [.01, -8, zapp(.6, 3 + v * 5, 1500, 8500, 90, .35, .5)]], 1.5); return out(gate(echo(y, .14, 3, .25, (500, 6000)), .5, .16, .3, 5000), 1.5, 1.1, .12, 6000, 300)
@S('blaster_empty', .3, 'ui', 0, 3)
def f(v): return put([[0, -2, tick(v, 4200, 3)], [0, 0, mat('blaster_empty', v, 2.6, cut=.003)], [0, -5, steel(1800, 7000, 6, .06, 3 + v)], [.045, -6, crack(v, 3000, 8, 9)], [.01, -25, st(chirp(620, 260, .07, .8))]], .3)
@S('reload', 1.3, 'light', .8, 3, 3)
def f(v): y = put([[0, 0, mat('reload', v, 2.6, 'ready')], [.05, -8, tick(v, 4200, 3)], [.5, -7, tick(v + 1, 3600, 3)], [.5, -9, body(210, 120, .015, .06, 10, .12)], [.8, -2, tick(v + 2, 4600, 4)], [.8, -5, steel(1500, 7800, 9, .16, 4 + v)], [.8, -6, body(260, 130, .012, .07, 12, .12)], [.82, -16, chime(P2(8, 10), .45, 2.76, 1.1, .045)]], 1.3); return out(y, 1.3, .3, .07)
P2 = lambda *i: [note(j) for j in i]
@S('shot_light', .9, 'normal', 0, 5, 4)
def f(v): w = va(v); y = put([[0, 0, tick(v, 3800, 4)], [0, 0, crack(v, 2700 * w, 40, 16)], [0, -2, nb([[0, 9000], [.05, 2600], [.3, 800]], .24, .8, 12, 3 + v)], [0, -6, body(280 * w, 84, .02, .13, 16)], [0, -2, mat('shot_light', v, 2.3, 'room', cut=.009)], [0, -8, mat('shot_light', v, 1.8, 'crack punch mech', sec=.8)]], .9); return out(gate(y, .5, .12, .4, 5500), .9, .8, .1, 4500)
@S('shot_heavy', 1.6, 'heavy', 0, 6, 3)
def f(v): w = va(v); y = put([[0, 0, tick(v, 3300, 5)], [0, 0, blast(.8, 13000, 4200, 900, 220, .5, 16, 3 + v, w)], [0, 0, crack(v, 2200 * w, 60, 16)], [0, -5, body(250 * w, 58, .035, .3, 18)], [0, -9, sub(112, 38, .5)], [0, -3, mat('shot_heavy', v, 2.2, 'weight', cut=.011, sec=1.2)], [.06, -9, roll(1.1, 3 + v, 700)]], 1.6); return out(gate(y, .5, .16, .4, 5000), 1.6, 1.2, .13, 4000)
@S('shot_far', 2.2, 'normal', 0, 5, 3)
def f(v): w = va(v); y = put([[0, -1, tick(v, 3600, 4)], [0, 0, crack(v, 2600 * w, 50, 16)], [0, -2, mat('shot_far', v, 2.2, 'weight echo', cut=.011)], [0, -9, body(230 * w, 74, .03, .2, 15)], [.02, -7, nb([[0, 3200], [1.4, 420]], 1.2, .7, 10, 5 + v, .01, pink)]], 2.2); return out(echo(y, .26, 4, .36, (400, 3600)), 2.2, 2., .18, 3200)
@S('shot_soft', .55, 'light', 0, 4, 4)
def f(v): w = va(v); return out(put([[0, -7, tick(v, 3200, 3)], [0, 0, nb([[0, 5200 * w], [.04, 2100], [.2, 900]], .13, .9, 10, 3 + v, .001)], [0, -8, body(230 * w, 110, .015, .08, 12, .15)], [0, -1, mat('shot_soft', v, 2.4, cut=.009)], [.04, -9, steel(2400, 8000, 6, .07, v)]], .55), .55, .25, .06)
@S('rocket_fire', 2.4, 'heavy', 0, 5, 2)
def f(v):
    w = va(v); s = 2.1; y = put([[0, -2, tick(v, 3300, 5)], [0, 0, blast(.7, 12000, 4200, 1000, 260, .45, 14, 4 + v)], [0, -6, body(250 * w, 62, .04, .3, 16)], [.02, -1, nb([[0, 3200], [.12, 7600 * w], [.9, 2600], [s, 700]], 1.8, .9, 10, 3 + v, .03)], [.02, -4, fire(s, 5 + v, 1.7, .03)], [.02, -9, st(sat(svf(saw(w * cv([[0, 150], [.2, 235], [s, 92]], s)) + white(s, 9), 700, 2), 10) * ad(s, .03, 1.7))], [0, -4, mat('rocket_fire', v, 2.2, 'weight', cut=.011, sec=1.8)]], 2.4); return out(y, 2.4, 1.1, .11, 5500, 250)
@S('rocket_loop', 3, 'quiet', 0, 4)
def f(v): return loopable(lambda s: put([[0, 0, bed('rocket_loop', s, 1.6)], [0, -10, st(sat(svf(white(s, 3), 2400, .8, 'bp'), 6), 11, .6)], [0, -6, st(sat(svf(saw(118., s) + saw(119., s, .4) + white(s, 5), 760, 2.2), 10) * (.8 + .2 * np.sin(T * 22 * np.arange(N(s)) / R)), 9, .4)], [0, 0, fire(s, 4)]], s), 3., .5)
@S('bolt_whizz', .8, 'light', .12, 4, 4)
def f(v):
    w = va(v, .12); s = .5; m = (-1) ** v; z = sat(svf(white(s, 3 + v), w * cv([[0, 7800], [.1, 6800], [.17, 3600], [s, 2300]], s), 2.6, 'bp') * cv([[0, .02], [.12, 1], [.25, .25], [s, .004]], s), 7); q = m * np.interp(np.arange(N(s)) / R, [0, .12, .3], [-.85, 0, .85]); tn = fm(w * cv([[0, 1900], [.1, 1780], [.16, 1050], [s, 900]], s), 2.76, .9) * cv([[0, .02], [.12, 1], [s, .003]], s); f = lambda x: np.stack([x * (1 - np.maximum(q, 0)), x * (1 + np.minimum(q, 0))], 1)      # passes: pitch falls as it goes by
    return out(put([[0, 0, f(z)], [0, -13, f(tn)], [0, -3, mat('bolt_whizz', v, 2.4)]], .8), .8, .4, .08)
def impact(name, sec, lv, extra, drop='', lp=6500, k=2.4, tk=(4000, 3), cr=(2400, 18)): S(name, sec, lv, 0, 4)(lambda v: gate(put([[0, -2, tick(v, *tk)], [0, -2, crack(v, cr[0] * va(v), cr[1], 13)], [0, 0, mat(name, v, k, drop, cut=.009)]] + extra(v), sec), .35, .11, .35, lp))
impact('impact_wood', .6, 'light', lambda v: [[0, -13, steel(240, 1300, 6, .11, 3 + v)], [.03, -10, debris(.35, 9, v, 1500, 5000)]])
impact('impact_metal', 1., 'light', lambda v: [[0, -2, steel(1900, 9800, 16, .6, 5 + v)], [0, -11, st(chirp(5200 * va(v), 2900, .35, 1.2, 1.41, .6))]], lp=9000, tk=(5200, 4))      # ricochet: the ping slides down
impact('impact_stone', .7, 'light', lambda v: [[0, -9, body(260 * va(v), 110, .015, .08, 12, .15)], [.02, -6, debris(.5, 22, v, 1300, 6500)]], cr=(2000, 26))
impact('impact_sand', .7, 'light', lambda v: [[0, -9, body(190 * va(v), 84, .02, .1, 12, .2)], [0, -4, nb([[0, 5200], [.4, 1500]], .35, .7, 6, 4 + v, .003)]], tk=(2600, 3), cr=(1300, 22))
impact('impact_glass', .9, 'light', lambda v: [[0, -3, steel(2800, 13500, 18, .35, 5 + v)], [.03, -9, grains(.7, np.sort(G(v).random(18)) ** 1.7 * .6, lambda q: modal(.15, q.uniform(3500, 12500, 2), [.12, .08], [1, .6], int(q.integers(999))), 3 + v) * fade(.7, 40)]], lp=11000, k=2.6, tk=(6500, 3), cr=(4200, 14))
S('impact_water', .9, 'light', 0, 3, 4)(lambda v: out(put([[0, -9, tick(v, 3000, 3)], [0, 0, mat('impact_water', v, 1.7, cut=.008)], [0, -8, body(320 * va(v), 120, .02, .08, 9, .15)], [.02, -8, bubbles(.5, 9, 3 + v, 400, 1900) * fade(.5, 14)], [0, -8, nb([[0, 7200], [.25, 3600]], .2, .8, 6, 5 + v, .003)]], .9), .9, .4, .08))
@S('shell_drop', .8, 'ui', 0, 2, 4)
def f(v): r = lambda s, k: steel(3600, 12500, 8, .3 * k, s, np.array([4300, 6900]) * va(v, .1)); return out(put([[t, g, r(5 + v, k)] for t, g, k in ((0, 0, 1), (.17, -5, .8), (.27, -9, .6), (.33, -13, .5))] + [[t, g - 6, tick(v, 6000, 2)] for t, g in ((0, 0), (.17, -5), (.27, -9))] + [[0, -5, mat('shell_drop', v, 2.4, cut=.007)]], .8), .8, .4, .08, 10000, 900)
