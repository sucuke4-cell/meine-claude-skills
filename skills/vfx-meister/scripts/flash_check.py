#!/usr/bin/env python3
"""Counts dangerous flashes in a video or in a folder of numbered pictures, after the rule of WCAG 2.2 "three flashes or below threshold".

    flash_check.py film.mp4            flash_check.py frames/ --fps 24            flash_check.py --test

General flash: the relative luminance goes up and down again (or down and up) by 0.10 or more, and the darker picture is below 0.80.
Red flash: the same back and forth with a saturated red (R/(R+G+B) >= 0.8) and more than 0.2 distance in the CIE 1976 u'v' diagram.
It counts when it covers a quarter of any 10 degree field (a field = a third of the screen wide and high). More than 3 within one second = FAIL.
Exactly 3 per second = CAREFUL. A flash is there and back in the same area: dark-bright-dark is one.
Measured is the MEAN of every area of that size, so rings, sparks and moving stripes that only pass through do not count, and 24, 30 or 60 pictures a second give the same answer.
Limit: a weak flicker of scattered small spots is not seen. This is an own reading of the rule, not a certified test.
A screen in the dark, close to the eyes, is worse than the rule assumes. The tool measures a film, not the game: other effects add up.
Needs numpy and OpenCV. Exit code 1 on FAIL."""
import sys, os, re, glob, argparse
import numpy as np
W, H = 48, 27  # the picture in cells; a 10 degree field is 16 x 9 of them


