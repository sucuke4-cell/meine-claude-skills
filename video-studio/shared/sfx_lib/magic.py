"""Magic: 34 sounds and the five new anime ones. What glows is in A minor pentatonic; noise leads, tones colour."""
from .base import *
from .combat import same
same('beam_fire', 'beam')
P = lambda *i: [note(j) for j in i]          # P(0)=440 A, 1=C, 2=D, 3=E, 4=G, 5=A ...

@S('thunder_strike', 3., 'heavy', 0, 5, 3)
def f(v): y = A.REC['lightning']['f'](v % 2); return pad(put([[0, 0, y], [0, -3, mat('thunder_strike', v, 2.2, 'weight', cut=.011, sec=2.8)], [.05, -5, real('3113@2.18|3.25 d2.6 sp.9 hp60 f.05/1.6', v)]], 3.), 3.) * cv([[0, 1], [2., 1], [3., .03]], 3.)[:, None]
@S('fire_burst', 1.8, 'heavy', 0, 4, 3)
def f(v):
    w = va(v); y = put([[0, -7, tick(v, 2800, 4)], [0, -1, nb([[0, 7000 * w], [.05, 2600], [.35, 900], [1.4, 380]], 1.2, .7, 11, 2 + v, .004)], [0, 0, fire(1.6, 5 + v, 1.4, .012)], [0, -2, mat('fire_burst', v, 2.3, 'weight', cut=.014, sec=1.6)], [0, -9, body(190 * w, 58, .05, .4, 14, .7)], [.03, -9, air(1.4, .12, [[0, 1800], [.12, 6200], [1.4, 2200]], .8, 9 + v)], [.08, -15, debris(1.2, 50, 2 + v, 1800, 7000)]], 1.8); return out(y, 1.8, .9, .11, 6000, 250)
@S('fire_loop', 6, 'quiet')
def f(v): return loopable(lambda s: put([[0, -7, bed('fire_loop', s, 1.7)], [0, 0, fire(s, 3)], [0, -9, grains(s, np.sort(G(5).random(int(s * 7))) * (s - .1), lambda q: svf(white(.05, int(q.integers(1e6))), q.uniform(900, 3800), 2, 'bp') * ad(.05, .0003, q.uniform(.008, .03)), 5)], [0, -24, st(svf(white(s, 8), 6500, .7, 'bp') * np.clip(.5 + flt(white(s, 9), 7, 'lp') / .011 * .3, .1, 1.5), 11, .7)]], s), 6., .6)
@S('frost_burst', 1.9, 'normal', 0, 4, 3)
def f(v):
    y = put([[0, -4, tick(v, 6200, 3)], [0, 0, mat('frost_burst', v, 2.6, 'weight', cut=.018, sec=1.6)], [0, -3, nb([[0, 11000], [.2, 6200], [1.2, 3600]], 1., .7, 7, 3 + v, .008)], [0, -5, steel(1900, 11000, 22, .9, 6 + v)], [.02, -7, grains(1.2, np.sort(G(v).random(40)) ** 1.5 * 1., lambda q: chirp(q.uniform(2200, 5200), q.uniform(5000, 11000), .05, .5), 4 + v) * fade(1.2, 18)], [0, -10, body(260, 96, .025, .16, 12)], [.02, -13, chime(P(10, 13, 15), 1.1, 2.76, 1.2, .05)]], 1.9); return out(y, 1.9, 1.6, .17, 12000, 900)
@S('freeze', 2.4, 'normal', 1.1, 4, 2)
def f(v):
    p = 1.1; c = grains(p, p * (1 - (1 - np.sort(G(5 + v).random(70))) ** 1.0) * .97, lambda q: modal(.09, q.uniform(1800, 8200, 2), [.06, .04], [1, .6], int(q.integers(999))) + .5 * flt(white(.09, int(q.integers(999))), 4000, 'hp') * ad(.09, .0002, .02), 3 + v) * cv([[0, .12], [p, 1]], p)[:, None]      # crackle creeps up the body
    y = put([[0, -5, c], [0, -10, air(p, p - .05, [[0, 2200], [p, 9000]], 1.2, 3 + v)], [0, -7, mat('freeze', v, 2.4, 'close thud ring', sec=1.05)], [p, -1, tick(v, 5200, 4)], [p, 0, crack(v, 3300, 40, 14)], [p, -9, steel(1500, 9800, 26, 1., 8 + v)], [p, 1, mat('freeze', v, 2.6, 'creep air thud', cut=1.09, sec=1.)], [p, -6, body(230, 74, .03, .22, 14)], [p + .01, -20, chime(P(5, 8, 10, 13), 1.1, 2.76, 1.1)]], 2.4); return out(y, 2.4, 1.5, .15, 11000, 800)
