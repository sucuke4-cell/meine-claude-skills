"""Mixes what the aura played (written down by driver.luau), heard from the camera: N = once, H = the loops, one line per picture and loop. Volumes are the ones of the game
(Tones.luau), the loops run on without a break as in Roblox."""
import json, os, re
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
R = 48000; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def mix(J, folder, out, lufs=-15.):
    LIST = {m[1]: float(m[4]) for m in re.finditer(r'(\w+) = \{ ([\d.]+), ([\d.]+), ([\d.]+)(?:, true)? \}', open(ROOT + '/src/AuraKit/Tones.luau').read())}
    n = int((J['long'] + 1.5) * R); dry, wet = np.zeros((n, 2)), np.zeros((n, 2)); cache = {}
    def wav(k):
        if k not in cache: cache[k] = sf.read(f'{folder}/{k}.wav')[0]
        return cache[k]
    def ears(f, p, near):
        v = np.array(J['plan'][min(len(J['plan']) - 1, max(0, f))]['v'][:12]); d = np.array(p) - v[:3]; far = np.linalg.norm(d); a = (np.clip(d @ v[[3, 6, 9]] / (far + 1e-6) * .7, -.7, .7) + 1) * np.pi / 4; g = (min(1, near / max(near, far))) * 1.41; return g * np.cos(a), g * np.sin(a), min(.45, .07 + far / 170)
    for name, t, x, y, z, loud, speed in J['sounds']:
        s = wav(name); s = np.interp(np.arange(0, len(s) - 1, speed), np.arange(len(s)), s); l, r, w = ears(int(t * 30), (x, y, z), 26); o = int(t * R); s = s[:n - o, None] * np.array([l, r]) * LIST[name] * loud; dry[o:o + len(s)] += s; wet[o:o + len(s)] += s * w
    rows = {}
    for who, name, f, x, y, z, loud, speed in J['loops']: rows.setdefault((who, name), []).append((f, x, y, z, loud, speed))
    N = R // 30
    for (who, name), L in rows.items():
        s = wav(name); F = np.array(L); f0 = 0
        cuts = [0] + [i + 1 for i in range(len(F) - 1) if F[i + 1, 0] - F[i, 0] > 1] + [len(F)]
        for a, b in zip(cuts, cuts[1:]):
            q = F[a:b]; m = (len(q) + 1) * N; at = np.arange(m) / N; k = np.arange(len(q)); sp = np.interp(at, k, q[:, 5]); pos = np.cumsum(sp) % len(s); y = np.interp(pos, np.arange(len(s) + 1), np.append(s, s[0]))
            e = np.array([ears(int(v[0]), v[1:4], 14) for v in q]); vol = np.append(q[:, 4], 0) * LIST[name]; vol[0] = 0; g = np.interp(at, np.arange(len(vol)), vol); o = int(q[0, 0]) * N; m = min(m, n - o)
            for c in (0, 1): z = y * g * np.interp(at, k, e[:, c]); dry[o:o + m, c] += z[:m]; wet[o:o + m, c] += z[:m] * np.interp(at, k, e[:, 2])[:m]
    rng = np.random.default_rng(3); m = int(1.4 * R); ir = rng.normal(size=(m, 2)) * np.exp(-np.arange(m) / R * 4.6)[:, None]; ir = sosfilt(butter(2, [160, 3200], 'band', fs=R, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    y = dry + .6 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:n] for c in (0, 1)], 1); y = sosfilt(butter(2, 30, 'high', fs=R, output='sos'), y, axis=0); y = y[:int(J['long'] * R)]
    w = int(.4 * R)
    for _ in range(4):
        q = (y ** 2).mean(1); L = np.sqrt(q[:len(q) // w * w].reshape(-1, w).mean(1)); L = L[L > L.max() * .1]; y = y * 10 ** ((lufs - 20 * np.log10(np.sqrt((L ** 2).mean()) + 1e-9)) / 20); y = np.where(np.abs(y) > .62, np.sign(y) * (.62 + .24 * np.tanh((np.abs(y) - .62) / .24)), y)
    sf.write(out, y, R, subtype='PCM_16'); half = [int(20 * np.log10(np.sqrt((y[i:i + R // 2] ** 2).mean()) + 1e-6)) for i in range(0, len(y), R // 2)]; print('level per half second', half, 'peak %.2f' % np.abs(y).max())
