#!/usr/bin/env python3
"""move_check.py <film.mp4 | folder of frames> [--fps 30] [--hit 0.9] [--day film2] [--empty picture] [--gentle] [--sheet out.jpg]
Measures what makes a move look weak, straight from the pictures (any film: preview, cine, Studio recording). Prints one line per question, FIX = repair it.
  --hit    second of the main blow; left out = the moment with the biggest sudden change. Give it whenever you know it
  --empty  picture of the empty place (same camera); left out = the first frame, so begin the film before the effect begins
  --day    the same moment range filmed by day: does the effect live on glow alone?
  --gentle healing, shield, aura: no blow is asked for
The camera should stand still. If it moves, frames are lined up first (good for shakes and small pushes, not for cuts or orbits).
A measuring tool, not a judge: it finds small, frozen, dead, cut-off, flickering. It does not know whether something is beautiful."""
import argparse, glob, os, sys
import numpy as np
try: import cv2
except ImportError: sys.exit('Missing OpenCV:  pip install opencv-python-headless numpy')
P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
P.add_argument('film'); P.add_argument('--fps', type=float, default=30); P.add_argument('--hit', type=float); P.add_argument('--day'); P.add_argument('--empty'); P.add_argument('--gentle', action='store_true'); P.add_argument('--sheet'); O = P.parse_args()
W = 384   # small pictures are enough for areas and times
def load(f):
    if os.path.isdir(f): L = [cv2.imread(p) for p in sorted(glob.glob(f + '/*.jpg') + glob.glob(f + '/*.png'))]; fps = O.fps
    else:
        c = cv2.VideoCapture(f); fps = c.get(cv2.CAP_PROP_FPS) or O.fps; L = []
        while True:
            ok, x = c.read()
            if not ok: break
            L.append(x)
    L = [x for x in L if x is not None]
    if len(L) < 5: sys.exit(f'{f}: only {len(L)} pictures, at least 5 are needed')
    h = round(W * L[0].shape[0] / L[0].shape[1]); return [cv2.resize(x, (W, h), interpolation=cv2.INTER_AREA) for x in L], fps
def lineup(a, b):   # moves b so that its background lies on a. None = nothing to hold on to, or the camera stood still
    ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); p = cv2.goodFeaturesToTrack(ga, 200, .01, 7)
    if p is None or len(p) < 12: return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(ga, gb, p, None); k = ok.ravel() == 1
    if k.sum() < 12: return None
    M, inl = cv2.estimateAffinePartial2D(q[k], p[k], ransacReprojThreshold=1.2)
    if M is None or inl.sum() < .5 * k.sum() or (abs(M[:, 2]).max() < .4 and abs(M[0, 0] - 1) < .003): return None
    return M
lab = lambda x: cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
def diff(a, b, M=None):
    if M is not None: b = cv2.warpAffine(b, M, (b.shape[1], b.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    return np.linalg.norm(lab(a) - lab(b), axis=2)
def measure(f):
    F, fps = load(f); E = F[0]
    if O.empty and f == O.film: e = cv2.imread(O.empty); E = cv2.resize(e, (W, F[0].shape[0]), interpolation=cv2.INTER_AREA)
    cover, move, mask, moved = [], [0.], [], 0
    for i, x in enumerate(F):
        M = lineup(E, x); moved += M is not None; m = (diff(E, x, M) > 11).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); mask.append(m); cover.append(m.mean())
        if i: d = diff(F[i - 1], x, lineup(F[i - 1], x)); move.append(float((d > 6).mean()))
    white = np.array([(x.min(axis=2) > 236).mean() for x in F]) - (E.min(axis=2) > 236).mean()
    lum = np.array([cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).mean() / 255 for x in F])
    return dict(F=F, fps=fps, cover=np.array(cover), move=np.array(move), mask=mask, white=white.clip(0), lum=lum, moved=moved / len(F))
A = measure(O.film); fps, C, Mo, n = A['fps'], A['cover'], A['move'], len(A['F']); T = np.arange(n) / fps; bad = []
def say(name, ok, text, fix=""):
    ok = ok if ok is None else bool(ok)   # numpy has its own False
    if ok is None: tag = 'info'
    else: tag = 'ok  ' if ok else 'FIX '
    print(f'{tag} {name:<9} {text}' + (f'  ->  {fix}' if ok is False else ''))
    if ok is False: bad.append(name)