@S('water_burst', 1.8, 'normal', 0, 4)
def f(v):
    w = va(v); y = put([[0, 3, mat('water_burst', v, 1.8, cut=.012, sec=1.6)], [0, -9, nb([[0, 5200 * w], [.08, 1500], [.6, 600]], .5, .7, 8, 2 + v, .004)], [0, -14, body(210 * w, 66, .04, .25, 12)], [.04, -20, bubbles(1.1, 34, 3 + v) * fade(1.1, 14)], [.01, -10, air(1.4, .06, [[0, 9500], [1.4, 5200]], .7, 5 + v)], [0, -13, nb([[0, 9000], [.08, 4000]], .05, .8, 6, v)]], 1.8); return out(y, 1.8, .7, .1, 8000)
@S('water_flow', 5, 'quiet')
def f(v): return loopable(lambda s: put([[0, 0, bed('water_flow', s, 2.)], [0, -20, bubbles(s, int(s * 22), 4)], [0, -19, st(svf(white(s, 8), 5200 + 1500 * np.sin(T * .6 * np.arange(N(s)) / R), .8, 'bp'), 11, .7)]], s), 5., .6)
@S('zap', .7, 'light', 0, 4)
def f(v):
    w = va(v, .12); y = put([[0, -1, tick(v, 4200, 4)], [0, -2, crack(v, 3600 * w, 24, 14)], [0, 0, zapp(.4, 3 + v * 7, 1800, 9500, 120 * w, .34, .3)], [0, -6, grains(.4, np.sort(G(v + 2).random(16)) ** 1.5 * .32, lambda q: chirp(9000, 900, .012, .4), 3 + v)], [0, -4, mat('zap', v, 2.4, cut=.011)], [0, -9, body(240 * w, 90, .02, .1, 13, .2)], [0, -15, st(fm(w * cv([[0, 5200], [.05, 1600], [.25, 900]], .25), .5, 1.8) * ad(.25, .0005, .16))]], .7); return out(y, .7, .5, .11, 9000)
@S('electric_loop', 4, 'quiet')
def f(v): return loopable(lambda s: put([[0, 0, bed('electric_loop', s, 2.2)], [0, -5, zapp(s, 5, 1500, 8500, 100, .42)], [0, -9, st(sat(svf(saw(100., s) + saw(100.6, s, .3), 620 + 260 * np.sin(T * 5 * np.arange(N(s)) / R), 2), 9), 9, .4)], [0, -8, grains(s, np.sort(G(4).random(int(s * 14))) * (s - .02), lambda q: chirp(9000, 1200, .012, .4), 3)]], s), 4., .5)
@S('wind_blast', 1.6, 'normal', .1, 3)
def f(v):
    w = va(v); p = .1; y = put([[0, 0, air(1.5, p, [[0, 700], [p, 4600 * w], [.5, 1700], [1.5, 500]], 1.3, 2 + v, d=8)], [0, -3, air(1.5, p + .03, [[0, 1800], [p, 8600], [1.5, 2600]], .8, 8 + v)], [0, -2, mat('wind_blast', v, 2., sec=1.5)], [p, -7, body(150 * w, 52, .06, .4, 11, .7)], [p, -8, nb([[0, 1400], [.6, 260]], .5, .8, 10, 6 + v, .006, pink)]], 1.6); return out(y, 1.6, .8, .1, 6000, 250)
@S('cast_light', 1.1, 'light', .05, 3, 4)
def f(v):
    a = v % 3; y = put([[0, -4, st(chirp(note(5 + a) * .5, note(5 + a) * 2, .16, 1.1))], [.075, -3, st(chirp(note(7 + a) * .5, note(7 + a) * 2, .2, 1.1))], [0, 0, air(.6, .1, [[0, 1500], [.1, 6500], [.6, 2600]], 1.2, 3 + v)], [0, -5, mat('cast_light', v, 2.3, 'glass', cut=.03)], [.09, -6, tick(v, 5200, 3)], [.09, -11, chime([note(10 + a), note(12 + a)], .8, 2.76, 1.1, .03)], [.1, -13, twinkle(.8, 14, 12, 20, 3 + v) * fade(.8, 16)], [.05, -12, body(210, 110, .03, .12, 9, .2)]], 1.1); return out(echo(y, .11, 3, .26, (1500, 11000)), 1.1, 1.1, .15, 10000, 700)
