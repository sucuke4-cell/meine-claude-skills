"""Sand, gravity and holy light in full length (Forces.luau): every moment of Forces.TIMES has its own sound.
sand = millions of grains, no tone at all: it runs, swallows, is still, bursts and rains | gravity = pitch is weight: everything glides up, falls two octaves, turns faster and faster, nothing, back
light = feathers (many soft flaps), blows into a pillow, five spears of glass and stone, voices, something low that is drawn out of him
Hits, cracks and the ground come from the user's own recordings (own.py)."""
from .base import *
from .kinds import swish
from .arts import puff, flaps, turning, vowel, P
from .own import own, bang, snap, thunder
from .bolts import soft, ramp_
from .veils import gate, thud, swell, rustle
def pour(sec, seed, f, e, grain=70, d=5):      # running sand: noise through a moving filter, broken into single grains so that it never sounds like wind
    n = N(sec); w = white(sec, seed); g = np.clip(.45 + flt(white(sec, seed + 9), grain, 'lp') / .05 * .55, .05, 2.4); hi = np.clip(flt(white(sec, seed + 5), 900, 'lp') / .16, 0, 3) ** 1.5
    c = cv(f, sec); y = svf(w, c, .8, 'bp') * g + .55 * svf(white(sec, seed + 3), np.minimum(c * 2.4, 9000), 1.1, 'bp') * hi
    return st(sat(y * cv(e, sec), d), 13, .8)
run = lambda t0, t1, step, seed, g=-9: [[t, g - 1.5 * (i % 2), put([[0, 0, nb([[0, 900], [.05, 420]], .09, .8, 9, seed + i)], [.01, -4, pour(.16, seed + 40 + i, [[0, 2600], [.16, 1100]], [[0, 1], [.16, 0]])]], .2), (.35, .15)[i % 2]] for i, t in enumerate(np.arange(t0, t1, step))]      # steps in loose sand

@S('force_sand', 5.2, 'heavy', 2.66, 5, 2, 'foot and palm hit the sand, a ridge races away, the ground opens and runs down in a circle, he is swallowed, stillness, single grains jump, the desert throws him out, it rains sand, dust is clapped from two hands', 'forces')
def f(v):
    A, B, U, O, L_ = .30, .80, 2.18, 2.66, 3.62; w = va(v, .05)
    y = put(run(.0, 1.7, .17, 3 + v, -13) + [[A, -4, thud(v, w), -.4], [A, -6, own('snap', v, .6, sec=.12, lp=3000, drive=4), -.4], [A, -5, puff(v, 1500, .4), -.4],
      [A, -2, roll(.62, 5 + v, 420, 26, 2., .05)], [A + .02, -1, ramp_(pour(.62, 7 + v, [[0, 900], [.5, 2300 * w], [.62, 1100]], [[0, .3], [.45, 1.2], [.62, .1]]), [[0, .7], [.62, 1]])],
      [B, -2, puff(v + 2, 1300, .5), .2], [B, -3, body(150 * w, 60, .04, .25, 12, .5), .2],
      [B, 0, pour(1.42, 11 + v, [[0, 1500], [.5, 1900 * w], [1.1, 1200], [1.42, 480]], [[0, .4], [.2, 1], [1.2, 1.15], [1.42, .2]], 55)], [B, -4, turning(1.4, 3 + v, [[0, 900], [1., 700], [1.4, 260]], [[0, 1.1], [1.4, 3.4]], .8, 1.6) * cv([[0, .2], [.3, 1], [1.25, 1], [1.4, 0]], 1.4)[:, None]], [B + .1, -8, roll(1.28, 8 + v, 260, 12, 4., .2)]]
      + [[1.72 + .10 * i, -9 + i, body((210 - 32 * i) * w, 70, .02, .10, 12, .5), .2] for i in range(4)]      # he goes down step by step
      + [[U - .22, -5, suck(.22, 2600, 260, 7 + v, 1.8, 0)], [U, -1, body(120 * w, 42, .05, .34, 13, .6)], [U, -4, puff(v + 5, 700, .5)], [U + .10, -21, pour(.36, 31 + v, [[0, 3800], [.36, 5200]], [[0, .3], [.1, .5], [.36, .1]], 30)]]
      + [[2.40 + d, -17 + 2 * i, own('snap', v + i, 1.5 + .1 * i, sec=.05, lp=6000, hp=700), (-.3, .4, -.1, .3)[i % 4]] for i, d in enumerate((0, .07, .12, .155, .18))]      # single grains jump, faster and faster
      + [[O, 0, tick(v + 1, 2600, 6)], [O, 2, bang(v + 1, .92)], [O, -1, body(180 * w, 44, .06, .6, 15, .7)], [O, 1, nb([[0, 5600], [.08, 2300], [.4, 800], [.9, 300]], .8, .8, 13, 15 + v)], [O, 1, pour(1.05, 17 + v, [[0, 1200], [.12, 4600 * w], [.5, 2600], [1.05, 1500]], [[0, .3], [.06, 1.3], [.45, 1], [1.05, .3]], 110, 8)], [O + .05, -5, roll(1.6, 9 + v, 400, 12, 1.8, .05)],
      [O + .42, -4, pour(1.75, 21 + v, [[0, 3600], [.5, 4800], [1.75, 6500]], [[0, 0], [.3, 1], [.8, .7], [1.75, 0]], 45), .1], [O + .75, -7, puff(v + 8, 900, .7)],      # it rains sand
      [L_, -1, thud(v, w), .5], [L_, -4, puff(v + 6, 1300, .5), .5], [L_ + .22, -9, thud(v + 1, 1.15), .6], [L_ + .1, -10, debris(.8, 14, 5 + v, 500, 2100), .3]]
      + [[t + d, -11 - i - 3 * j, nb([[0, 1500], [.05, 800]], .07, 1.3, 8, 71 + i + j, .004), -.4] for i, t in enumerate((4.12, 4.42, 4.72)) for j, d in enumerate((0, .011, .024))] + [[t + .01, -9 - i, swell(puff(v + 9 + i, 1900, .3), .03), -.4] for i, t in enumerate((4.12, 4.42, 4.72))], 5.2)
    y = soft(out(y, 5.2, .7, .08, 7000, 150), .7); return gate(y, O - .03, O)