k = max(1, round(.1 * fps)); jump = np.array([C[min(n - 1, i + k)] - C[i] for i in range(n)]); hit = O.hit if O.hit is not None else T[int(np.argmax(jump))]; H = min(n - 1, round(hit * fps))
print(f'{os.path.basename(O.film)}: {n} pictures, {n / fps:.2f} s, main blow at {hit:.2f} s' + ('' if O.hit is not None else ' (guessed, better give --hit)') + (f', camera moves in {A["moved"]:.0%}' if A['moved'] > .1 else ''))
if C[0] > .03: print('note: the first picture already differs from the empty place, areas are a little wrong')
pk = int(np.argmax(C[H:min(n, H + round(1.2 * fps))])) + H; m = A['mask'][pk]; ys, xs = np.where(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0); hh, ww = m.shape
hs, ws = ((np.percentile(ys, 99) - np.percentile(ys, 1)) / hh, (np.percentile(xs, 99) - np.percentile(xs, 1)) / ww) if len(ys) else (0, 0)
if not O.gentle:
    say('SIZE', C[pk] >= .10, f'biggest picture {C[pk]:.0%} of the screen at {T[pk]:.2f} s, {ws:.0%} wide, {hs:.0%} high (aim: 20 to 33 %, a quarter wide, 40 % high)', 'enlarge the blow, not everything: something tall, a wider floor ring, or bring the camera nearer for this moment')
    if len(ys): say('TALL', hs >= .35, f'{hs:.0%} of the screen height', 'flat blow: let something shoot up or come down')
    w = A['white'][max(0, H - 2):H + round(.6 * fps)]; wp = w.max() if len(w) else 0; long = (w > wp / 2).sum() / fps if wp > .002 else 0
    say('FLASH', None if wp <= .002 else (long <= .2), f'white fills {wp:.1%} at most, for {long:.2f} s' if wp > .002 else 'no white moment on the hit: fine for soft things, a hard blow wants one of 0.05 to 0.1 s', 'the white must be gone after a tenth of a second, or it is a white blob')
    q = Mo[:H]; still = q < max(.004, .02 * Mo.max()); run = best = end = 0
    started = np.argmax(C > .004) if (C > .004).any() else 0
    for i, s in enumerate(still):
        run = run + 1 if s and i > started else 0
        if run > best: best, end = run, i
    say('WAIT', best / fps <= 1.2, f'longest standstill before the blow {best / fps:.2f} s' + (f' (until {end / fps:.2f} s)' if best else ''), 'shorten it, or let something get worse all the time (tighter, brighter, nearer)')
    # several blows: do they grow?
    pe = [i for i in range(1, n - 1) if jump[i] > .25 * jump.max() and jump[i] == jump[max(0, i - round(.2 * fps)):i + round(.2 * fps) + 1].max()]; pe = [p for j, p in enumerate(pe) if j == 0 or p - pe[j - 1] > .15 * fps]
    if len(pe) > 1:
        v = [float(C[p:p + round(.35 * fps) + 1].max()) for p in pe]; say('GROWTH', v[-1] >= 1.25 * np.mean(v[:-1]), 'blows at ' + ', '.join(f'{T[p]:.2f} s = {x:.0%}' for p, x in zip(pe, v)), 'the last one should be clearly the biggest and have another shape')
    s = H + round(1.5 * fps)
    if s < n - 3:
        rest = C[s:]; mv = Mo[s:]; frozen = np.array([r > .015 and v < .1 * r for r, v in zip(rest, mv)]); say('ENDING', frozen.mean() <= .35, f'1.5 s after the blow {rest[0]:.0%} is left; it lies there without moving for {frozen.sum() / fps:.2f} s', 'let it sink, cool, crumble or burn out piece by piece while it still glows')
    else: say('ENDING', None, 'film ends before 1.5 s after the blow: not measured')
top = [i for i in range(n) if A['mask'][i][:2].mean() > .06]; say('CUT OFF', len(top) / fps <= .35, f'touches the upper edge of the picture for {len(top) / fps:.2f} s', 'camera further back or higher before the big moment, or make it lower')
dr = [(C[i - 1] - C[i], i) for i in range(1, n) if C[i - 1] > .04]; worst = max(dr) if dr else (0, 0); share = worst[0] / C[worst[1] - 1] if worst[1] else 0
say('VANISH', share <= .4, f'biggest loss between two pictures {share:.0%} of what was there' + (f' at {T[worst[1]]:.2f} s' if worst[1] else ''), 'something goes out in one frame: spread the ends of the layers')
L = A['lum']; s2 = np.sign(np.diff(L)) * (abs(np.diff(L)) > .1 / max(1, fps / 30)); fl = 0; last = 0; times = []
base = L[0]; up = False
for i in range(1, n):   # a flash = a rise of 10 % of full brightness and the way back
    if not up and L[i] > base + .1: up, top_ = True, L[i]
    elif up:
        top_ = max(top_, L[i])
        if L[i] < top_ - .1: times.append(T[i]); up = False; base = L[i]
    else: base = min(base, L[i])
per = max([sum(1 for u in times if t <= u < t + 1) for t in times], default=0); say('FLICKER', per <= 3, f'{per} flash(es) of the whole picture in the worst second', 'more than 3 a second can hurt people with epilepsy')
if O.day:
    B = measure(O.day); r = B['cover'].max() / max(1e-6, C.max()); say('DAY', r >= .5, f'by day {B["cover"].max():.0%} of the screen, by night {C.max():.0%}', 'it lives on glow: add dark parts, solid pieces, shadows, less LightEmission')
if O.sheet:
    g = np.full((150, W * 3, 3), 30, np.uint8); mx = max(.05, C.max()); X = lambda i: int(i / max(1, n - 1) * (W * 3 - 1))
    for v, c in ((C / mx, (255, 190, 90)), (Mo / max(.01, Mo.max()), (110, 110, 250))): cv2.polylines(g, [np.array([[X(i), int(145 - 135 * v[i])] for i in range(n)])], False, c, 1, cv2.LINE_AA)
    cv2.line(g, (X(H), 0), (X(H), 149), (255, 255, 255), 1); cv2.putText(g, f'blue = area (max {mx:.0%}), red = movement, white = blow at {hit:.2f} s, {n / fps:.1f} s', (8, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (230, 230, 230), 1, cv2.LINE_AA)
    pick = sorted({max(0, H - round(.25 * fps)), H + 1, min(n - 1, H + round(.12 * fps)), pk, min(n - 1, H + round(.6 * fps)), min(n - 1, H + round(1.5 * fps))} & set(range(n))); pick = (pick + pick[-1:] * 6)[:6]
    rows = [np.hstack([A['F'][i] for i in pick[a:a + 3]]) for a in (0, 3)]; cv2.imwrite(O.sheet, np.vstack(rows + [g]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print('RESULT: ' + (f'{len(bad)} to fix: ' + ', '.join(bad) if bad else 'nothing measurable is wrong. Now look at it with your own eyes, large, night and day.')); sys.exit(1 if bad else 0)