@S('cast_heavy', 2.2, 'heavy', .35, 5, 3)
def f(v):
    p = .35; b = 1.3; w = va(v, .04); bw = svf(ssaw(cv([[0, 220], [.07, 110], [b, 98]], b), n=7, cents=20), cv([[0, 500], [.04, 8000], [.35, 1700], [b, 350]], b), cv([[0, 1.5], [.05, 3.2], [b, 1]], b)) * ad(b, .001, 1.)
    y = put([[0, -6, st(suck(p - .06, 400, 8200, 3 + v, 2, 880), 9, .5)], [0, -9, mat('cast_heavy', v, 2.2, 'burst crack bell weight', sec=p - .06)], [p, -2, tick(v, 3800, 5)], [p, 0, st(mbsat(sat(bw, 9), (4, 12, 8), (-6, 1, 2)))], [p, 0, blast(1., 12000, 4600, 1200, 300, .7, 12, 4 + v, w)], [p, -5, mat('cast_heavy', v, 2.2, 'draw hum bell weight', cut=.349, sec=.9)], [p, -8, body(260, 66, .04, .32, 15)], [p + .01, -8, chime(P(0, 3, 5, 8, 10), 1.3, 2., 1.4)], [p + .05, -13, twinkle(1.2, 24, 10, 19, 5 + v) * fade(1.2, 16)]], 2.2); return hole(out(y, 2.2, 1.4, .15, 7500, 350), p - .06, p)
@S('star_shot', 1.3, 'light', .05, 3, 4)
def f(v):
    w = va(v, .12); s = .55; y = put([[.03, -4, tick(v, 5600, 3)], [.03, 0, nb([[0, 9500 * w], [.12, 5200], [s, 1900]], .5, 1.5, 9, 3 + v, .008)], [.03, -9, st(fm(w * cv([[0, 5200], [.1, 2700], [s, 1100]], s), 2., 1.) * ad(s, .003, .42))], [0, -4, mat('star_shot', v, 2.3, 'push')], [.05, -8, twinkle(.9, 26, 10, 20, 3 + v, .16) * fade(.9, 18)], [.03, -12, body(260, 120, .02, .1, 10, .2)]], 1.3); return out(echo(y, .1, 4, .34, (1800, 12000)), 1.3, 1.2, .15, 11000, 900)
def ray(s, seed=0): t = np.arange(N(s)) / R; am = .74 + .26 * np.sin(T * 32 * t); re = svf(saw(110., s) + saw(111., s, .3) + .8 * saw(219., s, .6), 2600 + 1100 * np.sin(T * 2 * t), 2); co = comb(mbsat(re, (4, 14, 10), (-9, 2, 5)), 1.5 + .8 * np.sin(T * t), .7); return put([[0, -5, st(co * am, 9, .4)], [0, -9, st(fshift(co, 87) * am, 13, .7)], [0, 0, st(sat(svf(white(s, 5 + seed), 4200 + 900 * np.sin(T * 3 * t), 1, 'bp'), 6) * am, 11, .7)], [0, -5, st(sat(svf(pink(s, 15), 420, 1, 'bp') * am, 10), 9, .4)], [0, -9, bed('beam_loop', s, 2.2, 'crackle')]], s)
@S('beam_loop', 3, 'quiet', 0, 4)
def f(v): return loopable(ray, 3., .4)
@S('charge_up', 2.4, 'normal', 0, 4)
def f(v): y = A.REC['charge']['f'](0)[:N(2.0)]; y = np.vstack([y, np.zeros((N(.4), 2))]); return put([[0, 0, y], [0, -7, mat('charge_up', v, 2.2, 'low', sec=2.) * np.interp(np.arange(N(2.)) / R, [0, 1.95, 2.], [1, 1, 0])[:, None]]], 2.4)
@S('charge_short', 1.8, 'normal', .68, 4, 3)
def f(v):
    p = .68; s = p - .06; t = np.arange(N(s)) / R; rate = cv([[0, 9], [s, 26]], s); up = cv([[0, .12], [s, 1]], s); pu = pulse(s, rate, .7, .3); w = va(v, .05)
    a = svf(ssaw(cv([[0, 165], [s, 440]], s) * w, n=5, cents=16), cv([[0, 600], [s, 8000]], s), 2.4); n = svf(white(s, 3 + v), cv([[0, 1200], [s, 9500]], s), 1.8, 'bp')
    y = put([[0, -5, st(sat(a * pu, 7) * up, 9, .5)], [0, -4, st(n * pu * up, 11, .6)], [0, -10, twinkle(s, 26, 7, 17, 4 + v, .1, .6) * up[:, None]], [p, -3, tick(v, 4600, 4)], [p, -2, blast(.6, 11000, 4200, 1300, 400, .4, 11, 4 + v)], [p, 0, chime(P(5, 8, 10, 13), 1., 2., 1.5)], [p, -7, body(280, 88, .03, .2, 14)], [p, -8, mat('charge_short', v, 2.2, 'air draw low weight bell', cut=.679, sec=.5)]], 1.8); return hole(out(echo(y, .12, 2, .22, (1500, 10000)), 1.8, 1.2, .15, 9000, 500), s, p)