def cells(path, fps):
    import cv2
    out = []
    if os.path.isdir(path):
        fs = [f for f in glob.glob(path + '/*') if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        fs.sort(key=lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', os.path.basename(f))])
        read = (cv2.imread(f) for f in fs)
    else:
        v = cv2.VideoCapture(path); fps = fps or v.get(cv2.CAP_PROP_FPS)

        def film():
            while True:
                ok, a = v.read()
                if not ok: return
                yield a
        read = film()
    for a in read:
        a = a[..., ::-1].astype(np.float32) / 255
        a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
        out.append(cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA))
    if not out: sys.exit('no pictures in ' + path)
    return np.array(out), fps or 30


def changes(v, need, ok):
    """v[frame, cell]: +1 / -1 where a swing of `need` against the last turning point is reached. ok(a, b) = does the pair count."""
    n, m = v.shape[:2]; ev = np.zeros((n, m), np.int8); lo, hi = np.zeros(m, int), np.zeros(m, int); way = np.zeros(m, np.int8); I = np.arange(m)
    for k in range(1, n):
        lo = np.where(v[k] < v[lo, I], k, lo); hi = np.where(v[k] > v[hi, I], k, hi)
        up = (v[k] - v[lo, I] >= need) & (way != 1); dn = (v[hi, I] - v[k] >= need) & (way != -1)
        for c, j in ((up, lo), (dn, hi)): q = np.nonzero(c)[0]; c[q] = ok(k, j[q], q)  # only asked where something turns
        ev[k][up], ev[k][dn] = 1, -1
        way = np.where(up, 1, np.where(dn, -1, way)); hi = np.where(up, k, hi); lo = np.where(dn, k, lo)
    return ev


def blocks(a):
    """Mean of every area of 8 x 5 cells (a quarter of a 10 degree field, wide, high and square), step 1. a[frame, H, W, ...]"""
    I = np.arange(a.shape[1] * a.shape[2]).reshape(a.shape[1], a.shape[2]); who = []
    c = np.cumsum(np.cumsum(np.pad(a.astype(np.float64), ((0, 0), (1, 0), (1, 0)) + ((0, 0),) * (a.ndim - 3)), 1), 2); out, at = [], []
    for h, w in ((5, 8), (9, 4), (6, 6)):
        m = (c[:, h:, w:] - c[:, :-h, w:] - c[:, h:, :-w] + c[:, :-h, :-w]) / (h * w); out.append(m.reshape(len(a), -1, *a.shape[3:])); y, x = np.mgrid[0:m.shape[1], 0:m.shape[2]]; who += [I[p:p + h, q:q + w].ravel()[:36] for p, q in zip(y.ravel(), x.ravel())]; at += list(zip((x.ravel() + w / 2) / W, (y.ravel() + h / 2) / H))
    return np.concatenate(out, 1), at, np.array(who)


def worst(ev, fps, at):
    """(n, second it starts, place, times): pairs of opposite changes within one second, at the worst area"""
    best = (0, 0.)
    for j in np.nonzero((ev != 0).sum(0) >= 2)[0]:
        k = np.nonzero(ev[:, j])[0]
        for i in range(len(k)):
            c = int(((k[i:] - k[i]) < round(fps)).sum()) // 2
            if c > best[0]: best = (c, k[i] / fps, *at[j], [round(float(q / fps), 2) for q in k[i:] if q - k[i] < round(fps)])
    return best


def measure(rgb, fps):
    a, at, who = blocks(rgb); flat = rgb.reshape(len(rgb), -1, 3).astype(np.float64); L, l = a @ [.2126, .7152, .0722], flat @ [.2126, .7152, .0722]
    most = lambda yes: yes.mean(1) >= .75  # not only the mean: three quarters of the area must really change, a small bright thing does not
    general = changes(L, .10, lambda k, j, q: (np.minimum(L[k, q], L[j, q]) < .80) & most((l[k][who[q]] - l[j[:, None], who[q]]) * np.sign(L[k, q] - L[j, q])[:, None] >= .10))
    share = a[..., 0] / np.maximum(a.sum(-1), 1e-6); X = a @ [.4124564, .3575761, .1804375]; Y = a @ [.2126729, .7151522, .072175]; Z = a @ [.0193339, .119192, .9503041]
    d = np.maximum(X + 15 * Y + 3 * Z, 1e-6); u, v = 4 * X / d, 9 * Y / d; seen = a.sum(-1) > .02  # black has no colour
    share = np.where(seen, share, 0); u, v = np.where(seen, u, .1978), np.where(seen, v, .4683)
    r = (flat[..., 0] >= .8 * flat.sum(-1)) & (flat.sum(-1) > .02)
    red = changes((share >= .8).astype(float), 1, lambda k, j, q: (np.hypot(u[k, q] - u[j, q], v[k, q] - v[j, q]) > .2) & most(r[k][who[q]] != r[j[:, None], who[q]]))
    return worst(general, fps, at), worst(red, fps, at)


def report(rgb, fps, name=''):
    (g, tg, *more), (r, tr, *_) = measure(rgb, fps); top = max(g, r); word = 'FAIL' if top > 3 else 'CAREFUL' if top >= 3 else 'OK'
    print(f'{word} {name}: at most {g:g} flashes in one second (from {tg:.2f} s), {r:g} red ones (from {tr:.2f} s); allowed 3' + (f'. Worst place {more[0]:.0%} from the left, {more[1]:.0%} from the top, changes at {more[2]}' if g > 1 else ''))
    return top > 3


def test():
    """Films made here, with a known answer."""
    def film(f, n=48): return np.array([np.broadcast_to(np.float32(f(k)), (H, W, 3)) for k in range(n)])
    def shape(f, n=48):
        a = np.zeros((n, H, W, 3), np.float32)
        for k in range(n): f(a[k], k)
        return a
    g, r = (lambda a, f=24: measure(a, f)[0][0]), (lambda a: measure(a, 24)[1][0])
    def ring(a, k):  # a thin ring that runs outwards
        yy, xx = np.mgrid[0:H, 0:W]; a[np.abs(np.hypot(yy - H / 2, xx - W / 2) - k) < 1.2] = 1
    cases = {'strobe, 6 a second': (g(film(lambda k: [float(k // 2 % 2)] * 3)), lambda v: v in (5, 6)), 'strobe at 60 pictures, 5 a second': (g(film(lambda k: [float(k // 6 % 2)] * 3, 120), 60), lambda v: v in (4, 5)), '2 a second': (g(film(lambda k: [float(k // 6 % 2)] * 3)), lambda v: v in (1, 2)),
             'too weak': (g(film(lambda k: [.5 + .04 * (k % 2)] * 3)), lambda v: v == 0), 'bright on bright': (g(film(lambda k: [.9 + .1 * (k % 2)] * 3)), lambda v: v == 0), 'one white picture': (g(film(lambda k: [float(k == 10)] * 3)), lambda v: v == 1), 'getting brighter slowly': (g(film(lambda k: [k / 48] * 3)), lambda v: v == 0),
             'red strobe': (r(film(lambda k: [.35, 0, 0] if k % 4 < 2 else [0, 0, .9])), lambda v: v > 3), 'small corner': (g(shape(lambda a, k: a.__setitem__((slice(0, 4), slice(0, 4)), k % 2))), lambda v: v == 0), 'third of the picture': (g(shape(lambda a, k: a.__setitem__((slice(0, 9), slice(0, 16)), k // 2 % 2))), lambda v: v > 3),
             'soft strobe with fading': (g(film(lambda k: [.5 + .5 * np.sin(k * 2 * np.pi / 5)] * 3)), lambda v: v in (4, 5)), 'ring running through': (g(shape(ring)), lambda v: v <= 1), 'the same film at 60 pictures': (abs(g(film(lambda k: [.5 + .5 * np.sin(k * 2 * np.pi / 12.5)] * 3, 120), 60) - g(film(lambda k: [.5 + .5 * np.sin(k * 2 * np.pi / 5)] * 3))), lambda v: v <= 1), 'moving stripes': (g(shape(lambda a, k: a.__setitem__((slice(None), (np.arange(W) + k) % 4 < 2), 1))), lambda v: v == 0),
             'black-white-red like an impact frame': (g(film(lambda k: [[0, 0, 0], [1, 1, 1], [0, 0, 0], [1, 0, 0], [0, 0, 0], [1, 1, 1], [0, 0, 0]][min(k, 6)])), lambda v: v == 3)}
    bad = [k for k, (v, ok) in cases.items() if not ok(v)]
    print('ALL GOOD' if not bad else 'BROKEN', len(cases), 'films', {k: cases[k][0] for k in bad}); return bool(bad)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('film', nargs='*'); p.add_argument('--fps', type=float); p.add_argument('--test', action='store_true'); a = p.parse_args()
    if a.test: sys.exit(test())
    sys.exit(max([report(*cells(f, a.fps), f) for f in a.film] or [0]))
