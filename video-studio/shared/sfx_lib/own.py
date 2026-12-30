"""The user's OWN recordings as building blocks (bangs, snaps, tail, whip; cut out and cleaned by own_cut.py). The user may use, change and improve them (30 Dec 2026).
The recordings stay out of GitHub. SFX_OWN = folder with bang1.wav ... whip1.wav. Without the folder every block falls back to a built sound, so the library runs everywhere.
own(kind or name, v, pitch=, sec=, t60=, lp=, hp=, drive=, wide=)   the hit always sits on 0
  kind: 'bang' (8 takes, 0.9-2.3 s, hard bang with a real room), 'snap' (5 dry snaps, 0.3 s), 'tail', 'whip'. v picks the take
  pitch < 1 = slower and deeper (0.5 = one octave: a firecracker becomes a cannon), > 1 = smaller and brighter
bang(v, size)   three layers of the same person's bangs: sharp edge (high), body (own pitch), depth (one octave down) + a clean low hit under it"""
import os, functools
from .base import *
import soundfile as sf
DIR = os.environ.get('SFX_OWN', os.path.expanduser('~/sfx-own')); TAKES = dict(bang=[f'bang{i}' for i in range(1, 9)], snap=['snap1', 'snap2', 'snap4', 'snap5', 'snap6'], tail=['tail1'], whip=['whip1'])  # snap3 is only 85 ms long
have = lambda n: os.path.exists(os.path.join(DIR, n + '.wav'))
@functools.lru_cache(None)
def _raw(n):
    y, r = sf.read(os.path.join(DIR, n + '.wav'), always_2d=True); y = y.astype(float); y = np.repeat(y, 2, 1) if y.shape[1] == 1 else y[:, :2]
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