@S('charge_ready', 1.3, 'light', 0, 2, 1)
def f(v): y = put([[0, -4, tick(3, 6000, 3)], [0, 0, chime(P(10, 13), 1., 2., 1.6, .055)], [0, -7, nb([[0, 11000], [.4, 6500]], .3, .9, 6, 3, m='bp')], [0, -10, body(320, 150, .02, .12, 10, .2)], [0, -8, mat('charge_ready', v, 2.2, 'bell second low', cut=.011)], [.055, -14, twinkle(.9, 14, 15, 22, 4) * fade(.9, 18)]], 1.3); return out(echo(y, .12, 3, .3, (2500, 12000)), 1.3, 1.3, .17, 11000, 900)
@S('teleport_out', 1.3, 'normal', .4, 4, 3)
def f(v):
    p = .4; z = .16; w = 1 + .06 * v; zp = nb([[0, 11000 * w], [.05, 4200], [z, 1500]], .14, 1.3, 9, 3 + v); a = put([[0, 0, zp], [0, -6, tick(v, 5000, 3)], [0, -13, st(chirp(4200 * w, 900, z, 1.4, .5))]], z)
    y = put([[0, -2, st(suck(p - .045, 420, 9800, 2 + v, 1.4, 1320 * w), 9, .6)], [0, -8, twinkle(p - .045, 22, 8, 19, 3 + v, .08, .5) * cv([[0, .1], [p - .045, 1]], p - .045)[:, None]], [0, -8, mat('teleport_out', v, 2.2, 'pop crack tail', sec=p - .045)], [p, 0, steps(a, .13, 4, .42)], [p, -5, body(320 * w, 110, .02, .12, 13, .2)], [p, -4, mat('teleport_out', v, 2.2, 'suck fizz', cut=.399, sec=.5)]], 1.3); return hole(out(y, 1.3, .9, .1, 9000, 600), p - .045, p)
@S('teleport_in', 1.3, 'normal', 0, 4, 3)
def f(v):
    w = 1 + .06 * v; y = put([[0, -3, tick(v, 4800, 4)], [0, 0, nb([[0, 11500 * w], [.06, 4600], [.3, 1500], [.6, 900]], .45, 1.1, 10, 3 + v)], [0, -4, body(340 * w, 92, .025, .16, 14)], [0, -3, mat('teleport_in', v, 2.2, 'step', cut=.011)], [0, -13, st(fm(w * cv([[0, 1300], [.07, 2700], [.3, 2640]], .3), 1., 1.3) * ad(.3, .002, .25))], [.02, -8, twinkle(1., 26, 9, 20, 5 + v) * fade(1., 20)], [.01, -13, chime(P(8, 10), .9, 2.76, 1.1)]], 1.3); return out(echo(y, .11, 3, .28, (1500, 11000)), 1.3, 1., .14, 9000, 600)
