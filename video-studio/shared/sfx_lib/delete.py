"""Delete (Delete.luau): a machine that takes things apart. Three worlds that never mix: the window (dry clicks, two soft notes, no room), the blocks (short wooden and stony ticks, each one a little body, own tuned pitch),
the hole (a low hum that grows with the bar). Every lag repeats the same 40 ms of sound three times, like a player that hangs. At 99 % nearly everything stops. Undo is the same sound run backwards, and one block falls on a head."""
from .base import *
from .own import own, snap, bang
from .bolts import soft, ramp_, hole
from .puppet import two, nn, tine
def click(v, f=1900): return put([[0, 0, tick(v, f, 4)], [.055, -7, tick(v + 1, f * 1.35, 4)], [0, -9, own('snap', v, 1.3, sec=.05, lp=6000)]], .16)
def note(m, sec, v=0, sq=.35):   # the voice of the window: a soft square, filtered, short
    f = 440 * 2 ** ((m - 69) / 12); t = np.arange(N(sec)) / R; x = np.sin(T * f * t) + sq * np.sin(3 * T * f * t) / 3 + sq * .5 * np.sin(5 * T * f * t) / 5; return x * ad(sec, .003, sec * .8)
def cube(v, f, sec=.09): return put([[0, 0, two(np.sin(T * np.cumsum(cv([[0, f * 1.25], [.012, f], [sec, f * .9]], sec)) / R) * ad(sec, .0006, sec * .5))], [0, -7, nb([[0, f * 3.1], [sec * .5, f * 2.2]], sec * .5, 1.6, 8, 40 + v)]], sec)   # a little block lets go
def hang(x, n, every): m = N(every); a = x[:m] * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 40)[:, None]; return np.concatenate([a] * n)
BAR = [(1.50, 0), (1.70, .13), (1.86, .14), (1.94, .32), (2.12, .36), (2.26, .37), (2.34, .56), (2.50, .60), (2.62, .61), (2.70, .80), (2.84, .86), (2.95, .99)]
@S('delete_file', 6.3, 'heavy', 3.52, 5, 2, 'a click, a frame snaps shut, a window opens with two notes, blocks let go in jerks, lag repeats, 99 percent hangs, all sucked into one point, nothing, a blinking tick, undo runs backwards, one block falls on a head', 'delete')
def f(v):
    CK, ASK, YES, HG, GO, UN, BA, BO = .62, .95, 1.42, 2.95, 3.42, 4.10, 4.66, 5.34; g = G(70 + v); w = va(v, .03)
    q = np.sort(g.random(74)) * .97; at_ = np.interp(q, [b for _, b in BAR], [a for a, _ in BAR]); sc = [0, 3, 5, 7, 10]
    blocks_ = [[t, -15 + 7 * a + 3 * g.random(), cube(v + i, 210 * 2 ** ((sc[int(g.integers(5))] + 12 * int(g.integers(0, 3))) / 12) * w, .07 + .06 * g.random()), 1.3 * g.random() - .5] for i, (t, a) in enumerate(zip(at_, q))]
    back = [[UN + .03 + .42 * a, -13 + 5 * a, cube(v + 90 + i, 260 * 2 ** ((sc[i % 5] + 12 * (i // 14)) / 12), .06), 1.2 * g.random() - .5] for i, a in enumerate(np.sort(g.random(40)))]
    lag = []
    for i, t in enumerate((1.86, 2.26, 2.62)): s = put([[0, 0, own('snap', v + i, .7, drive=6, sec=.06)], [0, -2, cube(v + i, 330 + 60 * i, .05)], [0, -6, two(note(62 + 5 * i, .05, sq=1.))]], .06); lag += [[t, -3, hang(s, 4, .042), .3 * (-1) ** i], [t, -6, body(120, 58, .03, .14, 10, .3)], [t + .02, -7, debris(.35, 14, 30 + i + v, 700, 3600)]]
    hum = two(flt(np.sin(T * np.cumsum(cv([[0, 44], [1.4, 58], [1.9, 88]], 1.9)) / R) + .5 * np.sin(2 * T * np.cumsum(cv([[0, 44.4], [1.4, 58.7], [1.9, 89]], 1.9)) / R), 400, 'lp')) * cv([[0, .02], [1.0, .5], [1.46, 1], [1.50, .28], [1.86, .45], [1.9, .02]], 1.9)[:, None]
    y = put([[a, d, two(x), *p] for a, d, x, *p in [[0, -36, air(6.2, 1., [[0, 900], [6.2, 700]], .7, 4 + v)],
      [.28, -13, air(.3, .22, [[0, 700], [.25, 3200], [.3, 2000]], 1.1, 6 + v)], [CK, -3, click(v)], [CK, -2, own('snap', v + 2, .8, drive=5)], [CK, -6, body(190, 82, .02, .10, 9, .3)], [CK + .01, -8, note(74, .22)], [CK + .07, -9, note(81, .30)], *[[CK + .05 + .03 * i, -16, tick(v + i, 2600 + 200 * i, 3), .5 * (-1) ** i] for i in range(6)],
      [ASK, -5, note(69, .30)], [ASK + .11, -5, note(76, .42)], [ASK - .01, -10, air(.18, .06, [[0, 500], [.08, 2400], [.18, 1500]], 1., 8 + v)], [YES, -1, click(v + 3, 1500)], [YES, -6, body(160, 90, .02, .09, 8, .3)], [YES + .03, -7, note(64, .20)],
      [YES + .10, -7, hum], *blocks_, *lag, *[[1.62 + .125 * i, -17, tick(v + i, 1200, 3)] for i in range(10)],
      [HG, -3, own('snap', v + 1, .55, drive=6)], [HG, -7, note(57, .30, sq=1.)], [HG + .06, -9, note(56, .34, sq=1.)], [3.14, -13, two(note(57, .05))], [3.18, -3, click(v + 5, 1300)], [3.29, -13, two(note(57, .05))],
      [GO - .16, -9, st(suck(.155, 300, 3000, 14 + v), 11, .6)], [GO, -1, click(v + 6, 1500)], [GO + .01, -2, st(suck(.085, 500, 6000, 15 + v), 11, .6)],
      [3.52, -1, bang(v + 1, .9)], [3.52, -3, body(170 * w, 36, .05, .36, 15, .8)], [3.52, -5, nb([[0, 9000], [.16, 700]], .20, 1.2, 9, 16 + v)], [3.52, -9, two(np.sin(T * np.cumsum(cv([[0, 5200], [.22, 180]], .24)) / R) * ad(.24, .001, .2))],
      *[[3.70 + .143 * i, -15, tick(v, 1700, 3)] for i in range(3)],
      [UN - .10, -8, air(.2, .10, [[0, 600], [.1, 3400], [.2, 1200]], 1.1, 17 + v)], [UN, -3, note(76, .22)], [UN + .09, -3, note(69, .2)], [UN + .18, -3, note(81, .45)], [UN, -4, body(70, 150, .10, .24, 9, .4)], *back, [UN + .04, -8, ramp_(debris(.5, 34, 18 + v, 800, 4200)[::-1], [[0, .2], [.45, 1], [.5, .3]])], [UN + .06, -9, air(.55, .5, [[0, 400], [.5, 3000], [.55, 1500]], 1., 19 + v)],
      [BA, 0, own('snap', v + 3, .7, drive=5)], [BA, -5, note(81, .2)], [BA + .10, -1, body(140 * w, 62, .02, .13, 10, .4)], [BA + .10, -5, own('bang', v + 2, 1.5, sec=.12, lp=1500)],
      [4.98, -14, body(180, 120, .01, .05, 5, .2)], [5.14, -14, body(190, 125, .01, .05, 5, .2)],
      [BO - .42, -15, two(np.sin(T * np.cumsum(cv([[0, 1500], [.41, 620]], .41)) / R) * cv([[0, .1], [.38, 1], [.41, 0]], .41))], [BO, 1, cube(v, 392, .16)], [BO, -2, own('snap', v, .9)], [BO + .01, -8, tine(nn(79), .5, v)], [BO + .40, -7, cube(v + 1, 330, .1)], [BO + .62, -11, cube(v + 2, 311, .08)],
      [5.96, -9, note(76, .10)], [6.02, -9, note(69, .14)]]], 6.3)
    e = np.maximum(flt(np.abs(y).max(1), 9, 'lp'), 1e-4); y = y * np.clip((e / .30) ** -.42, .5, 2.6)[:, None]   # the quiet clicks come up, the fall does not grow: many small sounds are else far below the one big one
    y = soft(out(y, 6.3, 1.0, .07, 5400, 150), .6); return hole(y, 3.495, 3.515)