@S('force_gravity', 5.3, 'heavy', 3.26, 5, 2, 'a palm turns up and everything grows light and glides upward, the palm turns down and it all falls, the floor breaks twice, a black hole winds up faster and faster, nothing at all, everything comes back', 'forces')
def f(v):
    A, H, C, Q, O, L_ = .34, 1.44, 2.14, 3.02, 3.26, 3.98; w = va(v, .05); D_ = Q - C; n = np.arange(N(D_)) / R
    glide = lambda f0, f1, s, seed: st(sum(sine(cv([[0, f0 * m], [s, f1 * m]], s) * (1 + .004 * np.sin(np.arange(N(s)) / R * (17 + 5 * m)))) * a for m, a in ((1, .6), (2.01, .5), (3.02, .28), (5.4, .12))) * cv([[0, 0], [.25, .8], [s - .06, 1], [s, 0]], s), 13, .9)      # glass that slides upward: saws sound like an engine here
    stones = [[A + .05 + .10 * i, -15 + (i % 3), st(modal(.35, np.array([1., 1.63, 2.41]) * (420 + 95 * i) * w, [.28, .2, .12], [1, .6, .4]), 7, .5) * 1., (-.6, .4, -.2, .7, 0)[i % 5]] for i in range(10)]
    y = put([[0, -12, swish(v, 1, 1500, .34, .2, 1.)]] + run(.0, .36, .17, 23 + v, -11) + [[A - .04, -6, ramp_(air(.5, .2, [[0, 300], [.2, 1100], [.5, 2600 * w]], 1.5, 3 + v), [[0, 1], [.5, .5]])], [A, -10, glide(110 * w, 330 * w, 1.02, 5)], [A, -13, glide(165 * w, 495 * w, 1.02, 6)], [A, -14, turning(1.05, 9 + v, [[0, 800], [1.05, 3400]], [[0, .8], [1.05, 1.6]], .8, 2.) * cv([[0, 0], [.4, 1], [1.05, .6]], 1.05)[:, None]]] + stones
      + [[.5 + .15 * i, -17, own('snap', v + i, .8, sec=.05, lp=1500), .4] for i in range(6)]      # his legs still run, they meet nothing
      + [[H - .10, -5, swish(v + 1, 1, 2600, .16, .09, 1.)], [H, -2, st(chirp(620, 52, .30, .7), 8, .4)], [H, 0, tick(v, 2100, 6)], [H, 1, bang(v + 2, .84)], [H, 0, body(170 * w, 36, .06, .7, 16, .8)], [H, 0, mat('stone_break', v, 2.2, cut=.01, sec=.7)], [H + .02, -3, debris(.6, 26, 5 + v, 420, 2600)], [H + .03, -8, st(sat(ssaw(cv([[0, 62], [.6, 46]], .62), n=5, cents=22) * cv([[0, 1], [.5, .7], [.62, 0]], .62), 12), 9, .4)],
      [H + .54, -3, bang(v + 3, .74)], [H + .54, -3, body(140 * w, 34, .05, .4, 15, .7)], [H + .54, -4, mat('stone_break', v + 1, 2., cut=.01, sec=.5)],
      [C - .05, -3, swell(st(sat(svf(pink(D_ + .05, 7 + v), cv([[0, 180], [.5, 460], [D_ + .05, 2700 * w]], D_ + .05), 4, 'bp') * cv([[0, .3], [D_ * .7, .9], [D_ + .05, 1.3]], D_ + .05), 9), 12, .8), .1)], [C, 0, turning(D_, 12 + v, [[0, 300], [.5, 800], [D_, 3400 * w]], [[0, 1.6], [.5, 4.5], [D_, 13.]], .9, 2.4) * cv([[0, .4], [.4, 1], [D_, 1.4]], D_)[:, None]],
      [C, -5, st(suck(D_, 160, 5200, 4 + v, 2.2, 0), 13, .8)], [C, -6, air(D_, D_ - .03, [[0, 500], [.5, 1500], [D_, 6200]], .7, 33 + v, wd=.9)], [C, -10, st(sine(cv([[0, 330], [.3, 390], [D_, 1500]], D_)) * cv([[0, 0], [.3, .3], [D_, .9]], D_), 9, .8)]]
      + [[C + .16 + .11 * i, -9 + i, own('snap', v + i, .6 + .12 * i, sec=.08, drive=4), (-.6, .6)[i % 2]] for i in range(6)]      # stones fly in and are torn
      + [[Q - .03, -6, st(chirp(2400, 90, .05, .5))], [O, 1, tick(v + 2, 2300, 6)], [O, 3, bang(v + 1, .80)], [O, 0, body(190 * w, 34, .07, .9, 15, .8)], [O, 2, nb([[0, 6800], [.07, 2700], [.35, 900], [1.1, 240]], .9, .8, 14, 19 + v)], [O + .01, -7, st(modal(1.6, np.array([82.4, 123.6, 220, 349]) * 2 * w, [1.5, 1.2, .8, .5], [1, .7, .5, .3]), 11, .7)], [O + .05, -5, flt(thunder(v, 500, 2000, 1.9, 1000), 1700, 'lp')], [O + .30, -7, debris(1.1, 34, 13 + v, 480, 3000)],
      [L_, -3, thud(v, w), .6], [L_ + .24, -11, thud(v + 1, 1.15), .6], [4.5, -20, rustle(.7, 24, 5 + v), .2]], 5.3)
    y = soft(out(y, 5.3, 1.5, .11, 5600, 140), .8); return gate(y, Q, O)