@S('shield_on', 1.8, 'normal', .26, 3, 1)
def f(v):
    p = .26; s = 1.5; t = np.arange(N(1.3)) / R; hum = svf(ssaw(220., 1.3, 5, 12) + .7 * ssaw(330., 1.3, 5, 12, 2), 1900 + 700 * np.sin(T * 6 * t), 2) * ad(1.3, .01, 1.1)
    y = put([[0, -7, st(suck(p - .01, 600, 6800, 3, 1.8, 880), 9, .5)], [0, -10, air(p, p - .02, [[0, 700], [p, 6200]], 1.2, 4)], [p, -2, tick(3, 4600, 4)], [p, 0, chime(P(5, 8, 10, 13), 1.2, 1.5, 1.3)], [p, -9, st(sat(hum, 4), 9, .5)], [p, -4, steel(2400, 9000, 14, .8, 6)], [p, -6, body(240, 96, .03, .22, 13)], [p, -5, nb([[0, 9000], [.5, 2200]], .35, .8, 8, 5)]], 1.8); return out(echo(y, .13, 2, .22, (1500, 9000)), 1.8, 1.5, .16, 9000, 500)
@S('shield_hit', 1., 'normal', 0, 4)
def f(v):
    w = va(v, .1); y = put([[0, -2, tick(v, 4200, 4)], [0, -1, crack(v, 2600, 26, 12)], [0, 0, steel(1300, 8200, 18, .55, 5 + v, np.array([1318.5, 1975.5]) * w)], [0, -10, st(fm(np.full(N(.6), 659.3 * w) * (1 + .012 * np.sin(T * 23 * np.arange(N(.6)) / R)), 1.5, cv([[0, 3.2], [.6, .3]], .6)) * ad(.6, .001, .45))], [0, -4, mat('shield_hit', v, 2.2, 'bowl', cut=.011)], [0, -6, body(260 * w, 96, .025, .15, 14)], [.01, -9, zapp(.35, 4 + v, 2500, 9500, 220, .4, .28)]], 1.); return out(gate(y, .4, .12, .25), 1., .9, .13, 9000, 500)
@S('shield_break', 2.2, 'heavy', 0, 5)
def f(v):
    fall = sum(fm(cv([[0, f0], [1., f0 * .42]], 1.), 1.5, 1.4) * ad(1., .002, .8) for f0 in (1760, 2637, 1318.5)); y = put([[0, -1, tick(v, 5200, 5)], [0, 0, mat('shield_break', v, 2.6, 'bowl weight', cut=.014, sec=1.7)], [0, -1, steel(1800, 13000, 34, .8, 5 + v)], [0, -3, blast(.8, 12000, 4600, 1100, 300, .55, 13, 3 + v)], [0, -7, body(300, 62, .04, .35, 16)], [0, -10, sub(118, 40, .5)], [.01, -11, st(fall, 9, .5)], [.05, -8, grains(1.6, np.sort(G(v).random(60)) ** 1.7 * 1.5, lambda q: modal(.2, q.uniform(3000, 12500, 2), [.16, .1], [1, .6], int(q.integers(999))), 3 + v) * fade(1.6, 24)]], 2.2); return out(gate(y, .5, .15, .25), 2.2, 1.5, .15, 11000, 600)
@S('shield_off', 1.2, 'quiet', 0, 2)
def f(v):
    s = .9; t = np.arange(N(s)) / R; y = put([[0, 0, st(sum(fm(cv([[0, f0], [s, f0 * .5]], s), 1.5, cv([[0, 1.3], [s, .1]], s)) * ad(s, .006, .8) for f0 in (1318.5, 1975.5)) * (.75 + .25 * np.sin(T * 14 * t)), 9, .5)], [0, -2, air(s, .03, [[0, 7500], [s, 900]], 1.1, 4)], [0, -6, mat('shield_off', v, 2.2)], [0, -9, tick(2, 5200, 3)]], 1.2); return out(echo(y, .12, 3, .28, (900, 8000)), 1.2, 1.2, .15, 8000, 500)
