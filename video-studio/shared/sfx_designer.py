#!/usr/bin/env python3
"""sfx_designer: builds own sound effects out of many bent, stretched and layered recordings. Every layer is data, the result is measured.
  sfx_designer.py missing lib 0722 1482 ...      which BigSoundBank recordings (CC0) are not in lib/<id>.ogg yet, with links for the USER to download (the site asks programs and AI not to fetch its audio files: bigsoundbank.com/ai.txt)
  sfx_designer.py scan lib                        length, loudest moment, brightness of every source (pick with numbers)
  sfx_designer.py render recipe.json out/         -> out/master.wav, out/layers.json, out/sources.md and the checks (exit 1 when one fails)
  sfx_designer.py compare a.wav b.wav ...      which sounds of a set are too much alike
  sfx_designer.py hear a.wav a.wav@0-1.5          a recognition model says what it sounds like (needs earshot's listen extra; one call at a time)
  sfx_designer.py mux picture.mp4 out/master.wav film.mp4
Recipe: see skills/sfx-designer/SKILL.md. Times in seconds, levels in dB, pitch as speed factor (0.5 = one octave down)."""
import json, os, subprocess, sys, glob
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly, stft, istft
from fractions import Fraction
R = 48000
db = lambda x: 10 ** (x / 20)
rms = lambda x, n=2400: np.sqrt(np.maximum(np.convolve((x ** 2).mean(1), np.ones(min(n, len(x))) / min(n, len(x)), 'same'), 0))
N = lambda s: max(1, int(round(s * R)))
_cache = {}

def load(path):
    if path not in _cache:
        x, r = sf.read(path, always_2d=True)
        if r != R: f = Fraction(R, r); x = resample_poly(x, f.numerator, f.denominator, axis=0)
        _cache[path] = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return _cache[path]

def flt(x, f, kind, order=2): return sosfilt(butter(order, np.clip(np.array(f, float) / (R / 2), 1e-4, .999), kind, output='sos'), x, axis=0)
def curve(points, n): p = np.array(points, float); return np.interp(np.arange(n) / R, p[:, 0], p[:, 1])
def warp(x, speed):  # speed: number, or [[t, speed], ...] over the time of the result
    if np.isscalar(speed): pos = np.arange(int(len(x) / speed)) * speed
    else:
        v = curve(speed, len(x) * 8); pos = np.cumsum(v) - v[0]; pos = pos[pos < len(x) - 1]
    if np.max(speed if np.isscalar(speed) else np.array(speed)[:, 1]) > 1.05: x = flt(x, min(21000, 21000 / np.max(speed if np.isscalar(speed) else np.array(speed)[:, 1])), 'lp', 4)
    i = np.arange(len(x)); return np.stack([np.interp(pos, i, x[:, c]) for c in (0, 1)], 1)
def stretch(x, k):  # longer (k > 1) at the same pitch; big values smear any noise into a soft cloud
    w = 4096; h = 1024; g = np.random.default_rng(1); out = []
    ph = None
    for c in (0, 1):
        S = stft(x[:, c], R, nperseg=w, noverlap=w - h)[2]; n = int(S.shape[1] * k); at = np.minimum(np.arange(n) / k, S.shape[1] - 1.001); a = at.astype(int); M = np.abs(S)
        mag = M[:, a] * (1 - (at - a)) + M[:, np.minimum(a + 1, M.shape[1] - 1)] * (at - a)
        if k > 3: ph = g.uniform(0, 2 * np.pi, mag.shape) if c == 0 else ph + g.uniform(-.6, .6, mag.shape)
        else:
            d = np.angle(S[:, np.minimum(a + 1, S.shape[1] - 1)]) - np.angle(S[:, a]); ph = np.cumsum(d, 1)
        out.append(istft(mag * np.exp(1j * ph), R, nperseg=w, noverlap=w - h)[1])
    return np.stack(out, 1)