@S('force_light', 5.5, 'heavy', 1.26, 5, 2, 'feathers close, two blows sink into them, the wings burst open, slow heavy wing beats, the sky opens, five spears of light, voices and light, something low is drawn out of him and burns, the last feathers', 'forces')
def f(v):
    C, B, O, G_, SP, M_, F_ = .30, (.62, .98), 1.26, 1.86, (2.16, 2.28, 2.40, 2.52, 2.64), 2.98, 3.72; w = va(v, .04)
    feathers = lambda sec, n, seed, f0=1700: grains(sec, np.sort(G(seed).random(n)) ** .9 * (sec - .1), lambda q: svf(white(.09, int(q.integers(1e6))), cv([[0, f0 * q.uniform(.7, 1.5)], [.03, f0 * .6], [.09, f0 * .3]], .09), 1.1, 'bp') * ad(.09, .012, .06), seed)
    beat = lambda seed, g=1.: put([[0, -4, air(.55, .16, [[0, 260], [.16, 900 * g], [.55, 260]], .8, seed, wd=.8)], [.05, -6, feathers(.42, 30, seed + 1, 1500 * g)], [.12, -8, body(105 * g, 52, .06, .16, 10, .5)]], .6)
    chord = [(note(-21), .8), (note(-9), 1), (note(-2), .9), (note(3), .8), (note(7), .7), (note(10), .5), (note(15), .3)]
    y = put(run(.0, .5, .19, 43 + v, -14) + [[.02, -5, beat(5 + v, 1.2), -.2], [C - .10, -7, feathers(.40, 36, 9 + v, 2300), -.2], [C, -13, chime([note(3), note(10)], .9, 2., .6), -.2]]
      + [q for i, t in enumerate(B) for q in ([t - .12, -11, swish(v + i, 1, 1900, .18, .11, 1.), .3], [t, -2 + i, own('bang', v + i, .7 + .06 * i, t60=.22, lp=1900, drive=5), .1], [t, -4 + i, body(170 * w, 64, .03, .16, 12, .5), .1], [t, -5, feathers(.26, 26, 15 + v + i, 2100)], [t + .005, -9 + i, chime([note(7 + 3 * i), note(14 + 3 * i)], .7, 2.4, .9), .1])]
      + [[O - .17, -7, suck(.15, 300, 2800, 7 + v, 1.5, 0)], [O, 0, tick(v, 2500, 5)], [O, 1, bang(v + 2, .98)], [O, -2, body(180 * w, 52, .05, .45, 14, .6)], [O, 1, nb([[0, 5200], [.1, 2400], [.45, 800], [.9, 300]], .7, .8, 11, 9 + v)], [O, -2, beat(21 + v, 1.5)], [O + .01, -5, feathers(.8, 70, 23 + v, 2600)], [O + .02, -6, chime(P(-2, 3, 7, 10), 1.6, 2., .9, .01)], [O + .06, -9, pour(.5, 5 + v, [[0, 2400], [.5, 900]], [[0, 1], [.5, 0]], 60), .5]]
      + [[t, -8 - i % 2, beat(31 + v + i, 1.), -.35] for i, t in enumerate((1.56, 1.98, 2.60, 3.62, 4.28))]
      + [[G_ - .1, -9, vowel(1.5, [(f, a * .7) for f, a in chord[1:5]], 5 + v)], [G_, -13, flt(thunder(v + 1, 900, 2600, 1.6, 900), 900, 'lp')], [G_, -15, air(1.1, .8, [[0, 1800], [.8, 5200], [1.1, 3000]], .8, 13 + v)]]
      + [q for i, t in enumerate(SP) for q in ([t - .10, -9, air(.13, .10, [[0, 6200], [.10, 2300], [.13, 1500]], 1.6, 41 + i), (-.5, .5, -.25, .6, 0)[i]], [t, -4, own('snap', v + i, .75 + .05 * i, sec=.12, drive=5), (-.5, .5, -.25, .6, 0)[i]], [t, -7, body((230 - 14 * i) * w, 80, .02, .09, 12, .5)], [t + .004, -6, chime([note((3, 7, 10, 14, 15)[i]) * m for m in (1, 1.5, 2.76)], .95, 2.4, 1.1), (-.5, .5, -.25, .6, 0)[i]])]
      + [[M_ - .20, -8, suck(.19, 400, 4200, 9 + v, 1.5, 0)], [M_, 0, vowel(2.3, chord, 3 + v)], [M_, -3, chime(P(-9, -2, 3, 7, 10, 15), 2.3, 2., .9, .012)], [M_, -3, body(130 * w, 46, .06, .6, 12, .6)], [M_, -4, air(1.3, .10, [[0, 900], [.10, 4200], [1.3, 1800]], .7, 19 + v)],
      [M_ + .10, -4, st(sat(svf(ssaw(cv([[0, 58], [.45, 92], [.8, 190]], .8), n=5, cents=40), cv([[0, 420], [.4, 900], [.8, 1900]], .8), 3) * (1 + .5 * np.sin(np.arange(N(.8)) / R * 170)) * cv([[0, 0], [.2, 1], [.6, .9], [.8, 0]], .8), 9), 10, .7), .4], [F_ - .10, -7, fire(.7, 7 + v, .5), .4],
      [F_ + .22, -7, thud(v, 1.1 * w), .4], [F_ + .1, -18, twinkle(1.4, 11, 10, 20, 3 + v, .3)], [4.48, -14, thud(v + 1, 1.4), -.3], [4.62, -11, feathers(.7, 30, 51 + v, 1900), -.2]], 5.5)
    y = soft(out(y, 5.5, 1.9, .16, 8000, 160), .9); return gate(y, O - .02, O)