def portal_bed(s, seed=0): t = np.arange(N(s)) / R; k = 2 * T / s * round(s / 4 or 1) / 2; dr = svf(ssaw(55., s, 5, 16) + .8 * ssaw(82.4, s, 5, 16, 2), 620 + 380 * np.sin(k * t), 2.6); wh = comb(svf(white(s, 4 + seed), 2300 + 1300 * np.sin(k * t + 1), 1., 'bp'), 2.4 + 1.6 * np.sin(k * t), .75); pn = .55 * np.sin(k * 2 * t); wh = np.stack([wh * (1 - pn), wh * (1 + pn)], 1); return put([[0, -2, st(sat(dr, 11), 11, .5)], [0, -1, wh], [0, -13, st(fm(np.full(N(s), 659.3) * (1 + .01 * np.sin(T * 3 * t)), 1.41, 1.2 + .8 * np.sin(k * t)), 9, .6)], [0, -6, bed('portal_loop', s, 2.)]], s)
@S('portal_loop', 6, 'quiet', 0, 4)
def f(v): return loopable(portal_bed, 6., .8)
@S('portal_open', 2.8, 'heavy', .5, 5)
def f(v):
    p = .5; b = portal_bed(2.3, 3)[:N(2.2)] * np.interp(np.arange(N(2.2)) / R, [0, .1, 1.2, 2.2], [0, 1, .7, 0])[:, None]; tear = svf(white(p, 5), cv([[0, 600], [p, 6500]], p), 2, 'bp') * cv([[0, .04], [p, 1]], p) * (.45 + .55 * (np.sin(T * np.cumsum(cv([[0, 34], [p, 95]], p)) / R) > 0))
    y = put([[0, -4, st(sat(tear, 10), 9, .5)], [0, -7, mat('portal_open', v, 2.2, 'boom shimmer deep air', sec=p)], [p, -3, tick(4, 3200, 5)], [p, 0, blast(1.1, 11000, 3600, 800, 200, .8, 14, 6)], [p, -5, body(240, 44, .07, .6, 16, .9)], [p, -9, sub(96, 32, 1.)], [p, -1, b], [p, -6, st(fm(cv([[0, 2600], [.5, 330], [1.2, 300]], 1.2), 1.41, 2.2) * ad(1.2, .003, 1.), 9, .5)]], 2.8); return out(y, 2.8, 1.8, .16, 6000, 250)
@S('heal', 2.2, 'light', .02, 1)
def f(v):
    s = 1.8; pad_ = svf(ssaw(220., s, 5, 10) + ssaw(329.6, s, 5, 10, 2) + .8 * ssaw(440., s, 5, 10, 3), cv([[0, 500], [.6, 2200], [s, 600]], s), .9) * cv([[0, .02], [.45, 1], [1., .7], [s, .003]], s)
    y = put([[.02, 0, chime(P(5, 7, 8, 10, 12, 13), 1.2, 2., .9, .075)], [0, -8, st(pad_, 11, .6)], [0, -6, mat('heal', v, 1.9, 'drops glow', sec=1.8)], [.25, -9, twinkle(1.5, 30, 13, 22, 5, .2) * fade(1.5, 14)], [0, -10, air(1.6, .5, [[0, 2600], [.5, 8200], [1.6, 5200]], .9, 4)]], 2.2); return out(echo(y, .15, 3, .3, (1200, 10000)), 2.2, 1.9, .2, 10000, 500)
@S('power_up', 2.4, 'heavy', .5, 5, 1)
def f(v):
    p = .5; b = 1.4; bw = svf(ssaw(cv([[0, 330], [.08, 110], [b, 110]], b), n=7, cents=20), cv([[0, 400], [.05, 7500], [.4, 1600], [b, 400]], b), cv([[0, 2], [.05, 3.4], [b, 1.1]], b)) * ad(b, .002, 1.2); t = np.arange(N(p)) / R
    y = put([[0, -6, st(sat(svf(ssaw(cv([[0, 110], [p, 330]], p), n=5), cv([[0, 500], [p, 7500]], p), 2.4) * pulse(p, 16, .6, .3), 8) * cv([[0, .08], [p - .05, 1], [p, .01]], p))], [0, -4, st(suck(p - .05, 500, 8500, 3, 1.8), 9, .5)], [p, -2, tick(2, 3800, 5)], [p, 0, st(mbsat(sat(bw, 10), (4, 12, 8), (-7, 1, 3)))], [p, -1, blast(1., 12000, 4800, 1500, 400, .7, 12, 7)], [p, -4, mat('power_up', v, 2.2, 'rise chord top drum', cut=.999, sec=.6)], [p, -7, body(250, 72, .045, .35, 15)], [p + .02, -5, A.aura_bed(1.6, 5)[:N(1.6)] * np.interp(np.arange(N(1.6)) / R, [0, .15, .9, 1.6], [0, 1, .7, 0])[:, None]], [p, -6, chime(P(0, 3, 5, 8, 10), 1.2, 2., 1.4)]], 2.4); return hole(out(y, 2.4, 1.2, .13, 8000, 400), p - .05, p)