def grains(x, dur, n, size=.08, speed=(.7, 1.4), curve_=None, seed=1):  # a swarm of tiny pieces of the source; curve_ [[t, density 0..1]]
    g = np.random.default_rng(seed); o = np.zeros((N(dur) + N(size * 3), 2)); d = curve(curve_ or [[0, 1], [dur, 1]], N(dur)); d = np.cumsum(d) / d.sum()
    e = rms(x); good = np.where(e > e.max() * .15)[0]
    for u in np.sort(g.random(n)):
        s = N(size * g.uniform(.5, 1.6)); a = good[int(g.integers(len(good)))]; q = warp(x[a:a + s * 2], g.uniform(*speed))[:s]; q = q * np.hanning(len(q))[:, None]; p = g.uniform(-.8, .8); i = int(np.searchsorted(d, u))
        q = q * np.array([1 - max(p, 0), 1 + min(p, 0)]) * g.uniform(.3, 1); o[i:i + len(q)] += q[:len(o) - i]
    return o
def resonate(x, notes, q=60):  # any noise starts to sing: narrow bands on chosen notes (Hz)
    o = np.zeros_like(x)
    for f in notes:
        y = flt(x, [f * (1 - .5 / q), f * (1 + .5 / q)], 'bp', 1); o += y / (np.sqrt((y ** 2).mean()) + 1e-9)
    return o * np.sqrt((x ** 2).mean()) / len(notes) ** .5
def tame(x, p=.6, ms=6):  # takes clicks and knocks out of a noise
    n = N(ms / 1000); e = np.sqrt(np.convolve((x ** 2).mean(1), np.hanning(2 * n) / n, 'same')) + 1e-5; g = (e / np.percentile(e, 60)) ** -p
    return x * np.minimum(np.convolve(g, np.ones(n) / n, 'same'), 1.5)[:, None]

