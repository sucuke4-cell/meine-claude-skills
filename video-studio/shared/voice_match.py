#!/usr/bin/env python3
"""Which of our free voices comes closest to the narrator of a reference? For the kind of voice (height, liveliness, brightness, tempo), never to imitate a real person. Run in video-studio after setup.sh.
  python3 shared/voice_match.py <reference video or sound> [out folder for the best three] [man|woman]
Speech without loud music works best. First all voices, then blends and tempo of the best ones. The numbers only sort, the ear decides: in a test with one of our own voices the true one came second of 14 (other sentence)."""
import json, os, subprocess, sys, numpy as np, librosa, soundfile as sf
from kokoro_onnx import Kokoro
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices/'); src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None; who = sys.argv[3] if len(sys.argv) > 3 else ''; k = Kokoro(H + 'kokoro.onnx', H + 'voices.bin')
T = 'In this town, every single person had a battery floating above their head.'
def feat(y, sr):
    y = librosa.resample(y, orig_sr=sr, target_sr=16000) if sr != 16000 else y; f, v, _ = librosa.pyin(y, fmin=60, fmax=450, sr=16000, frame_length=1024, hop_length=256); f = f[v & ~np.isnan(f)]
    if len(f) < 20: sys.exit('no speech found in the reference')
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=256)); c = librosa.feature.spectral_centroid(S=S, sr=16000)[0]; r = librosa.feature.rms(S=S, frame_length=1024)[0]; a = r > np.percentile(r, 30)
    return np.array([np.median(f), max(2, np.subtract(*np.percentile(f, [75, 25]))), np.median(c[a]), len(librosa.onset.onset_detect(y=y, sr=16000, hop_length=256)) / (a.sum() * 256 / 16000)])
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-t', '40', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); ref = feat(a, 16000); W = np.array([4, 1, 1.5, 1])
show = lambda f: f'height {f[0]:.0f} Hz, spread {f[1]:.0f}, bright {f[2]:.0f}, tempo {f[3]:.1f}'; print('reference:', show(ref))
def tryit(c):
    n, st, sp, l = c; s, sr = k.create(T, voice=st, speed=sp, lang=l); f = feat(s.astype(np.float32), sr); return float((np.abs(np.log(f / ref)) * W).sum()), n, sp, f, s, sr
def run(C): return sorted(map(tryit, C), key=lambda r: r[0])
lang = lambda v: 'en-gb' if v[0] == 'b' else 'en-us'; DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice_match.json'); db = json.load(open(DB)) if os.path.exists(DB) else {}
V = [v for v in np.load(H + 'voices.bin').files if v[:2] in {'man': ('am', 'bm'), 'woman': ('af', 'bf')}.get(who, ('am', 'bm', 'af', 'bf'))]
if not who: V = [v for v in V if (v[1] == 'f') == (ref[0] > 165)]
for v in V:   # our voices never change: each one is measured once and kept
    if v not in db: db[v] = [round(float(x), 2) for x in tryit((v, v, 1., lang(v)))[3]]; json.dump(db, open(DB, 'w'), indent=0)
R = sorted(((float((np.abs(np.log(np.array(db[v]) / ref)) * W).sum()), v, 1., np.array(db[v]), None, 0) for v in V), key=lambda r: r[0]); A, B, C = (r[1] for r in R[:3]); g = k.get_voice_style; l = lang(A)
R = sorted(R + run([(f'{A}*.6+{o}*.4', .6 * g(A) + .4 * g(o), 1., l) for o in (B, C)] + [(A, A, s, l) for s in (.88, 1.12)]), key=lambda r: r[0])
for i, (d, n, sp, f, s, sr) in enumerate(R[:8]):
    print(f'{d:.2f} {n} speed {sp}: {show(f)}')
    if out and i < 3 and s is None: s, sr = k.create(T, voice=n, speed=sp, lang=lang(n))
    if out and i < 3: os.makedirs(out, exist_ok=True); sf.write(f'{out}/{i + 1}_{n.replace("*", "")}_{sp}.wav', s, sr)
