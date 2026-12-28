"""Soundtrack of a film: puts the sounds the kit played (written down by tools/film.py) under the picture, heard from the camera.
  python3 tools/track.py <folder of tools/sounds.py> out.wav Move.json[@start[:end[:second in the film[:speed]]]] [more ...] [--long 60] [--cams cams.json]
cams.json (from render.mjs): camera of every shot, so that left, right and far are right. Prints how full the track is; silent = nothing was meant to be heard there."""
import json, os, re, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt
R = 48000; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = {m[1]: (float(m[4]), bool(m[5])) for m in re.finditer(r'(\w+) = \{ ([\d.]+), ([\d.]+), ([\d.]+)(, true)? \}', open(ROOT + '/src/MoveKit/Sounds.luau').read())}
cache = {}
def wav(folder, n):
    if n not in cache: cache[n] = sf.read(f'{folder}/{n}.wav')[0]
    return cache[n]
def faster(y, k):  # speed = pitch, like PlaybackSpeed
    return np.interp(np.arange(0, len(y) - 1, k), np.arange(len(y)), y)
def track(folder, shots, long=None, cams=None):
    n = int(((long or max(b + (e - a) / v for _, a, e, b, v in shots)) + 1.2) * R); dry, wet = np.zeros((n, 2)), np.zeros((n, 2)); used = []
    for i, (path, a, e, b, v) in enumerate(shots):
        J = json.load(open(path)); cam = (cams or {}).get(str(i))
        for name, t, x, y, z, loud, speed, life in J['sounds']:
            if t > e or name not in LIST: continue
            vol, loop = LIST[name]; s = wav(folder, name)
            if loop:
                m = int(max(.1, life + .3) * R); s = np.tile(s, m // len(s) + 2); s = faster(s[:int(m * speed) + 9], speed)[:m]; k = np.arange(len(s)) / R
                s = s * np.clip(k / .18, 0, 1) * np.clip((life + .3 - k) / .45, 0, 1)
            else: s = faster(s, speed)
            at = b + (t - a) / v
            if at < 0:  # began before the cut: only the rest is heard
                s = s[int(-at * R):]; at = 0
                if len(s) < 900: continue
                s = s * np.minimum(1, np.arange(len(s)) / 2400)
            if t < a and not loop and a - t > .5: continue
            f = J['frames'][min(len(J['frames']) - 1, max(0, int(t * J['fps'])))]['cam'] if not cam else cam[min(len(cam) - 1, int(max(0, t - a) / max(.01, e - a) * len(cam)))]
            p = np.array(f[:3]); d = np.array([x, y, z]) - p; r = np.array([f[3], f[6], f[9]]); far = np.linalg.norm(d); pan = float(np.clip(d @ r / (far + 1e-6) * .75, -.75, .75)); g = vol * loud * min(1, (34 / max(34, far)) ** .8)
            s = s[:max(0, min(n - int(at * R), int((b + (e - a) / v + .5 - at) * R)))]; o = int(at * R)
            if len(s) < 200: continue
            q = min(len(s) // 2, 1500); s = s.copy(); s[-q:] *= np.linspace(1, 0, q); w = np.stack([s * np.cos((pan + 1) * np.pi / 4), s * np.sin((pan + 1) * np.pi / 4)], 1) * 1.41 * g
            dry[o:o + len(s)] += w; wet[o:o + len(s)] += w * min(.5, .08 + far / 160); used.append((at, name))
    rng = np.random.default_rng(3); m = int(1.3 * R); ir = rng.normal(size=(m, 2)) * np.exp(-np.arange(m) / R * 5)[:, None]; ir = sosfilt(butter(2, [160, 3200], 'band', fs=R, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    y = dry + .55 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1); y = sosfilt(butter(2, 32, 'high', fs=R, output='sos'), y, axis=0)
    return y, used
def finish(y, lufs=-16):  # soft for the ear, not too loud, no clipping
    for k in range(9):
        F = np.abs(np.fft.rfft(y.mean(1))) ** 2; f = np.fft.rfftfreq(len(y), 1 / R); t = F.sum()
        if F[(f >= 2500) & (f < 6000)].sum() / t < .19 and F[f >= 6000].sum() / t < .09: break
        y = np.fft.irfft(np.fft.rfft(y, axis=0) / (1 + .26 / (1 + (2300 / np.maximum(f, 1)) ** 6))[:, None], len(y), axis=0)
    w = int(.4 * R); e = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(w) / w, 'same')); g = np.clip((10 ** (-15 / 20) / np.maximum(e, 1e-4)), None, 1) ** .55; g = np.convolve(g, np.ones(4800) / 4800, 'same'); y = y * g[:, None]  # the loudest places down a little, so that the rest is not tiny
    for _ in range(3):
        q = np.sqrt((y ** 2).mean(1)); b = q[:len(q) // w * w].reshape(-1, w); L = np.sqrt((b ** 2).mean(1)); L = L[L > L.max() * .1]; now = 20 * np.log10(np.sqrt((L ** 2).mean()) + 1e-9)
        y = y * 10 ** ((lufs - now) / 20); y = np.where(np.abs(y) > .7, np.sign(y) * (.7 + .22 * np.tanh((np.abs(y) - .7) / .22)), y)
    return y
if __name__ == '__main__':
    a = sys.argv[1:]; long = cams = None
    if '--long' in a: i = a.index('--long'); long = float(a[i + 1]); del a[i:i + 2]
    if '--cams' in a: i = a.index('--cams'); cams = json.load(open(a[i + 1])); del a[i:i + 2]
    shots, b = [], 0.
    for s in a[2:]:
        p, _, q = s.partition('@'); q = [float(v) for v in q.split(':')] if q else []; st = q[0] if q else 0.; en = q[1] if len(q) > 1 else json.load(open(p))['frames'].__len__() / 30; v = q[3] if len(q) > 3 else 1.; at = q[2] if len(q) > 2 else b; shots.append((p, st, en, at, v)); b = at + (en - st) / v
    y, used = track(a[0], shots, long, cams); y = finish(y); n = int((long or b) * R); y = y[:n]; q = int(.5 * R); y[-q:] *= np.linspace(1, 0, q)[:, None]; sf.write(a[1], y, R, subtype='PCM_16')
    e = [int(20 * np.log10(np.sqrt((y[i:i + R // 2] ** 2).mean()) + 1e-6)) for i in range(0, n, R // 2)]; print(len(used), 'sounds; level per half second', e, 'peak %.2f' % np.abs(y).max())