def chain(x, ops, lib):
    for o in ops:
        k = o['op']
        if k == 'speed': x = warp(x, o['x'])
        elif k == 'stretch': x = stretch(x, o['x'])
        elif k == 'pitch': x = warp(stretch(x, o['x']), o['x'])          # higher or lower, same length
        elif k == 'reverse': x = x[::-1]
        elif k in ('lp', 'hp'): x = flt(x, o['f'], k, o.get('order', 2))
        elif k == 'band': x = flt(x, [o['f'] * 2 ** (-o.get('oct', 1) / 2), o['f'] * 2 ** (o.get('oct', 1) / 2)], 'bp')
        elif k == 'sweep':                                               # filter that opens or closes: [[t, Hz], ...]
            f = curve(o['f'], len(x)); out = np.zeros_like(x); h = N(.02); w = np.hanning(2 * h + 1)[:-1, None]; z = np.vstack([x, np.zeros((2 * h, 2))]); out = np.zeros_like(z)
            F = np.fft.rfftfreq(2 * h, 1 / R)
            for i in range(0, len(x), h):
                c = f[min(i, len(f) - 1)]; H = 1 / np.sqrt(1 + (F / c) ** 6); H = H if o.get('kind', 'lp') == 'lp' else np.sqrt(np.maximum(1 - H ** 2, 0)); out[i:i + 2 * h] += np.fft.irfft(np.fft.rfft(z[i:i + 2 * h] * w, axis=0) * H[:, None], 2 * h, axis=0)
            x = out[:len(x)]
        elif k == 'distort':
            y = x / (np.abs(x).max() + 1e-9) * db(o['drive']); y = np.clip(y, -1, 1) if o.get('mode') == 'hard' else np.tanh(y); x = x / (np.abs(x).max() + 1e-9) * (1 - o.get('mix', 1)) + y * o.get('mix', 1)
        elif k == 'env': x = x[:N(o['points'][-1][0])]; p = [[t, 0 if v <= -60 else db(v)] for t, v in o['points']]; x = x * curve(p, len(x))[:, None]
        elif k == 'trem': t = np.arange(len(x)) / R; f = curve(o['f'], len(x)) if isinstance(o['f'], list) else np.full(len(x), float(o['f'])); x = x * (1 - o.get('depth', .5) * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(f) / R)))[:, None]
        elif k == 'grains': x = grains(x, o['dur'], o['n'], o.get('size', .08), o.get('speed', (.7, 1.4)), o.get('density'), o.get('seed', 1))
        elif k == 'resonate': x = resonate(x, o['notes'], o.get('q', 60))
        elif k == 'tame': x = tame(x, o.get('p', .6), o.get('ms', 6))
        elif k == 'morph': y = load(f"{lib}/{o['with']}.ogg")[N(o.get('start', 0)):][:N(o.get('dur', 1))]; x = np.stack([fftconvolve(x[:, c], y[:, c]) for c in (0, 1)], 1)  # two sources melt into a third
        elif k == 'flange':
            t = np.arange(len(x)) / R; d = (o.get('ms', 3) * (1 + .8 * np.sin(2 * np.pi * o.get('f', .4) * t))) / 1000 * R; i = np.arange(len(x)); x = x + .8 * np.stack([np.interp(i - d * (1 + .1 * c), i, x[:, c]) for c in (0, 1)], 1)
        elif k == 'loop':
            h = min(N(o.get('join', .3)), len(x) // 3); w = np.sqrt(np.linspace(0, 1, h))[:, None]; s = x.copy(); s[:h] *= w; s[-h:] *= w[::-1]; y = np.zeros((N(o['dur']) + len(s), 2)); i = 0
            while i < N(o['dur']): y[i:i + len(s)] += s; i += len(s) - h
            x = y[:N(o['dur'])]
        elif k == 'echo':
            d = N(o.get('s', .18)); y = np.zeros((len(x) + d * o.get('n', 4), 2)); s = x
            for i in range(o.get('n', 4) + 1): y[i * d:i * d + len(s)] += s; s = flt(s, o.get('f', 3000), 'lp')[:, ::-1] * o.get('fb', .5)
            x = y
        elif k == 'width': m, s = x.mean(1, keepdims=True), (x[:, :1] - x[:, 1:]) / 2 * o['x']; x = np.hstack([m + s, m - s])
        else: raise SystemExit(f'unknown op {k}')
    return x

def source(s, lib):
    g = s.get('gen', 'sample')
    if g == 'sample': x = load(f"{lib}/{s['file']}.ogg"); a = N(s['start']) if s.get('start') else 0; assert a < len(x), f"{s['file']} is only {len(x) / R:.1f} s long, start {s['start']} is behind its end"; return x[a:a + N(s['dur'])] if 'dur' in s else x[a:]
    n = N(s['dur']); t = np.arange(n) / R
    if g == 'tone': f = curve(s['f'], n) if isinstance(s['f'], list) else np.full(n, float(s['f'])); p = 2 * np.pi * np.cumsum(f) / R; y = sum(np.sin(p * h) * a for h, a in s.get('partials', [[1, 1]])); return np.stack([y, y], 1)
    if g == 'noise': return np.random.default_rng(s.get('seed', 1)).standard_normal((n, 2)) * .2
    raise SystemExit(f'unknown source {g}')

QUIET = set()
def layer(l, lib):
    x = source(l['src'], lib)
    if 'file' in l['src'] and 'dur' in l['src']:  # a piece cut before the first sound is silence, and the level step would blow it up to pure noise
        w = load(f"{lib}/{l['src']['file']}.ogg"); q = 20 * np.log10((np.abs(x).max() + 1e-9) / (np.abs(w).max() + 1e-9)); q < -34 and l['name'] not in QUIET and (QUIET.add(l['name']), print(f"note: {l['name']} uses an almost silent piece of {l['src']['file']} ({q:.0f} dB): run scan and start later"))
    x = chain(x, l.get('chain', []), lib); a, b = l.get('fade', [.004, .05]); a, b = min(N(a), len(x) // 2), min(N(b), len(x) // 2); x = x.copy()
    x[:a] *= np.linspace(0, 1, a)[:, None] ** 1.5; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5
    x -= x.mean(0); e = rms(x); x = x / (e.max() + 1e-9) * db(l['gain']); p = l.get('pan', 0)
    if isinstance(p, list): v = curve(p, len(x)); x = x * np.stack([1 - np.maximum(v, 0) * .8, 1 + np.minimum(v, 0) * .8], 1)
    elif p: x = x * np.array([1 - max(p, 0) * .7, 1 + min(p, 0) * .7])
    i = N(l['at']) - (int(np.argmax(np.abs(x).max(1) > .5 * np.abs(x).max())) if l.get('hit') else len(x) if l.get('ends') else 0)
    return x, i

def room(sec, dark, seed): n = N(sec); g = np.random.default_rng(seed).standard_normal((n, 2)) * np.exp(-np.arange(n) / R * 6.9 / sec)[:, None]; g[:N(.008)] = 0; g = flt(flt(g, dark, 'lp'), 180, 'hp'); return g / np.sqrt((g ** 2).sum(0))

def spread(layers):  # "rep": one layer written once, played many times, never twice the same
    for l in layers:
        r = l.get('rep')
        if not r: yield l; continue
        g = np.random.default_rng(r.get('seed', 7)); T = r['times'] if 'times' in r else [l['at'] + sum(r['every'] * r.get('faster', 1) ** k for k in range(i)) for i in range(r['n'])]
        for i, t in enumerate(T):
            k = json.loads(json.dumps({a: b for a, b in l.items() if a != 'rep'})); k['name'] = f"{l['name']}-{i + 1}"; k['at'] = t + g.uniform(-1, 1) * r.get('jitter', 0)
            sp = r['speeds'][i % len(r['speeds'])] if 'speeds' in r else 1 + g.uniform(-1, 1) * r.get('bend', .08); k['chain'] = [{'op': 'speed', 'x': sp}] + k.get('chain', []); k['gain'] += g.uniform(-1, 1) * r.get('level', 1.5) + r.get('rise', 0) * i; k['pan'] = float(np.clip(g.uniform(-1, 1) * r.get('pan', .5), -1, 1)); yield k

def render(rec, lib):
    n = N(rec['length']); dry, wet, big = (np.zeros((n, 2)) for _ in range(3)); info = []; under = np.zeros((n, 2)); stems = []
    for l in spread(rec['layers']):
        x, i = layer(l, lib)
        if i < 0: print('note:', l['name'], f'starts {-i / R:.2f} s before the clip, its start is cut off'); x = x[-i:]; i = 0
        x = x[:max(0, n - i)]
        if not len(x): continue
        (under if l.get('duck') else dry)[i:i + len(x)] += x; wet[i:i + len(x)] += x * l.get('room', .15); big[i:i + len(x)] += x * l.get('hall', 0)
        info.append(dict(name=l['name'], role=l.get('role', ''), sound=l.get('sound', ''), at=round(i / R, 3), dur=round(len(x) / R, 2), file=l['src'].get('file', l['src'].get('gen')), ops=[o['op'] for o in l.get('chain', [])])); stems.append((l['name'], i, x))
    g = np.ones(n)
    for b in rec.get('beats', []):  # everything marked "duck" steps back for the hit
        a = N(b['t']); m = np.ones(n); m[max(0, a - N(.03)):a + N(.12)] = db(-b.get('duck', 9)); e = min(n, a + N(.7)); m[a + N(.12):e] = np.linspace(db(-b.get('duck', 9)), 1, max(0, e - a - N(.12))); g = np.minimum(g, m)
    o = dry + under * g[:, None]
    for src, sec, dark in ((wet, 1.1, 3800), (big, 3.2, 2800)):
        q = room(sec, dark, 3); o += np.stack([fftconvolve(src[:, c], q[:, c])[:n] for c in (0, 1)], 1)
    for b in rec.get('beats', []):  # a held breath right before the hit makes the hit bigger
        k = b.get('breath', 0)
        if k: a = N(b['t']) - 60; q = np.ones(n); q[max(0, a - N(k)):a] = db(-20); q = np.convolve(q, np.ones(240) / 240, 'same'); q[a + 60:] = 1; o *= q[:, None]
    o = flt(o, 32, 'hp'); lo = flt(o, 160, 'lp'); o = o + rec.get('phone', .35) * flt(np.tanh(lo * 4) / 4, 170, 'hp')  # overtones of the deep part: a phone cannot play 50 Hz
    t = rec.get('lufs', -14); c = rec.get('ceiling', -1.3); y = o
    for _ in range(6):
        l, _p = loud(y); y = y * db(t - l); e = np.abs(y).max(1); w = N(.004); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(e, w), 2 * w + 1).max(1); gr = np.minimum(1, db(c) / (from_ + 1e-9)); gr = np.convolve(np.pad(gr, w, mode='edge'), np.hanning(2 * w + 1) / np.hanning(2 * w + 1).sum(), 'valid'); y = y * gr[:, None]
        if abs(loud(y)[0] - t) < .3: break
    for a, b in rec.get('silence', []): a, b = N(a), N(b); f = N(.03); y[max(0, a - f):a] *= np.linspace(1, 0, a - max(0, a - f))[:, None]; y[a:b] = 0; e = min(n, b + f); y[b:e] *= np.linspace(0, 1, e - b)[:, None]
    f = N(rec.get('fade_out', .3)); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    return y, info, stems

def loud(x):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype('<f4').tobytes(), capture_output=True).stderr.decode().split('Summary')[-1]
    v = lambda k: float(next(l for l in p.splitlines() if k in l).split(':')[1].split()[0]); return v('I:'), v('Peak:')

