"""Fight: 31 sounds. Tick first, loud for under .1 s, quiet tail."""
from .base import *
def same(new, old, **k): r = dict(A.REC[old]); o = OLD[new]; r.update(name=new, group=o['group'], what=o['what'], flags=o['flags'], **k); A.REC[new] = r      # finished recipe under its library name
same('punch_heavy', 'punch'); same('slash_light', 'slash'); same('slash_heavy', 'slash_big'); same('blade_clash', 'clash'); same('sword_draw', 'draw'); same('explosion_big', 'explosion'); same('finisher', 'finisher')

@S('punch_light', .5, 'light', 0, 4)
def f(v):
    w = va(v); y = put([[0, -5, tick(v, 4000, 3)], [0, -1, crack(v, 3100 * w, 28, 12)], [0, -2, nb([[0, 5200 * w], [.03, 2600], [.18, 1400]], .15, .9, 9, 5 + v)], [0, -11, body(260 * w, 96, .02, .1, 14, .2)], [0, -3, mat('punch_light', v, 2.4, 'weight', cut=.011)]], .5)
    return gate(y, .35, .09, .35, 7000)
@S('kick', .8, 'normal', .07, 4)
def f(v):
    w = va(v); p = .07; y = put([[0, -11, air(p + .1, p - .005, [[0, 900], [p, 5200], [p + .1, 1500]], 1.3, v)], [p, -4, tick(v, 3300, 4)], [p, -1, crack(v, 2100 * w, 50, 13)], [p, -2, nb([[0, 3800 * w], [.05, 1500], [.3, 700]], .24, .9, 10, 9 + v)], [p, -8, body(230 * w, 66, .035, .22, 15)], [p, -11, sub(110, 44, .35)], [p, -3, mat('kick', v, 2.2, 'swing weight', cut=.059)]], .8)
    return gate(y, .5, .14, .4, 5500)
@S('uppercut', 1.2, 'heavy', .16, 4)
def f(v):
    w = va(v); p = .16; y = put([[0, -5, st(suck(p - .012, 500, 6500, v + 2), 9, .5)], [p, -3, tick(v, 3600, 4)], [p, 0, crack(v, 2600 * w, 50, 14)], [p, -7, body(190 * w, 70, .03, .25, 16)], [p, -10, sub(118, 44, .45)], [p, -4, mat('uppercut', v, 2.2, 'swing weight lift', cut=.159)], [p + .01, -4, air(.5, .05, [[0, 700], [.5, 7500]], 1.6, 7 + v, [[0, .2], [.05, 1], [.5, .004]])], [p + .01, -17, fm(cv([[0, 300], [.4, 1500]], .4), .5, 1.2) * ad(.4, .02, .35)]], 1.2)      # the air climbs after the figure
    return out(gate(y, .5, .15, .35), 1.2, .7, .1)
@S('slap', .45, 'light', 0, 4)
def f(v):
    w = va(v); y = put([[0, -3, crack(v, 3000 * w, 14, 12)], [.004, 0, crack(v + 5, 2100 * w, 26, 13)], [.001, -7, nb([[0, 5200], [.12, 1700]], .09, .8, 7, v)], [0, -2, mat('slap', v, 2.4, cut=.009)], [0, -12, body(260 * w, 150, .015, .06, 8, .12)]], .45)
    return gate(y, .4, .12, .5, 8000)
@S('body_fall', 1., 'light', 0, 3)
def f(v):
    w = va(v); y = put([[0, -9, tick(v, 2600, 3)], [0, -9, body(150 * w, 58, .03, .2, 12)], [0, -5, nb([[0, 2600], [.25, 500]], .18, .8, 7, v)], [0, 0, mat('body_fall', v, 2.4, 'weight', cut=.018)], [.14, -11, body(170, 80, .02, .1, 9, .2)], [.05, -15, air(.8, .1, [[0, 2200], [.8, 700]], .8, 3 + v)]], 1.); return out(y, 1., .4, .12, 4500)
@S('slash_hit', .9, 'normal', 0, 4)
def f(v):
    w = va(v); rip = nb([[0, 7200 * w], [.03, 2300], [.1, 4800], [.3, 1500]], .26, 1.2, 12, 5 + v); y = put([[0, -3, tick(v, 4500, 4)], [0, 0, rip], [.115, -5, nb([[0, 6200 * w], [.16, 1900]], .14, 1.3, 11, 19 + v)], [0, -3, mat('slash_hit', v, 2.3, 'steel', cut=.019)], [0, -11, body(220 * w, 78, .03, .18, 14)], [.003, -18, steel(3200, 9500, 9, .6, v)], [0, -6, real('0018@.12|2.74|3.7 d.25 sp1.2 hp500 f.001/.15', v)]], .9)
    return out(gate(y, .4, .11, .3), .9, .6, .08)
