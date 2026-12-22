"""word times + mouth curves (24 fps) for every spoken line -> words.json, mouth.json"""
import json, numpy as np, soundfile as sf, re, difflib
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
T = json.load(open('timeline.json')); m = WhisperModel('base.en', compute_type='int8'); W = {}; Q = {}
SH = {**{c: dict(jaw=.62) for c in 'a'}, **{c: dict(jaw=.30, ee=.55) for c in 'eiy'}, **{c: dict(jaw=.38, oo=.75) for c in 'ou'}, 'w': dict(jaw=.12, oo=.9), **{c: dict(press=.9) for c in 'mbp'}, **{c: dict(jaw=.08, press=.35, lipup=.1) for c in 'fv'}, 'r': dict(jaw=.18, oo=.35), 'l': dict(jaw=.28)}
for k, v in T['vo'].items():
    f = v['file']; src = f[6:-4]
    if src != k and src in W: continue
    s, sr = sf.read(f); x = resample_poly(s, 16000, sr).astype(np.float32); g = [w for q in m.transcribe(np.pad(x, 8000), word_timestamps=True, beam_size=5)[0] for w in q.words]
    ref = v['text'].split(); n = lambda a: re.sub(r'[^a-z]', '', a.lower()); A = [n(a) for a in ref]; B = [n(w.word) for w in g]; tm = [None] * len(ref); d = len(s) / sr
    for i, j, c in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for q in range(c): tm[i + q] = [max(0, g[j + q].start - .5), min(d, g[j + q].end - .5)]
    miss = [A[i] for i in range(len(A)) if tm[i] is None]
    for i in range(len(tm)):
        if tm[i] is None:
            a = tm[i - 1][1] if i else 0.; nx = next((j for j in range(i + 1, len(tm)) if tm[j]), None); b = tm[nx][0] if nx else d; c = (nx or len(tm)) - i; tm[i] = [a, a + (b - a) / c]
    W[src] = [[w, round(a, 3), round(b, 3)] for w, (a, b) in zip(ref, tm)]; print(src, 'HEARD:', ' '.join(w.word.strip() for w in g), '| missing', miss)
    N = int(d * 24) + 2; out = {q: np.zeros(N) for q in ('jaw', 'ee', 'oo', 'press', 'lipup')}; rm = np.array([np.sqrt(np.mean(s[int(i / 24 * sr):int((i + 1.6) / 24 * sr)] ** 2)) if int(i / 24 * sr) < len(s) - 50 else 0 for i in range(N)]); rm = np.clip(rm / (np.percentile(rm, 88) + 1e-9), 0, 1.15)
    for w, a, b in W[src]:
        L = [c for i, c in enumerate(n(w)) if not (c == 'e' and i == len(n(w)) - 1 and i > 1)]; 
        for i in range(N):
            t = (i + .5) / 24
            if a <= t < b and L: 
                for q, z in SH.get(L[min(len(L) - 1, int((t - a) / (b - a) * len(L)))], dict(jaw=.16, ee=.15)).items(): out[q][i] = z * (1 if q == 'press' else .35 + .65 * rm[i])
    Q[src] = {q: [round(float(z), 3) for z in np.convolve(np.pad(o, 1), (.22, .56, .22), 'valid')] for q, o in out.items()}
json.dump(W, open('words.json', 'w')); json.dump(Q, open('mouth.json', 'w'))
