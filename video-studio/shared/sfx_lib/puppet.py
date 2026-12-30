"""Threads (Puppet.luau): an old theatre with a music box. The box plays a small waltz exactly on her beats, so the picture and the sound are one dance.
Everything on him sounds of wood, everything of hers is plucked, thin and close. Before the cut all threads sing one rising note, then there is nothing, then two fingers snap."""
from .base import *
from .own import own, snap, bang
from .arts import flaps
from .bolts import spit, soft, ramp_, hole
two = lambda y: y if y.ndim == 2 else np.stack([y, y], 1)
nn = lambda m: 440 * 2 ** ((m - 69) / 12)
def tine(m, t60=1.1, v=0): f = nn(m) * (1 + .0015 * G(int(m) + v).standard_normal()); return put([[0, 0, st(modal(t60 * 1.3, [f, f * 2.003, f * 5.42, f * 8.9], [t60, t60 * .5, .09, .04], [1, .22, .30, .10]), 5, .4)], [0, -26, tick(int(m) + v, 5200, 2)]], t60 * 1.3)   # a steel tooth: a clean tone, a glassy click at the start
def clack(v, f=520, g=0): g_ = G(900 + v); r = [f, f * 2.76, f * 4.1, f * 5.9]; return put([[0, 0, st(sat(modal(.16, np.array(r) * g_.uniform(.96, 1.04, 4), [.055, .035, .02, .012], [1, .6, .5, .3]), 5), 7, .4)], [0, -7, tick(v, 2100, 3)], [.012 + .01 * g_.random(), -9, st(modal(.1, [f * 1.3, f * 3.3], [.03, .02], [1, .5]), 7, .5)]], .2)   # two blocks of dry wood, they always touch twice
def pluck(f, t60=.35, v=0, br=6000):   # a thread under tension: a delay line that loses its highs
    n = N(t60 * 1.3); p = max(2, int(R / f)); y = np.zeros(n); y[:p] = flt(white((p + 2) / R, 60 + v)[:p], br, 'lp'); a = 10 ** (-3 * p / (t60 * R))
    for i in range(p, n, p): k = min(p, n - i); q = y[i - p:i]; y[i:i + k] = (a * (.5 * q + .5 * np.r_[q[-1], q[:-1]]))[:k]
    return st(sat(y / max(1e-6, np.abs(y).max()), 4), 8, .5)