@S('claw_rip', .9, 'normal', .03, 4)
def f(v):
    w = va(v); L = [[.02 + i * .052, -i * 1.2, nb([[0, 6800 * w * .93 ** i], [.03, 2100], [.09, 4300], [.22, 1300]], .2, 1.4, 12, 5 + v * 9 + i), (-.5, 0, .5)[i]] for i in range(3)] + [[.03 + i * .052, -7, tick(v + i, 4600 - 500 * i, 3)] for i in range(3)]      # three claws, one after the other
    y = put(L + [[0, -2, mat('claw_rip', v, 2.3, 'weight', sec=.8)], [.13, -13, body(180 * w, 66, .03, .2, 13)]], .9); return out(gate(y, .4, .2, .25), .9, .5, .08)
@S('stab', .6, 'light', .045, 4)
def f(v):
    w = va(v); p = .045; y = put([[0, -5, air(.08, p, [[0, 2500], [p, 8800], [.08, 5000]], 1.4, v)], [p, -2, tick(v, 5200, 3)], [p, 0, nb([[0, 8200 * w], [.05, 3300], [.16, 1700]], .13, 1.2, 10, 3 + v)], [p, -13, body(210 * w, 92, .02, .1, 12, .2)], [p, -3, mat('stab', v, 2.3, 'air', cut=.044)], [p, -26, steel(4200, 11000, 7, .5, 3 + v)]], .6); return out(y, .6, .4, .1, 9000)
@S('whip_crack', 1.1, 'normal', .09, 4)
def f(v):
    w = va(v); p = .09; y = put([[0, -7, air(p + .02, p - .004, [[0, 700], [p, 7800], [p + .02, 7800]], 1.8, v)], [p, 0, crack(v, 3600 * w, 10, 16)], [p + .0035, -1, crack(v + 8, 2500 * w, 22, 14)], [p, -4, tick(v, 5000, 3)], [p, -4, mat('whip_crack', v, 2.2, 'air', cut=.058)], [p, -11, body(240, 110, .015, .07, 9, .15)]], 1.1); return out(echo(y, .13, 3, .24, (700, 6000)), 1.1, 1.2, .14, 5500)
@S('parry', 1.9, 'heavy', 0, 3)
def f(v):
    w = va(v, .05); y = put([[0, 0, tick(v, 4600, 5)], [0, -2, crack(v, 3500, 26, 14)], [0, -1, steel(2000, 11000, 24, 1.5, 11 + v, np.array([2637, 3951, 5274]) * w)], [0, -4, chime([1318.5 * w, 1975.5 * w, 2637 * w], 1.4, 2.0, 1.6)], [0, -5, st(fm(w * cv([[0, 2300], [.04, 5200], [1, 5200]], 1.), 1.41, cv([[0, 3], [.2, .4], [1, .02]], 1.)) * ad(1., .001, .8))], [0, -6, body(420, 120, .02, .16, 14)], [0, -9, sub(120, 48, .35)], [0, -5, mat('parry', v, 1.9, 'bowl weight', cut=.011)], [.02, -8, air(.6, .03, [[0, 8500], [.6, 1200]], 1.2, 4 + v)]], 1.9)
    return out(echo(y, .14, 3, .22, (2500, 11000)), 1.9, 1.6, .17, 10000, 700)
@S('block', .7, 'normal', 0, 4)
def f(v):
    w = va(v); y = put([[0, -4, tick(v, 3400, 4)], [0, -2, crack(v, 1900 * w, 34, 12)], [0, -5, steel(380, 3600, 16, .4, 3 + v)], [0, -8, body(300 * w, 88, .02, .16, 15)], [0, -12, sub(120, 50, .3)], [0, -1, mat('block', v, 2.3, 'weight', cut=.011)]], .7); return gate(y, .45, .13, .45, 5500)
