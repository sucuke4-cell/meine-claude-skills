"""Building blocks of the library (sfx_library.py). Every sound: way in -> tick -> body -> quiet tail; mat() = the old text recipe as material, its filters opened."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sfx_anime as A
from sfx_anime import *
OLD = K.parse()
def S(name, sec, level, hit=0., clip=3, var=None, what=None, group=None, flags=None):       # same name, purpose and number of takes as in the text recipe unless said otherwise
    o = OLD.get(name, {}); return sound(sec, level, hit, clip, var or o.get('var', 1), what or o.get('what', ''), name, group or o.get('group', 'magic'), o.get('flags', []) if flags is None else flags)
def opened(w, k):
    r = []
    for t in w:
        m = re.fullmatch(r'lp(\d+)', t); q = re.fullmatch(r'sw(\d+)>(\d+)', t)
        r.append(f'lp{min(20000, int(int(m[1]) * k))}' if m and int(m[1]) > 1400 else 'sw%d>%d' % tuple(min(20000, int(int(z) * (k if int(z) > 1400 else 1))) for z in q.groups()) if q else t)
    return r
def mat(name, v=0, k=2.2, drop='', keep='', cut=0., sec=None, end=.25):      # layers of a text recipe, filters k times wider open, `cut` s taken from the start (its hit then sits on 0)
    s = OLD[name]; g = G([v, *name.encode()]); n = N(sec or s['sec'] + .3); o = np.zeros((n + N(cut), 2)); L = []; drop = drop.split(); keep = keep.split()
    for wh, w in s['lines']:
        l = K.one(wh, opened(w, k), v, g)
        if w[0] in drop or keep and w[0] not in keep: continue
        L.append(l)
    for l in D.spread(L):
        try: x, i = D.layer(l, A.LIB)
        except IndexError: continue
        if i < 0: x = x[-i:]; i = 0
        x = x[:max(0, len(o) - i)]; o[i:i + len(x)] += x
    o = o[N(cut):]; c = N(.002); o[:c] *= np.linspace(0, 1, c)[:, None]; c = min(N(end), len(o) // 3); o[-c:] *= np.linspace(1, 0, c)[:, None] ** 1.5; return o
def bed(name, s, k=1.8, drop='', v=0):       # the same for loops: long enough for any length
    y = mat(name, v, k, drop, sec=s, end=.001); e = np.abs(y).max(1); assert e[-N(.1):].max() > .1 * np.median(np.maximum.reduceat(e, np.arange(0, len(e), 4800))), f'{name}: the recording ends too early for the loop'; return y
va = lambda v, a=.09, s=0: 2 ** (G([v, s, 77]).uniform(-1, 1) * a) if v else 1.
def nb(pts, t60, q=.9, d=9, seed=1, a=.0005, kind=white, m='bp', wd=.4, ms=9): s = pts[-1][0]; return st(sat(svf(kind(s, seed), cv(pts, s), q, m) * ad(s, a, t60), d), ms, wd)                       # noise with a moving filter, dies away
def air(sec, pk, f, q=1.1, seed=1, e=None, wd=.6, kind=white, d=4): c = cv(e or [[0, .02], [pk, 1], [sec, .004]], sec); return st(sat(svf(kind(sec, seed), cv(f, sec), q, 'bp') * c, d), 9, wd)      # wind that swells and leaves
def blast(sec, top=12000, mid=3800, low=900, end=240, t60=None, d=14, seed=2, w=1): return st(sat(svf(white(sec, seed), w * cv([[0, top], [.05, mid], [.28, low], [sec, end]], sec), .8) * ad(sec, .0005, t60 or sec * .85), d, 'hard'), 9, .5)
def steel(lo, hi, n, t60, seed=1, main=(), at=.0015, beat=.003): g = G(seed); f = np.sort(np.r_[main, g.uniform(lo, hi, n)]); return st(modal(t60 * 1.2, f, np.interp(f, [lo, hi], [t60, t60 * .2]), np.interp(f, [lo, hi], [1, .4]) * g.uniform(.4, 1, len(f)), seed, beat) * np.minimum(np.arange(N(t60 * 1.2)) / N(at), 1), 7, .5)      # crooked partials = metal, glass, ice
def chime(fs, t60=1., r=2., i=1.1, every=.0, amp=None): n = len(fs); L = [[j * every, db20(amp[j] if amp else 1 - .08 * j), st(bell(f, t60, t60 * 1.2, r, i), 7, .5), ((-1) ** j) * .25 * (n > 1)] for j, f in enumerate(fs)]; return put(L, t60 * 1.2 + n * every)
db20 = lambda a: 20 * np.log10(a)
def twinkle(sec, n, lo=8, hi=18, seed=6, t60=.12, dens=.8, e=None): y = grains(sec, np.sort(G(seed).random(n)) ** dens * (sec - .03), lambda q: bell(note(int(q.integers(lo, hi))), t60, t60 * 1.2, 2.76, 1.3), seed); return y * (cv(e, sec)[:, None] if e else 1)
def chirp(f0, f1, d, i=.9, r=1., bend=3): p = np.linspace(0, 1, N(d)); return fm(f0 * (f1 / f0) ** (p ** (1 / bend)), r, i) * np.minimum(p / .06, 1) * (1 - p) ** 1.4
fade = lambda s, db_=26: db(-db_ * np.arange(N(s)) / N(s))[:, None]
def debris(sec, n, seed=1, lo=900, hi=5200, late=.0): return fade(sec) * grains(sec, late + np.sort(G(seed).random(n)) ** 1.7 * (sec - late - .06), lambda q: svf(white(.05, int(q.integers(1e6))), q.uniform(lo, hi), 4, 'bp') * ad(.05, .0004, q.uniform(.02, .06)), seed)
def roll(sec, seed=3, top=600, rate=13, t60=None, a=.06): return st(mbsat(flt(brown(sec, seed), top, 'lp') * np.clip(.6 + flt(white(sec, seed + 30), rate, 'lp') / .015 * .35, .1, 1.6) * ad(sec, a, t60 or sec * .95), (3, 14, 6), (-7, 2, 0)), 11, .5)
def growl(sec, f, seed=1, rough=27, vow=((0, 500, 900), (1, 380, 700)), d=12):      # throat: saws below the voice, rough beat, two moving vowels
    f = cv(f, sec); t = np.arange(N(sec)) / R; am = 1 - .62 * (.5 + .5 * np.sin(T * np.cumsum(rough * (1 + .5 * flt(white(sec, seed + 4), 6, 'lp') / .01 * .25)) / R)); x = (ssaw(f, n=5, cents=28, seed=seed) + .55 * white(sec, seed + 1) + .5 * ssaw(f * .5, n=3, cents=20, seed=seed + 2)) * am
    q = np.array(vow, float); y = svf(x, cv([[a * sec, b] for a, b, _ in q], sec), 3, 'bp') + .8 * svf(x, cv([[a * sec, c] for a, _, c in q], sec), 4, 'bp') + .3 * flt(x, 2400, 'lp'); return st(mbsat(sat(y, d), (4, 12, 8), (-6, 1, 0)), 11, .5)
def zapp(sec, seed=1, lo=1500, hi=9500, f=116, open_=.36, t60=None):      # electric: filter jumps every 7 ms, random gaps
    g = G(seed); h = np.repeat(g.uniform(lo, hi, N(sec) // 340 + 1), 340)[:N(sec)]; k = np.repeat((g.random(N(sec) // 960 + 1) > open_) * 1., 960)[:N(sec)]; k = np.clip(flt(k, 260, 'lp', 1), 0, 1); x = saw(np.clip(f * (1 + .05 * flt(white(sec, seed + 5), 40, 'lp') / .02), f * .5, f * 2)) + 1.3 * white(sec, seed + 6)
    return st(sat(svf(x, h, 3, 'bp') * k * (ad(sec, .0005, t60) if t60 else 1), 12, 'hard'), 7, .5)
def fire(sec, seed=1, t60=None, a=.02): t = np.clip(.7 + flt(white(sec, seed + 20), 11, 'lp') / .013 * .28, .2, 1.6); return st(sat(svf(pink(sec, seed), 620 * t ** 1.5 * (cv([[0, 2.4], [.3, 1.3], [sec, .6]], sec) if t60 else 1), .9, 'bp') * t * (ad(sec, a, t60) if t60 else 1), 9), 11, .5)
def bubbles(sec, n, seed=1, lo=260, hi=1400): return grains(sec, np.sort(G(seed).random(n)) * (sec - .08), lambda q: (lambda f, d: sine(f * np.linspace(1, 1.7, N(d))) * ad(d, .003, d * .9))(np.exp(q.uniform(np.log(lo), np.log(hi))), q.uniform(.03, .08)), seed)
def heart(at, g=0): return [[at, g, body(120, 48, .03, .22, 14, .35)], [at + .16, g - 4, body(104, 44, .03, .2, 12, .3)]]
def out(y, sec, room=.5, mix=.12, lp=7000, hp=400, pre=.012): return pad(rev(pad(y, sec), room, pre, lp, hp, mix=mix), sec)
import re
