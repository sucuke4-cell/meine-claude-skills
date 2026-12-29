"""Musical signs: our recorded thumb piano, bowls and drums + bells and big drums. F major (F G A C D), F minor for danger"""
from .base import *
def taiko(g=0, f=1., s=1.): return put([[0, -8, tick(3, 2600, 4)], [0, 0, body(190 * f, 58 * f, .05, .5 * s, 13, .9)], [0, -9, crack(4, 900, 40, 9)], [0, -8, nb([[0, 1500], [.3, 300]], .22, .7, 7, 5)]], .9) * db(g)
hz = lambda *m: [440 * 2 ** ((x - 69) / 12) for x in m]
def glow(notes, sec, top=3200, g=0): s = sec; return st(svf(sum(ssaw(f, s, 5, 9, i + 1) for i, f in enumerate(hz(*notes))), cv([[0, top], [s, 500]], s), .8) * cv([[0, .2], [.05, 1], [s * .5, .5], [s, .003]], s), 13, .6) * db(g)
@S('win', 3.6, 'normal', 0, 4)
def f(v): y = put([[0, 0, mat('win', v, 1.8, cut=.01, sec=3.4)], *[[t, -6, st(bell(f, .6, .8, 2., 1.2), 7, .4)] for t, f in zip((0, .108, .228, .348), hz(72, 77, 81, 84))], [.488, -3, chime(hz(77, 81, 84, 89, 93), 1.7, 2., 1.4)], [.488, -4, taiko()], [.488, -7, glow((65, 69, 72, 77), 2.4)], [.488, -9, nb([[0, 12000], [1.4, 7000]], 1.2, .6, 5, 6, .002, m='hp')], [.5, -13, twinkle_f(1.9, 34, 5)]], 3.6); return out(echo(y, .18, 2, .2, (1500, 10000)), 3.6, 1.8, .15, 9000)
F5 = [0, 2, 4, 7, 9]; nf = lambda i, root=349.23: root * 2 ** ((F5[i % 5] + 12 * (i // 5)) / 12)
def twinkle_f(sec, n, seed=5, lo=12, hi=22): return grains(sec, np.sort(G(seed).random(n)) ** .9 * (sec - .1), lambda q: bell(nf(int(q.integers(lo, hi))), .22, .26, 2.76, 1.2), seed) * fade(sec, 14)
@S('lose', 3.2, 'light', 0, 3)
def f(v): y = put([[0, 0, mat('lose', v, 1.8, cut=.01, sec=3)], [0, -5, glow((53, 56, 60, 65), 1.5, 2200)], [.69, -4, glow((48, 53, 56, 60), 2.3, 1700)], [.69, -5, taiko(0, .8, 1.3)], [0, -9, st(fm(cv([[0, 698], [.6, 698], [.7, 523], [2.2, 520]], 2.2), 2., cv([[0, 1.2], [2.2, .1]], 2.2)) * cv([[0, .02], [.03, 1], [.6, .4], [.72, .8], [2.2, .003]], 2.2), 9, .5)]], 3.2); return out(y, 3.2, 1.8, .16, 5000)
@S('boss_intro', 5., 'final', 1.6, 5)
def f(v):
    p = 1.6; s = p - .1; b = 2.8; br = svf(ssaw(cv([[0, 92], [.1, 87.3], [b, 87.3]], b), n=7, cents=24) + .8 * ssaw(130.8, b, 7, 24, 2) + .6 * ssaw(174.6, b, 5, 24, 3) + .4 * ssaw(207.7, b, 5, 20, 4), cv([[0, 600], [.08, 5200], [.6, 1500], [b, 280]], b), 1.4) * ad(b, .004, 2.5)
    y = put([[0, -7, mat('boss_intro', v, 2., 'gong drum boom second metal', sec=s)], [0, -4, st(suck(s, 200, 6500, 4, 1.8), 11, .6)], *[[t, -9 + 5 * t, taiko(0, .8)] for t in (.1, .55, .95, 1.25)], [p, -2, tick(3, 3000, 5)], [p, 0, st(mbsat(sat(br, 10), (5, 13, 8), (-5, 1, 1)), 13, .5)], [p, -3, taiko(0, .7, 1.5)], [p, -3, blast(1.4, 9000, 3200, 800, 200, 1.1, 14, 5)], [p, -3, mat('boss_intro', v, 1.9, 'rise air heart', cut=1.599, sec=3.)], [p + .05, -8, roll(2.8, 5, 420)], *[[p + .75 + i * .5, -9 - i * 2, taiko(0, .75, 1.2)] for i in range(3)]], 5.); return hole(out(y, 5., 2.4, .16, 4500, 200), s, p)
@S('round_start', 2.2, 'heavy', .49, 5)
def f(v): p = .49; y = put([[0, -2, mat('round_start', v, 2., cut=.01, sec=2.)], *[[i * .16, -5 + i, taiko(0, 1.25 - .1 * i, .6)] for i in range(3)], [p, 0, taiko(0, .85, 1.2)], [p, -4, blast(.7, 10000, 3600, 1000, 300, .5, 12, 5)], [p, -4, glow((53, 60, 65, 72), 1.5, 5200)], [p, -6, chime(hz(84, 89), 1.1, 1.41, 2.)], [p, -5, steel(700, 6800, 24, 1.3, 6)]], 2.2); return out(y, 2.2, 1.5, .14, 7000)
@S('danger_near', 3.4, 'light', 0, 3)
def f(v):
    s = 3.; t = np.arange(N(s)) / R; e = cv([[0, .05], [2.6, 1], [s, .01]], s); st_ = svf(ssaw(cv([[0, 87.3], [s, 92.5]], s), n=7, cents=30) + .7 * ssaw(130.8, s, 5, 30, 2), 380 + 900 * e, 2) * (.75 + .25 * np.sin(T * (6 + 5 * t / s) * t)) * e
    y = put([[0, 0, mat('danger_near', v, 2., 'heart', sec=3.)], [0, -3, st(sat(st_, 8), 11, .5)], [0, -13, st(fm(np.full(N(s), 1244.5), 1.41, 1.2) * e, 9, .7)]] + [h for i, a in enumerate((.1, .72, 1.27, 1.75, 2.18)) for h in heart(a, -8 + 1.6 * i)], 3.4); return out(y, 3.4, 1.2, .13, 4000, 200)
@S('discovery', 3.2, 'light', .02, 2)
def f(v): y = put([[.01, 0, mat('discovery', v, 1.9, cut=.0, sec=3.)], [.1, -4, chime(hz(74, 79, 81, 86, 91), 1.5, 2., 1.1, .07)], [0, -6, glow((55, 62, 67, 74), 2.8, 3000)], [0, -10, air(2.6, .5, [[0, 2600], [.5, 8500], [2.6, 5000]], .8, 4)], [.35, -11, twinkle_f(2.2, 38, 6)]], 3.2); return pad(shim(echo(y, .18, 3, .28, (1500, 10000)), 1.7, .12), 3.2) * np.interp(np.arange(N(3.2)) / R, [0, 2.2, 3.2], [1, 1, .03])[:, None]
@S('night_falls', 4., 'quiet', .02, 2)
def f(v): y = put([[.01, 0, mat('night_falls', v, 1.9, cut=.0, sec=3.8)], [.0, -5, glow((53, 60, 65, 68), 3.6, 1500)], [.5, -7, chime(hz(72, 68), 1.6, 2., .8, .5)], [0, -12, air(3.6, 1.2, [[0, 900], [1.2, 2400], [3.6, 700]], .7, 4, kind=pink)], [.9, -17, grains(2.8, np.arange(0, 2.6, .37), lambda q: svf(white(.12, int(q.integers(999))), 5200, 14, 'bp') * np.hanning(N(.12)) * (np.sin(T * 34 * np.arange(N(.12)) / R) > 0), 5)]], 4.); return out(y, 4., 2.2, .18, 6000)
@S('day_begins', 3.8, 'quiet', .03, 2)
def f(v): y = put([[.0, 0, mat('day_begins', v, 1.9, cut=.0, sec=3.6)], [0, -5, glow((53, 60, 65, 69, 72), 3.4, 2600)], [.5, -5, chime(hz(72, 77, 81, 84), 1.5, 2., 1., .08)], [0, -11, air(3.2, .9, [[0, 1500], [.9, 6500], [3.2, 4200]], .7, 4)], [.8, -13, twinkle_f(2.4, 24, 6)]], 3.8); return out(echo(y, .2, 2, .22, (1500, 9000)), 3.8, 2., .18, 9000)