def creak(sec, f0, f1, seed): g = G(seed); f = np.interp(np.arange(N(sec)), [0, N(sec)], [f0, f1]) * (1 + flt(g.standard_normal(N(sec)), 9, 'lp') * 6); ph = np.cumsum(f) / R; imp = np.diff(np.floor(ph), prepend=0.) * g.uniform(.6, 1, N(sec)); return st(sat(sum(svf(imp, h, 14, 'bp') * a for h, a in ((430, 1), (980, .7), (1750, .45), (2900, .25))) * 9, 5), 10, .4)   # old wood under load: stick and slip, never a tone
@S('thread_dance', 6.1, 'heavy', 4.22, 5, 2, 'ten threads whip out and wind round him, wood creaks, a music box plays a waltz and he clacks to it, needles ring and stitch, everything is pulled tight, silence, two fingers cut, wood clatters down', 'puppet')
def f(v):
    THROW, CATCH, LIFT, NEED, TIGHT, SN, HE = .52, .70, 1.04, 3.12, 3.90, 4.22, 4.62; B = (1.50, 1.78, 2.06, 2.34, 2.62, 2.90); PINS = (3.38, 3.46, 3.54, 3.62, 3.70); w = va(v, .03)
    low, top = (45, None, None, 41, None, None), ((69, 76), (72, 79), (76, 81), (68, 77), (74, 80), (77, 83))
    box = [q for i, b in enumerate(B) for q in ([b, 0, tine(top[i][0] + 12, 1.0, v), -.25], [b, -4, tine(top[i][1] + 12, .8, v), .3], [b, -4, tine(((57, 64), (60, 64), (60, 64), (56, 62), (59, 62), (59, 62))[i][0] + 12, .9, v), 0], [b + .14, -7, tine(top[i][1] + 12 + (0, 2, 0, -1, 1, 0)[i], .6, v), .4])]
    intro = [[t, g + 5, tine(m + 12, 1.0, v), p] for t, g, m, p in ((.06, -13, 69, -.3), (.20, -14, 71, .2), (.34, -13, 72, -.1), (1.10, -12, 76, .2), (1.24, -13, 74, -.2), (1.37, -12, 71, .1))]
    gear = [[t, -31, tick(int(t * 50) + v, 3400, 2), .1] for t in np.arange(.1, 4.0, .07)]                                             # the clockwork of the box
    dance = [q for i, b in enumerate(B) for q in ([b + .004, -1, clack(v + i, 470 + 60 * (i % 3)), (-.3, .3, -.1, .35, -.35, .2)[i]], [b + .045, -10, clack(v + 10 + i, 760), .3], [b - .02, -10, pluck(nn(52 + (0, 3, 7, 1, 5, 8)[i]) * 2, .4, v + i), -.4], [b, -8, body(150, 78, .02, .10, 9, .2)])]
    knock = [q for b, i in ((B[4], 0), (B[5], 1)) for q in ([b, -4, own('bang', v + i, 1.5, sec=.12, lp=5200)], [b, -5, body(210, 78, .02, .13, 13, .4)], [b, -5, clack(v + 30 + i, 340)])]
    y = put([[a, g, two(x), *p] for a, g, x, *p in [*intro, *gear, *box, [0, -30, air(5.6, 1., [[0, 500], [5.6, 420]], .7, 4 + v)],
      [.36, -13, st(suck(.155, 700, 5600, 4 + v), 9, .5)], *[[THROW + .012 * i, -9 + (i % 3), own('whip', v + i, 1.1 + .05 * i, sec=.16), -.6 + .06 * i] for i in range(10)], [THROW, -6, air(.34, .05, [[0, 1800], [.06, 5800], [.34, 2400]], 1.3, 11 + v, wd=.6)], [THROW, -9, snap(v, 1.2)],
      *[[CATCH + .02 * i, -8, pluck(nn(57 + 2 * i) * 2, .22, v + i), .3 - .06 * i] for i in range(8)], *[[CATCH + .05 * i, -13, flaps(.12, [0, .04], 7 + i + v, 2100), .3] for i in range(5)], [CATCH, -5, body(170 * w, 70, .025, .15, 12, .3)], [CATCH, -8, own('bang', v + 2, 1.3, sec=.14, lp=4200)],
      [.92, -7, creak(.55, 24, 46, 3 + v)], [LIFT, -6, air(.45, .1, [[0, 400], [.12, 1500], [.45, 500]], 1.0, 8 + v)], [LIFT + .02, -5, clack(v + 40, 390)], [LIFT + .09, -9, clack(v + 41, 610)], [LIFT, -9, body(98, 130, .05, .2, 8, .3)],
      *dance, *knock, *[[NEED - .06 + .045 * i, -12, chime([nn(93 + i * 2) * w], .5, 3.51, 1.0), -.5 + .25 * i] for i in range(5)], [NEED - .05, -14, steel(5200, 12500, 6, .30, 3 + v)],
      *[q for i, p in enumerate(PINS) for q in ([p, -5 + .5 * i, own('whip', v + i, 1.7 + .05 * i, sec=.09), -.4 + .2 * i], [p + .035, -4 + .5 * i, tick(v + i, 4600, 4)], [p + .035, -5, nb([[0, 5200], [.05, 1700]], .07, .9, 10, 6 + i + v)], [p + .04, -9, pluck(nn(62 + 2 * i) * 2, .3, v + i), .4 - .2 * i], [p + .035, -13, steel(4200, 9800, 4, .16, 20 + i + v)])],
      [3.66, -8, creak(.54, 40, 96, 9 + v)], [3.62, -12, ramp_(st(sum(sine(np.interp(np.arange(N(.585)), [0, N(.585)], [f_, f_ * 1.5])) for f_ in (nn(64), nn(64.2), nn(71), nn(71.15), nn(76.1))) / 5, 9, .7), [[0, 0], [.45, .8], [.585, 1]])], [TIGHT - .02, -9, ramp_(spit(.30, 30, 5 + v), [[0, .3], [.30, 1]])],
      [SN, 3, own('snap', v + 1, .95, drive=6)], [SN + .012, 1, own('snap', v + 3, 1.25, drive=5)], [SN, -2, tick(v + 5, 5200, 4)], [SN, -10, steel(2600, 9800, 9, .22, 5 + v)], *[[SN + .008 * i, -7, pluck(nn(74 - 3 * i) * 2, .16, v + 20 + i), -.6 + .13 * i] for i in range(10)], [SN + .02, -10, flaps(.4, [.02, .07, .12, .2, .3], 9 + v, 1600)],
      [SN + .10, -10, air(.3, .16, [[0, 900], [.3, 400]], 1., 9 + v)], [4.44, -4, bang(v + 3, .8)], [4.44, -4, body(156 * w, 46, .05, .45, 14, .7)], [4.44, -3, clack(v + 50, 300)], [HE, -4, clack(v + 51, 350)], [HE, -5, body(120, 58, .03, .2, 12, .4)], [4.86, -9, own('bang', v + 6, .9, sec=.15, lp=2200)], [4.46, -13, debris(.7, 20, 7 + v, 500, 2400)],
      *[[t, g, clack(v + 60 + i, f_), p] for i, (t, g, f_, p) in enumerate(((4.70, -4, 290, -.3), (4.76, -7, 420, .2), (4.84, -5, 330, .4), (4.90, -9, 640, -.4), (4.93, -10, 700, .5), (5.00, -10, 560, -.1), (5.05, -13, 730, .5), (5.12, -14, 760, -.4), (5.17, -16, 800, .5), (5.22, -18, 820, -.4)))],
      [5.32, -15, tine(81, 1.0, v), -.2], [5.50, -17, tine(79, 1.0, v), .2], [5.74, -20, tine(76, .9, v), 0]]], 6.1)
    y = soft(out(y, 6.1, .9, .13, 5200, 200), .7); return hole(y, SN - .035, SN)
