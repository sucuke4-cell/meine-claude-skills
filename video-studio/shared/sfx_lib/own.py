"""The user's OWN recordings as building blocks (bangs, snaps, tail, whip; cut out and cleaned by own_cut.py). The user may use, change and improve them (30 Dec 2026) and wants them used again and again.
The files lie in the user's PRIVATE vault (Assets/Eigene Toene/bausteine/*.flac), never in this public repo. They are found by themselves: SFX_OWN, ~/sfx-own, or a clone of the vault beside this repo or in the home folder.
Without them every block falls back to a built sound with the measured room of the recordings, so the library runs everywhere.
own(kind or name, v, pitch=, sec=, t60=, lp=, hp=, drive=, wide=)   the hit always sits on 0
  kind: 'bang' (8 takes, 0.9-2.3 s, hard bang with a real room), 'snap' (5 dry snaps, 0.3 s), 'tail', 'whip'. v picks the take
  pitch < 1 = slower and deeper (0.5 = one octave: a firecracker becomes a cannon), > 1 = smaller and brighter
bang(v, size)   three layers of the same person's bangs: sharp edge (high), body (own pitch), depth (one octave down) + a clean low hit under it
fall(y, T, drop, t60)   gives a slowed bang its shape back (hit, quick drop, quiet end); always use it on long ones
thunder(v, dist, high, sec, n)   a whole roll of thunder made of the bangs
place(y, v, mix, t60, lp)   puts ANY sound into the street of the recordings: a bang outdoors is a picture of the room, so its echo is folded onto the sound. mix in dB under the dry sound (-14 near, -6 far)"""
import os, functools, glob
from .base import *
import soundfile as sf
def _find():
    if os.environ.get('SFX_OWN'): return os.environ['SFX_OWN']
    repo = os.path.abspath(__file__).split(os.sep + 'video-studio' + os.sep)[0]; roots = [os.path.dirname(repo), os.path.expanduser('~'), os.path.expanduser('~/Documents')]
    return next((d for d in [os.path.expanduser('~/sfx-own')] + [p for r in roots for p in sorted(glob.glob(os.path.join(glob.escape(r), '*', 'Assets', 'Eigene Toene', 'bausteine')))] if os.path.isdir(d)), '')