@S('ground_slam', 2.4, 'heavy', 0, 5)
def f(v):
    w = va(v); y = put([[0, -2, tick(v, 2900, 5)], [0, -1, crack(v, 1700, 70, 14)], [0, 0, blast(1.1, 9000, 2600, 700, 180, .8, 15, 2 + v, w)], [0, -7, body(230 * w, 48, .05, .6, 18, .9)], [0, -8, sub(100, 32, 1.2, 10)], [0, -3, mat('ground_slam', v, 2., 'weight', cut=.019, sec=1.8)], [.12, -10, debris(1.5, 70, 4 + v, 700, 4200)], [.05, -6, roll(1.9, 3 + v)], [.11, -8, body(190, 50, .04, .35)]], 2.4); return out(gate(y, .5, .16, .25, 4000), 2.4, 1.6, .13, 3500, 220)
@S('shockwave', 1.9, 'heavy', 0, 5, 3)
def f(v):
    w = va(v); s = 1.6; rng = comb(svf(white(s, 5 + v), cv([[0, 8000], [.15, 3600], [s, 500]], s), 1.1, 'bp'), cv([[0, .5], [s, 5.5]], s), .72) * ad(s, .004, 1.3)      # the ring runs away: comb gets longer
    y = put([[0, -3, tick(v, 3200, 4)], [0, 0, blast(.7, 11000, 3400, 800, 220, .5, 14, 2 + v, w)], [0, -4, body(300 * w, 50, .06, .5, 16, .8)], [0, -5, sub(110, 34, .9)], [.01, -2, st(sat(rng, 8), 13, .7)], [0, -7, mat('shockwave', v, 2., 'weight crack', cut=.019, sec=1.6)]], 1.9); return out(y, 1.9, 1.3, .13, 5000, 260)
@S('stone_break', 1.4, 'normal', 0, 4)
def f(v):
    w = va(v); y = put([[0, -4, tick(v, 3300, 4)], [0, -3, crack(v, 1900 * w, 45, 13)], [0, 0, mat('stone_break', v, 2.2, 'weight', cut=.014)], [0, -6, body(210 * w, 70, .03, .2, 14)], [.02, -6, debris(1.1, 60, 3 + v, 1000, 6000)], [0, -7, nb([[0, 6000], [.4, 700]], .35, .7, 8, 8 + v)]], 1.4); return out(gate(y, .4, .14, .3), 1.4, .7, .1, 5500)
@S('wood_break', 1.2, 'normal', 0, 4)
def f(v):
    w = va(v); g = G(3 + v); y = put([[0, -4, tick(v, 3400, 3)], [0, -3, crack(v, 2300 * w, 24, 13)]] + [[t, -7 - 6 * t, crack(v + i, g.uniform(1500, 4200), 14, 12), g.uniform(-.5, .5)] for i, t in enumerate((.035, .08, .14, .23))] + [[0, 0, mat('wood_break', v, 2.2, cut=.018)], [0, -7, steel(260, 1500, 7, .14, 3 + v)], [0, -9, body(190 * w, 84, .025, .15, 12)]], 1.2); return out(y, 1.2, .5, .1, 5500)
@S('glass_break', 1.7, 'normal', 0, 4)
def f(v):
    y = put([[0, -3, tick(v, 6000, 3)], [0, -1, mat('glass_break', v, 2.6, 'weight', cut=.014)], [0, -3, steel(2600, 14000, 30, .55, 3 + v)], [.03, -9, grains(1.4, np.sort(G(v).random(46)) ** 1.8 * 1.3, lambda q: modal(.2, q.uniform(3200, 13000, 2), [.16, .1], [1, .6], int(q.integers(999))), 3 + v) * fade(1.4)], [0, -4, nb([[0, 12000], [.3, 5200]], .22, .8, 7, v, m='hp')], [0, -11, body(320, 130, .015, .08, 10, .2)]], 1.7); return out(y, 1.7, 1.1, .13, 12000, 900)
@S('ice_break', 1.6, 'normal', 0, 4)
def f(v):
    y = put([[0, -2, tick(v, 5200, 4)], [0, -2, crack(v, 3900, 30, 14)], [0, 0, mat('ice_break', v, 2.6, 'weight', cut=.014)], [0, -5, steel(1700, 9800, 20, .7, 5 + v)], [0, -7, body(260, 92, .02, .15, 13)], [.05, -10, grains(1.3, np.sort(G(v).random(34)) ** 1.8 * 1.2, lambda q: modal(.25, q.uniform(2400, 9500, 2), [.2, .12], [1, .6], int(q.integers(999))), 3 + v) * fade(1.3)], [.01, -9, air(.9, .03, [[0, 9500], [.9, 3800]], .8, 4 + v)]], 1.6); return out(gate(y, .4, .12, .25), 1.6, 1.3, .14, 11000, 800)