def check(y, info, rec, lib):
    out = []; ok = lambda n, good, txt: out.append((n, bool(good), txt)); l, p = loud(y); ok('loudness', abs(l - rec.get('lufs', -14)) < 1, f'{l:.1f} LUFS'); ok('true peak', p <= -.8, f'{p:.1f} dB')
    e = 20 * np.log10(rms(y, 480) + 1e-7); hp = flt(y, 200, 'hp'); eh = 20 * np.log10(rms(hp, 480) + 1e-7)
    for b in rec.get('beats', []):
        i = N(b['t']); w = e[max(0, i - N(.12)):i + N(.2)]; before = np.median(e[max(0, i - N(.6)):max(1, i - N(.08))]); peak = w.max(); d = N(.012); a = max(d, i - N(.12)); z = 20 * np.log10(np.sqrt(np.convolve((y ** 2).mean(1), np.ones(d) / d)[:len(y)]) + db(peak - 26)); up = a + int(np.argmax(z[a + d:i + N(.2)] - z[a:i + N(.2) - d])) ; off = (up - i) / R * 1000
        ok(f"{b['name']}: on its frame", abs(off) <= 34, f'{off:+.0f} ms'); ok(f"{b['name']}: stands out", peak - before >= b.get('jump', 6), f'+{peak - before:.0f} dB'); q = eh[max(0, i - N(.05)):i + N(.2)].max(); ok(f"{b['name']}: audible on a phone", peak - q < 12, f'{q - peak:.0f} dB above 200 Hz')
    for a, b in rec.get('silence', []): ok(f'silence {a}-{b}', np.abs(y[N(a) + 200:N(b) - 200]).max() < .001, 'real silence')
    F = np.abs(np.fft.rfft(y.mean(1))) ** 2; f = np.fft.rfftfreq(len(y), 1 / R); s = lambda a, b: 100 * F[(f >= a) & (f < b)].sum() / F.sum(); ok('soft for the ear', s(2500, 6000) < 22 and s(6000, 20000) < 12, f'{s(2500, 6000):.0f}% sharp, {s(6000, 20000):.0f}% hiss'); ok('mono safe', np.corrcoef(y[:, 0], y[:, 1])[0, 1] > .2, f'{np.corrcoef(y[:, 0], y[:, 1])[0, 1]:.2f}')
    for n in sorted({i['sound'] for i in info if i['sound']}):
        m = [i for i in info if i['sound'] == n]; files = {i['file'] for i in m} - {'tone', 'noise'}; ok(f'{n}: own sound', len(files) >= 4, f'{len(m)} layers from {len(files)} recordings')
    for b in rec.get('beats', []):  # the way to the hit has to climb, never sag
        w = b.get('climb')
        if w: q = [np.median(e[N(b['t'] - w + w * k / 4):N(b['t'] - w + w * (k + 1) / 4) - (N(.09) if k == 3 else 0)]) for k in range(4)]; ok(f"{b['name']}: the way there climbs", all(q[k + 1] > q[k] - 1 for k in range(3)) and q[3] - q[0] >= 4, ' '.join(f'{v:.0f}' for v in q))
    raw = [i['name'] for i in info if i['file'] not in ('tone', 'noise') and len(i['ops']) < 2]; ok('every layer changed (2+ steps)', not raw, ', '.join(raw[:5]) or 'all'); return out

