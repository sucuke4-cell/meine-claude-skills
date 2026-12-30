"""The last note (Orchestra.luau): a very short piece of our own for a real orchestra (CC0 recordings, VSCO 2 CE through shared/orchestra.py), written on the blows of the baton, with our own body, air and floor under it.
Beat 1 strings, beat 2 horns, beat 3 kettle drum and floor, beat 4 harp strings; then D minor climbs over a held bass, 90 ms of nothing, D major with cymbals and gong, cut off with the fist. A thud, and a triangle."""
from .base import *
from .own import own, bang
from .bolts import soft, ramp_, hole
from .puppet import pluck, clack, two, nn
def _score(v):
    from orchestra import S
    S.seed(40 + v); B1, B2, B3, B4, H, CL, CUT = .72, 1.16, 1.60, 2.04, 2.40, 3.62, 4.32; L = .035   # L: a bow needs a moment before it speaks
    ev = [(B1 - L, i, p, .30, vel, pan) for i, p, vel, pan in (('violins_spic', 'D5', .95, -.4), ('violins_spic', 'A4', .9, -.2), ('violins_pizz', 'D5', .9, -.3), ('cellos_spic', 'D3', .95, .3), ('contrabass_pizz', 'D2', .9, .2))]
    ev += [(B1 + .22 - L, 'violins_spic', p, .18, .5, -.3) for p in ('F5',)] + [(B1 + .33 - L, 'violins_spic', p, .18, .6, -.3) for p in ('A5',)]
    ev += [(B2 - L, i, p, .34, vel, pan) for i, p, vel, pan in (('trumpet', 'D5', .85, .1), ('trumpet', 'F4', .8, .2), ('horn', 'Bb3', .9, -.2), ('trombone', 'Bb2', .85, .3))]
    ev += [(B3, 'timpani', 'D3', .8, 1., .1), (B3, 'bass_drum', None, None, .9, 0), (B3 - L, 'contrabass_pizz', 'D2', .4, .8, 0), (B3 + .22, 'timpani', 'A2', .2, .5, .1), (B3 + .33, 'timpani', 'A2', .2, .6, .1)]
    up = CL - .10 - H
    ev += [dict(t=H - .1, inst=i, pitch=p, dur=up + .05, vel=vel, pan=pan, attack=.35, release=.03) for i, p, vel, pan in (('contrabass', 'A2', .6, .1), ('cellos', 'A3', .6, .3), ('violins_trem', 'A5', .55, -.4), ('violins_trem', 'C#5', .5, -.2))]
    ev += [dict(t=H + .24 * k_, inst=i, pitch=p, dur=max(.26, up - .24 * k_), vel=.55 + .08 * k_, pan=pan, release=.03) for k_, (i, p, pan) in enumerate((('horn', 'A3', -.2), ('horn', 'C#4', -.2), ('trumpet', 'E4', .1), ('trumpet', 'G4', .2)))]
    ev += [(H + j * .061, 'timpani', 'A2', .1, .25 + .55 * (j / 18), .1) for j in range(18)] + [dict(t=H + .3, inst='snare', pitch='roll', dur=up - .3, vel=.5, pan=0, release=.02)]
    ev += [(H + .12 * j - L, 'violins_spic', p, .12, .45 + .05 * j, -.35) for j, p in enumerate(('A4', 'B4', 'C#5', 'D5', 'E5', 'F5', 'G5', 'A5', 'Bb5'))]
    long_ = CUT - CL + .02
    ev += [dict(t=CL - .01, inst=i, pitch=p, dur=long_, vel=vel, pan=pan, release=.07) for i, p, vel, pan in (('trumpet', 'D5', 1., .1), ('trumpet', 'A4', .95, .2), ('horn', 'F#4', 1., -.25), ('horn', 'D4', 1., -.15), ('trombone', 'D3', 1., .3), ('tuba', 'D2', .95, .2), ('violins', 'D6', .9, -.4), ('violins', 'F#5', .9, -.3), ('cellos', 'D3', .9, .3), ('contrabass', 'D2', .9, .1))]
    ev += [(CL, 'crash', None, None, 1., -.2), (CL, 'crash', None, None, .9, .3), (CL, 'gong', None, None, .7, 0), (CL, 'timpani', 'D3', .7, 1., .1), (CL, 'bass_drum', None, None, 1., 0)]
    x = S.render(ev, dur=6.2); e = np.ones(len(x)); t = np.arange(len(x)) / R; e[(t > CL - .10) & (t < CL - .004)] = 0; k_ = (t >= CUT) ; e[k_] = 10 ** (-3 * (t[k_] - CUT) / .16); x = x * e[:, None]; x = S.room(x, size=.72, mix=.22); x = x[:N(6.2)]; return x / (np.abs(x).max() + 1e-9)