@S('metal_hit', 1.3, 'normal', 0, 4)
def f(v):
    y = put([[0, -2, tick(v, 3600, 4)], [0, -4, crack(v, 2600, 26, 12)], [0, -2, steel(310, 6800, 26, 1.1, 9 + v)], [0, -1, mat('metal_hit', v, 2.3, 'weight', cut=.011)], [0, -11, body(240, 84, .02, .16, 14)]], 1.3); return out(y, 1.3, .8, .11, 7000)
@S('armor_hit', .7, 'normal', 0, 4)
def f(v):
    w = va(v); y = put([[0, -2, tick(v, 4000, 4)], [0, -1, crack(v, 2400 * w, 30, 13)], [0, -4, steel(700, 7800, 20, .5, 4 + v)], [0, -1, mat('armor_hit', v, 2.3, cut=.011)], [0, -10, body(230 * w, 84, .022, .15, 15)]], .7); return gate(y, .4, .12, .4, 7000)
@S('explosion_small', 1.7, 'heavy', 0, 5)
def f(v):
    w = va(v, .12); y = put([[0, -6, tick(v, 3500, 5)], [0, 0, blast(1., 13000, 4400, 1000, 260, .75, 15, 2 + v, w)], [0, -7, body(260 * w, 60, .04, .35, 17)], [0, -6, sub(112, 38, .7)], [0, 0, mat('explosion_small', v, 2.2, 'weight', cut=.011, sec=1.4)], [.09, -8, nb([[0, 4200], [.35, 400]], .3, .8, 11, 9 + v, a=.002)], [.03, -3, roll(1.3, 4 + v)], [.15, -15, debris(1.2, 40, 2 + v)]], 1.7); return out(gate(y, .4, .15, .25, 5000), 1.7, 1.2, .13, 4500, 240)
@S('explosion_far', 3.2, 'light', 0, 4)
def f(v):
    y = put([[0, 0, mat('explosion_far', v, 1.8, 'weight', cut=.0, sec=3)], [.01, -3, st(flt(sat(svf(white(2.4, 3), cv([[0, 1500], [.3, 500], [2.4, 150]], 2.4), .8) * ad(2.4, .012, 2.), 12), 1500, 'lp'), 13, .5)], [.02, -6, sub(80, 32, 1.6, 9)], [.2, -5, roll(2.8, 7, 420, 9, a=.2)]], 3.2); return out(echo(y, .42, 2, .35, (120, 900)), 3.2, 2.5, .2, 1500, 100)
@S('hit_marker', .22, 'ui', 0, 2, 3)
def f(v): w = 2 ** (v / 24); return put([[0, -1, tick(v, 6500, 3)], [0, -4, crack(v, 4200, 9, 9)], [0, -3, st(fm(np.full(N(.2), 2093. * w), 1.5, .9) * ad(.2, .0008, .12), 5, .3)], [0, -9, body(520, 260, .008, .04, 8, .08)]], .22)
@S('hit_critical', 1.1, 'heavy', 0, 5, 3)
def f(v):
    w = va(v); y = put([[0, 0, tick(v, 4300, 5)], [0, 0, crack(v, 2900 * w, 45, 15)], [0, -2, nb([[0, 9000], [.04, 2600], [.35, 900]], .3, .9, 12, 5 + v)], [0, -7, body(280 * w, 66, .03, .28, 17)], [0, -11, sub(120, 42, .5)], [.055, -4, crack(v + 9, 2300, 40, 13)], [0, -13, steel(3000, 12000, 14, .9, 3 + v, [3520, 5274])], [0, -5, mat('hit_critical', v, 2.2, 'weight spark', cut=.011)]], 1.1); return out(gate(y, .5, .15, .35), 1.1, 1., .13, 9000)
@S('smoke_burst', 1.6, 'normal', 0, 4, 3)
def f(v):
    w = va(v); y = put([[0, -7, tick(v, 2600, 3)], [0, -3, body(300 * w, 90, .025, .14, 14)], [0, 0, nb([[0, 5200 * w], [.08, 1900], [1.2, 420]], 1., .6, 8, 3 + v, .006, pink)], [.01, -6, air(1.4, .05, [[0, 7500], [1.4, 2600]], .7, 8 + v)], [0, -3, mat('smoke_burst', v, 2.2, 'weight', cut=.011, sec=1.4)], [.05, -12, bubbles(.7, 16, 3 + v, 180, 500)]], 1.6); return out(y, 1.6, .7, .1, 5500)