DIR = _find(); TAKES = dict(bang=[f'bang{i}' for i in range(1, 9)], snap=['snap1', 'snap2', 'snap4', 'snap5', 'snap6'], tail=['tail1'], whip=['whip1'])  # snap3 is only 85 ms long
file = lambda n: next((p for e in ('.flac', '.wav') if DIR and os.path.exists(p := os.path.join(DIR, n + e))), None); have = lambda n: bool(file(n))
@functools.lru_cache(None)
def _raw(n):
    y, r = sf.read(file(n), always_2d=True); y = y.astype(float); y = np.repeat(y, 2, 1) if y.shape[1] == 1 else y[:, :2]
    if r != R: k = np.arange(int(len(y) * R / r)) * r / R; y = np.stack([np.interp(k, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1)
    return y / np.abs(y).max()
def _built(kind, v):
    return dict(bang=lambda: put([[0, 0, blast(1.3, 13000, 4000, 900, 220, .9, 14, 60 + v)], [0, -3, crack(60 + v, 1700, 40, 15)]], 1.4), snap=lambda: put([[0, 0, crack(70 + v, 3600, 22, 14)], [0, -3, tick(v, 4200, 4)]], .3),
        tail=lambda: air(.8, .05, [[0, 1400], [.8, 300]], seed=80 + v), whip=lambda: put([[0, 0, crack(90 + v, 2600, 26, 14)], [0, -9, nb([[0, 5200], [.3, 900]], .25, seed=91 + v)]], .6))[kind]()
def own(what, v=0, pitch=1., sec=None, t60=None, lp=None, hp=None, drive=0, wide=None):
    kind = re.sub(r'\d', '', what); n = what if what != kind else TAKES[kind][v % len(TAKES[kind])]; y = _raw(n) if have(n) else _built(kind, v); y = y if y.ndim == 2 else st(y)
    if pitch != 1: k = np.arange(int((len(y) - 2) / pitch)) * pitch; y = np.stack([np.interp(k, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1)
    y = y.copy()
    if sec: y = y[:N(sec)]
    if t60: y *= 10 ** (-3 * np.arange(len(y)) / R / t60)[:, None]
    if hp: y = flt(y, hp, 'hp')
    if lp: y = flt(y, lp, 'lp')
    if drive: y = sat(y / np.abs(y).max(), drive)
    if wide is not None: m, s = y.mean(1), (y[:, 0] - y[:, 1]) / 2; s = s if np.abs(s).max() > .02 else np.roll(m, N(.009)) * .5; y = np.stack([m + wide * s, m - wide * s], 1)
    c = min(N(.03), len(y) // 4); y[-c:] *= np.linspace(1, 0, c)[:, None]; return y / (np.abs(y).max() + 1e-9)
def bang(v=0, size=1.):
    return put([[0, -2, own('bang', v, 1.15 / size, sec=.35, hp=1800, drive=5)], [0, 0, own('bang', v + 3, .86 / size, drive=4)], [.004, -3, own('bang', v + 5, .46 / size, lp=900, drive=6)], [0, -5, body(150 / size, 42, .06, .6, 14, .7)]], 2.6 * size)
snap = lambda v=0, pitch=1., drive=4: own('snap', v, pitch, drive=drive)
# --- the room of the recordings. Measured from the eight bangs (medians): seconds until -60 dB per octave band; left and right are almost independent (0.12, built sounds had 0.64)
ROOM = {63: 2.1, 125: 2.4, 250: 2.0, 500: 2.3, 1000: 2.3, 2000: 2.35, 4000: 1.5, 8000: 1.4, 14000: 1.25}
@functools.lru_cache(None)
def _room(v):
    n = ('bang2', 'bang8', 'bang3', 'bang7')[v % 4]     # one clean bang each, no second one in the echo
    if have(n): ir = _raw(n)[N(.012):].copy()
    else:       # built from the measured numbers
        k = np.arange(N(1.6)) / R; ir = np.stack([sum(flt(flt(white(1.6, 900 + 10 * v + c)[:len(k)], f / 1.41, 'hp'), min(f * 1.41, 20000), 'lp') * 10 ** (-3 * k / t) for f, t in ROOM.items()) for c in (0, 1)], 1)
    ir[:N(.004)] *= np.linspace(0, 1, N(.004))[:, None]; m = 2 ** int(np.ceil(np.log2(len(ir) * 2))); f = np.fft.rfftfreq(m, 1 / R); o = []
    for c in (0, 1):       # take the colour of the firecracker out, keep the echoes and how each band dies
        X = np.fft.rfft(ir[:, c], m); g = np.geomspace(30, 20000, 60); P = np.array([np.sqrt((np.abs(X[(f > a / 1.26) & (f < a * 1.26)]) ** 2).mean()) for a in g]); w = np.interp(np.log(np.maximum(f, 30)), np.log(g), P)
        o.append(np.fft.irfft(X / (w + .03 * P.max()) * np.clip(f / 120, 0, 1) ** 1.5 / np.sqrt(1 + (f / 5200) ** 2), m)[:len(ir)])
    o = np.stack(o, 1); return o / np.sqrt((o ** 2).sum() / 2)
def fall(y, T=0., drop=9, t60=1.8, hold=.07):     # a phone turns the quiet end of a loud bang up by itself, so the tail stands like a wall: hit, quick drop, then a long quiet end
    k = np.arange(len(y)) / R - T - hold; return y * db(np.where(k < 0, 0, -drop * (1 - np.exp(-np.maximum(k, 0) / .12)) - 60 * np.maximum(k, 0) / t60))[:, None]
def place(y, v=0, mix=-12, t60=1.6, lp=None, sec=None):       # 1.6 s: takes back what the phone turned up
    y = y if y.ndim == 2 else st(y); ir = _room(v); ir = ir * 10 ** (-3 * np.arange(len(ir)) / R / t60)[:, None] if t60 else ir; m = len(y) + len(ir); q = 2 ** int(np.ceil(np.log2(m)))
    w = np.stack([np.fft.irfft(np.fft.rfft(y.mean(1), q) * np.fft.rfft(ir[:, c], q), q)[:m] for c in (0, 1)], 1); w = flt(w, lp, 'lp') if lp else w
    e = lambda x: np.sqrt(np.convolve((x ** 2).mean(1), np.ones(1200) / 1200, 'same').max()) + 1e-9; o = np.zeros((m, 2)); o[:len(y)] = y; o += w * e(y) / e(w) * db(mix); c = N(.25); o[-c:] *= np.linspace(1, 0, c)[:, None]; return o[:N(sec)] if sec else o
def thunder(v=0, dist=1500, high=4500, sec=6., n=900):
    """Thunder as it happens outside: the lightning is a long crooked path, every piece of it bangs at the same moment, its sound arrives later and duller the further away the piece is. Every piece is one of the user's bangs.
    dist, high in metres: 1500/4500 = behind the hills (listening model: Thunder .53, a real recording .77), 300/2500 = the roll after a strike beside you. Low-pass it afterwards (far 620 + 1500 Hz)"""
    g = G(501 + v); z = np.linspace(0, high, n); k = .35 * high / n ** .5; x = np.maximum(dist + np.cumsum(g.normal(0, k, n)), dist * .6); y = np.cumsum(g.normal(0, k, n)); d = np.sqrt(x ** 2 + y ** 2 + z ** 2); t = (d - d.min()) / 340.; a = d.min() / d * np.exp(g.normal(0, .7, n)); o = np.zeros((N(sec) + N(4), 2)); B = {}
    for i in range(n):
        w = int(np.clip(np.log2(d[i] / 60), 0, 5)); q = (int(g.integers(8)), w); p = float(np.clip(y[i] / (d[i] + 1) * 1.6 + g.uniform(-.25, .25), -.9, .9))
        if t[i] > sec - .1: continue
        if q not in B: B[q] = own('bang', q[0], .62 - .07 * w, sec=.5 + .12 * w, t60=.55 + .2 * w, lp=(9000, 5200, 2600, 1300, 700, 420)[w], drive=2)
        j = N(t[i]); b = B[q][:len(o) - j]; o[j:j + len(b)] += b * a[i] * np.array([1 - max(p, 0), 1 + min(p, 0)])
    return (o / np.abs(o).max())[:N(sec)]