_bank = {}
def triangle(v): r = 2380 * np.array([1, 1.47, 2.09, 2.56, 3.39, 4.08]); return put([[0, 0, st(modal(1.0, r, [.9, .8, .62, .5, .35, .25], [1, .8, .7, .5, .4, .3]), 5, .5)], [0, -9, tick(v, 6200, 3)]], 1.)
@S('last_note', 6.1, 'heavy', 3.62, 5, 2, 'an orchestra of light: strings, horns, kettle drum, harp on four beats, a climb, a breath, two cymbals and everybody, cut off, a thud, a triangle', 'orchestra')
def f(v):
    if v not in _bank: _bank[v] = _score(v)
    w = va(v, .03); B1, B2, B3, B4, CL, CUT, DOWN, TING = .72, 1.16, 1.60, 2.04, 3.62, 4.32, 4.70, 5.34
    harp = [[B4 - .06 + .026 * i, -7 + .3 * i, pluck(nn(m), .9, v + i, 5200), -.4 + .1 * i] for i, m in enumerate((62, 65, 69, 74, 77, 81, 86, 89, 93))]
    sw = [[a, g, own('whip', v + i, pt, sec=.16), p] for i, (a, g, pt, p) in enumerate(((.50, -14, 1.5, -.4), (B1 - .07, -7, 1.2, -.2), (1.02, -13, 1.5, -.3), (B2 - .07, -8, 1.15, .1), (1.46, -12, 1.4, -.3), (B4 - .1, -10, 1.7, -.3), (3.42, -13, 1.2, -.4)))]
    y = put([[a, g, two(x), *p] for a, g, x, *p in [[0, 2, _bank[v]], *sw,
      [B1, -4, own('snap', v, .95), .3], [B1, -5, body(170 * w, 70, .03, .16, 10, .4), .3], [B2, -5, blast(.3, 5200, 1500, 500, 260, .20, 6, 3 + v), .3], [B2, -6, body(150 * w, 62, .04, .2, 11, .4), .3],
      [B3 - .13, -9, air(.13, .125, [[0, 600], [.13, 3200]], .9, 4 + v), .2], [B3, 0, bang(v, .95), .2], [B3, -2, body(118 * w, 42, .06, .45, 14, .6), .2], [B3 + .03, -9, debris(.6, 22, 6 + v, 500, 3200), .2], *harp, [B4, -8, own('snap', v + 1, 1.3), .3],
      [2.62, -11, air(.9, .85, [[0, 300], [.9, 2600]], 1.0, 9 + v)], [2.62, -10, steel(1400, 6200, 5, .5, 5 + v)], [CL - .30, -13, tick(v, 7000, 4), -.3], [CL - .25, -14, tick(v + 1, 7600, 4), .3],
      [CL, 1, bang(v + 1, 1.2)], [CL, 0, body(140 * w, 38, .06, .8, 15, .7)], [CL, -3, steel(1900, 9500, 14, .7, 8 + v)], [CL + .01, -5, blast(.9, 9000, 2600, 700, 180, .6, 10, 7 + v)], [CL + .06, -11, debris(.9, 26, 8 + v, 400, 3000)],
      [CUT - .05, -9, own('whip', v + 2, 1.0, sec=.12), -.4], [CUT, -9, own('snap', v + 2, .7, sec=.1, lp=3000), -.4],
      [DOWN, -3, own('bang', v + 3, .8, sec=.35, lp=3400), .35], [DOWN, -3, body(120 * w, 46, .04, .28, 12, .5), .35], [DOWN + .1, -12, own('bang', v + 4, 1.1, sec=.12, lp=2400), .4], [TING, -5, triangle(v), .35]]], 6.1)
    y = soft(out(y, 6.1, .9, .13, 5600, 200), .75); return hole(y, CL - .07, CL)