@S('dark_burst', 2.4, 'heavy', .16, 5, 3)
def f(v):
    p = .16; s = 1.9; w = va(v, .05); t = np.arange(N(s)) / R; gr = svf(ssaw(cv([[0, 98], [.2, 55], [s, 46.2]], s) * w, n=7, cents=34) + .5 * ssaw(cv([[0, 139], [s, 65.4]], s) * w, n=5, cents=30, seed=4), cv([[0, 5200], [.1, 1700], [s, 300]], s), 2.8) * ad(s, .003, 1.7) * (.7 + .3 * np.sin(T * 19 * t)); wisp = svf(white(s, 6 + v), cv([[0, 900], [.4, 3100], [.8, 1300], [1.3, 2600], [s, 800]], s), 5, 'bp') * cv([[0, .1], [.35, 1], [s, .01]], s)      # whisper that turns
    y = put([[0, -5, st(suck(p - .01, 260, 4200, 3 + v, 2.2), 9, .5)], [p, -4, tick(v, 2700, 5)], [p, -1, blast(1., 7500, 2400, 600, 160, .75, 14, 3 + v, w)], [p, 0, st(mbsat(sat(gr, 11), (4, 14, 8), (-6, 2, 1)), 11, .5)], [p, -6, body(190 * w, 38, .07, .6, 17, .9)], [p, -10, sub(86, 30, 1.1)], [p, -6, mat('dark_burst', v, 2.2, 'suck', cut=.139, sec=1.6)], [p, -8, st(wisp, 13, .8)], [p, -14, st(fm(w * cv([[0, 740], [s, 415]], s), 1.414, cv([[0, 5], [s, .8]], s)) * ad(s, .004, 1.5))]], 2.4); return out(y, 2.4, 1.8, .16, 4500, 220)
@S('holy_light', 2.8, 'normal', .02, 3)
def f(v):
    s = 2.4; ch = svf(ssaw(440., s, 7, 12) + ssaw(659.3, s, 7, 12, 2) + .8 * ssaw(880., s, 7, 12, 3) + .5 * ssaw(1318.5, s, 5, 12, 4), cv([[0, 7500], [.4, 3200], [s, 900]], s), .8) * cv([[0, .3], [.06, 1], [.8, .55], [s, .003]], s)
    y = put([[.01, -3, tick(3, 6200, 3)], [.01, 0, chime(P(5, 8, 10, 13, 15), 1.7, 2., 1.5)], [0, -4, st(ch, 13, .7)], [0, -3, air(2.2, .05, [[0, 12000], [.5, 7000], [2.2, 3200]], .8, 4)], [0, -6, mat('holy_light', v, 2., 'air', sec=2.2)], [.01, -9, body(220, 88, .04, .3, 11)], [.15, -11, twinkle(2., 34, 14, 23, 5, .25) * fade(2., 14)]], 2.8); y = pad(y, 2.8); return pad(shim(echo(y, .17, 3, .28, (1500, 11000)), 1.6, .1)[:N(2.8)], 2.8)*np.interp(np.arange(N(2.8))/R,[0,1.8,2.8],[1,1,.05])[:, None]
@S('suction', 2.0, 'normal', 0, 4)
def f(v):
    s = 1.75; rate = cv([[0, 7], [s, 24]], s); up = cv([[0, .08], [s * .7, .4], [s, 1]], s); pu = pulse(s, rate, .55, .35)[::-1]; n = comb(svf(white(s, 3), cv([[0, 500], [s, 6200]], s), 1.6, 'bp'), cv([[0, 5], [s, .6]], s), .7)
    y = put([[0, 0, st(sat(n * pu, 8) * up, 13, .7)], [0, -5, st(sat(svf(ssaw(cv([[0, 62], [s, 185]], s), n=5, cents=24), cv([[0, 260], [s, 2600]], s), 2.6) * pu, 10) * up)], [0, -3, mat('suction', v, 2.1, 'low', sec=s) * np.interp(np.arange(N(s)) / R, [0, s - .01, s], [1, 1, 0])[:, None]], [0, -9, debris(s, 80, 4, 900, 5000)[::-1]]], s); y[-120:] *= np.linspace(1, 0, 120)[:, None]; y = pad(y, 2.); return pad(rev(y, .5, .005, 5000, 400, mix=.06), 2.)