HEAR = '''
import sys, glob, soundfile as sf, torch
from scipy.signal import resample_poly
from transformers import ASTForAudioClassification as M, ASTFeatureExtractor as F
P = [d for d in glob.glob('/root/.cache/earshot/hf/**/snapshots/*', recursive=True) if 'ast-fine' in d]; P = P[0] if P else 'MIT/ast-finetuned-audioset-10-10-0.4593'; fe, m = F.from_pretrained(P), M.from_pretrained(P).eval()
BAD = 'knock tap typewriter animal bird dog cat whale cow insect frog snake rodent mosquito chicken doorbell ding-dong siren coin alarm vehicle car truck train aircraft engine squeak squeal whistle gunshot machine speech laughter grunt burp cough toilet drill sewing horse clip-clop'.split()   # what the user does not want to hear by accident
def cut(a):
    f, *t = a.split('@'); x, r = sf.read(f, always_2d=True); x = x.mean(1)
    if t: s, e = map(float, t[0].split('-')); x = x[int(s * r):int(e * r)]
    return resample_poly(x, 16000, r)
A = sys.argv[1:]; K = 4   # four at a time and one line out per sound: a list of 100 shows where it is
for i in range(0, len(A), K):
    with torch.inference_mode(): P = torch.sigmoid(m(**fe([cut(a) for a in A[i:i + K]], sampling_rate=16000, return_tensors='pt')).logits)
    for a, p in zip(A[i:i + K], P):
        v, k = p.topk(12); T = [(m.config.id2label[int(n)], float(q)) for q, n in zip(v, k)]; bad = [f'{n} {q:.2f}' for n, q in T if q >= .06 and any(b in n.lower().replace(',', ' ').split() or ('-' in b and b in n.lower()) for b in BAD)]
        print(a, '|', ', '.join(f'{n} {q:.2f}' for n, q in T[:6]), '| CHANGE: ' + ', '.join(bad) if bad else '| fine', flush=True)
'''
def main():
    c, a = sys.argv[1], sys.argv[2:]
    if c in ('missing', 'fetch'):                # never downloads: robots.txt since 2026-12-24 closes /UPLOAD/ to every program, one file at a time included
        L = [i for i in a[1:] if not os.path.exists(f'{a[0]}/{i}.ogg')]; print(len(a) - 1 - len(L), 'there,', len(L), 'missing')
        if L: print('The user downloads them: free account at https://bigsoundbank.com/account/ , heart on each page below, then "Download favorites" (one zip, OGG). Save each as <number>.ogg in', a[0]); [print(f'https://bigsoundbank.com/s{i}.html') for i in L]; sys.exit(1)
    elif c == 'scan':
        for p in sorted(glob.glob(f'{a[0]}/*.ogg')):
            x = load(p); e = rms(x); on = np.where(e > e.max() * .1)[0]; F = np.abs(np.fft.rfft(x[:R * 20].mean(1))) ** 2; f = np.fft.rfftfreq(min(len(x), R * 20), 1 / R); print(f'{os.path.basename(p)[:-4]}  {len(x) / R:5.1f} s  sounds {on[0] / R:.2f}-{on[-1] / R:.1f}  loudest {e.argmax() / R:.2f}  brightness {(F * f).sum() / F.sum():5.0f} Hz  jumpy {20 * np.log10(e.max() / (np.median(e) + 1e-6)):.0f} dB')
    elif c == 'render':
        rec = json.load(open(a[0])); lib = os.environ.get('SFX_LIB') or os.path.join(os.path.dirname(os.path.abspath(a[0])), 'lib'); os.makedirs(a[1], exist_ok=True); y, info, _s = render(rec, lib); sf.write(f'{a[1]}/master.wav', y, R, subtype='PCM_24'); json.dump(info, open(f'{a[1]}/layers.json', 'w'), indent=0)
        ids = sorted({i['file'] for i in info} - {'tone', 'noise'}); open(f'{a[1]}/sources.md', 'w').write('Recordings: BigSoundBank (Joseph Sardin), CC0\n' + '\n'.join(f'- {i} {rec.get("names", {}).get(i, "")}' for i in ids) + '\n')
        r = check(y, info, rec, lib)
        for n, g, t in r: print('ok  ' if g else 'FAIL', n, '|', t)
        bad = sum(not g for _, g, _ in r); print(f'{len(info)} layers, {len(ids)} recordings, {len(r) - bad}/{len(r)} checks'); sys.exit(bad > 0)
    elif c == 'hear':
        q = subprocess.run([os.path.expanduser('~/earshot-venv/bin/python'), '-W', 'ignore', '-c', HEAR, *a], stderr=subprocess.PIPE, text=True)
        if q.returncode: sys.exit('hear did NOT listen: ' + (q.stderr.strip().splitlines() or ['?'])[-1] + '\nonce per machine: ~/earshot-venv/bin/python -m pip install transformers torch scipy soundfile --extra-index-url https://download.pytorch.org/whl/cpu')
    elif c == 'compare':  # which sounds of a set are too much alike: 1.00 = the same, above .97 give one of them its own material
        def print_(p):
            x = load(p).mean(1); x = x[np.argmax(np.abs(x) > np.abs(x).max() * .03):][:R * 3]; h = 1024; w = np.hanning(2 * h); k = np.geomspace(60, 12000, 33); f = np.fft.rfftfreq(2 * h, 1 / R); G = np.array([[(S[(f >= u) & (f < v)].sum()) for u, v in zip(k, k[1:])] for S in (np.abs(np.fft.rfft(x[i:i + 2 * h] * w)) ** 2 for i in range(0, max(1, len(x) - 2 * h), h))]); G = G / G.sum(1).max(); G = np.maximum(10 * np.log10(G + 1e-9), -60) + 60; return G
        F_ = {p: print_(p) for p in a}; L_ = max(len(g) for g in F_.values()); V = {p: np.pad(g, ((0, L_ - len(g)), (0, 0))).ravel() for p, g in F_.items()}; Q = sorted(((float(V[p] @ V[q] / np.linalg.norm(V[p]) / np.linalg.norm(V[q])), p, q) for i, p in enumerate(a) for q in a[i + 1:]), reverse=True)
        nm = lambda p: os.path.basename(os.path.dirname(os.path.abspath(p))) if p.endswith('master.wav') else os.path.basename(p)
        for v, p, q in Q[:12]: print(f'{v:.2f}', 'TOO ALIKE' if v > .97 else '', nm(p), '<->', nm(q))
    elif c == 'mux': subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a[0], '-i', a[1], '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', a[2]], check=True)
if __name__ == '__main__': main()