@S('orb_collect', .9, 'light', 0, 2, 4)
def f(v): a = v % 4; y = put([[0, -4, tick(v, 6500, 3)], [0, 0, chime([note(8 + a), note(10 + a)], .6, 2., 1.2, .06)], [0, -6, st(chirp(note(8 + a) * .5, note(8 + a), .07, .8))], [0, -6, mat('orb_collect', v, 2.2, 'note top', cut=.009)], [.06, -11, twinkle(.6, 10, 16, 23, 3 + v) * fade(.6, 18)]], .9); return out(echo(y, .1, 3, .3, (2000, 12000)), .9, 1., .15, 11000, 900)
@S('transform', 3.6, 'final', 1.6, 6)
def f(v):
    p = 1.6; s = p - .09; rate = cv([[0, 6], [s, 22]], s); up = cv([[0, .12], [s * .6, .45], [s, 1]], s); pu = pulse(s, rate, .7, .3); a = svf(ssaw(cv([[0, 82.4], [s, 330]], s), n=7, cents=20), cv([[0, 300], [s, 7500]], s), 2.6); b = 1.9; bw = svf(ssaw(cv([[0, 220], [.08, 82.4], [b, 73.4]], b), n=7, cents=22), cv([[0, 500], [.05, 8000], [.4, 1500], [b, 260]], b), cv([[0, 2], [.05, 3.4], [b, 1.1]], b)) * ad(b, .001, 1.6)
    y = put([[0, -4, st(sat(a * pu, 9) * up, 9, .5)], [0, -4, st(svf(white(s, 3), cv([[0, 700], [s, 9000]], s), 1.6, 'bp') * pu * up, 11, .6)], [0, -5, mat('transform', v, 2., 'burst fire gong air', sec=s)], [0, -9, st(sat(np.sin(T * np.cumsum(56 + 50 * np.exp(-(np.cumsum(rate) / R % 1) / .15)) / R) * pu, 12) * up)], [p, -1, tick(4, 3500, 5)], [p, 0, st(mbsat(sat(bw, 11), (5, 14, 9), (-6, 1, 2)))], [p, 0, blast(1.5, 13000, 4600, 1100, 240, 1.2, 15, 5)], [p, -5, body(260, 56, .05, .55, 17, .9)], [p, -8, sub(120, 34, 1.)], [p, -7, mat('transform', v, 2.2, 'rope cloth growl air gong', cut=1.6, sec=1.2)], [p, -8, chime(P(0, 3, 5, 8, 10), 1.6, 2., 1.7)], [p + .05, -8, roll(1.8, 5)]], 3.6); return hole(out(y, 3.6, 1.7, .15, 6500, 300), s, p)
@S('slow_time', 2.6, 'normal', 0, 4)
def f(v):
    s = 1.3; t = np.arange(N(s)) / R; fr = cv([[0, 1], [.25, .55], [s, .16]], s); tp = svf(ssaw(440 * fr, n=5, cents=18) + ssaw(659.3 * fr, n=5, cents=18, seed=3), 9000 * fr ** 1.2, 1.6) * cv([[0, 1], [.5, .6], [s, .01]], s); n = svf(white(s, 3), 9500 * fr ** 1.3, 1.4, 'bp') * cv([[0, 1], [s, .02]], s) * (.6 + .4 * np.sin(T * np.cumsum(26 * fr) / R))
    y = put([[0, -4, tick(3, 5000, 4)], [0, -4, st(sat(tp, 6), 9, .5)], [0, 0, st(sat(n, 7), 13, .7)], [0, -5, mat('slow_time', v, 2.1, 'heart hand ticks', sec=1.8)], [0, -8, body(180, 42, .12, .7, 13, 1.)]] + heart(.95, -6) + heart(1.75, -10), 2.6); return out(echo(y, .27, 3, .35, (300, 5000)), 2.6, 1.8, .16, 5000, 250)
