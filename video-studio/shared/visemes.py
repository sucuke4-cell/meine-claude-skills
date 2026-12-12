"""Lip-sync data from the real voice audio (skill: lip-sync).
usage: python3 shared/visemes.py episodes/<ep>   → writes episodes/<ep>/visemes.json
For every VO line in timeline.json and every 1/30 s frame it picks a mouth shape from the audio:
  ''  = closed (silence, m/b/p pauses)   'e' = wide/flat (bright sounds: e, i, s, sh)
  'o' = round (dark, low sounds: o, u, w)   'a' = open (loud vowels)
Loudness decides open vs closed, the spectral centroid decides wide (bright) vs round (dark). Smoothed so the
mouth never flickers faster than ~12 shapes/s and closes briefly between words."""
import json, os, sys
import numpy as np
import soundfile as sf
EP = sys.argv[1]; TL = json.load(open(os.path.join(EP, 'timeline.json'))); FPS = 30
out = {}
for key, v in TL['vo'].items():
    if not v.get('file'): continue                      # song / music slots (fries1) have no voice file
    f = os.path.join(EP, v['file'])
    if not os.path.exists(f): continue
    s, sr = sf.read(f); s = s if s.ndim == 1 else s.mean(axis=1); hop = sr // FPS; n = int(np.ceil(len(s) / hop))
    rms, cen = np.zeros(n), np.zeros(n)
    for i in range(n):
        w = s[i * hop:(i + 1) * hop + hop // 2]
        if len(w) < 32: continue
        rms[i] = np.sqrt(np.mean(w ** 2)); sp = np.abs(np.fft.rfft(w * np.hanning(len(w)))); fr = np.fft.rfftfreq(len(w), 1 / sr)
        cen[i] = (sp * fr).sum() / (sp.sum() + 1e-9)
    if rms.max() <= 0: continue
    r = rms / np.percentile(rms[rms > 0], 95); r = np.convolve(r, [0.25, 0.5, 0.25], 'same')
    # TEXT-DRIVEN shapes (TTS voices are too even for audio-only shapes): letters → mouth shapes, spread over the VOICED frames in order,
    # silence (and the valleys between syllables) stays closed; loud frames open a bit wider.
    LET = {**{c: 'a' for c in 'aäh'}, **{c: 'e' for c in 'eiyäsczxtdnlrkgj'}, **{c: 'o' for c in 'ouüöwq'}, **{c: '' for c in 'mbp'}, 'f': 'e', 'v': 'e'}
    letters = [LET.get(ch, 'e') for ch in v['text'].lower() if ch.isalpha()]
    voiced = [i for i in range(n) if r[i] >= 0.2]
    codes = [''] * n
    for j, i in enumerate(voiced):
        k = int(j / max(1, len(voiced)) * len(letters)); c = letters[min(k, len(letters) - 1)] if letters else 'a'
        lo, hi = max(0, i - 3), min(n, i + 4); dip = r[i] < 0.55 * r[lo:hi].max() and r[i] <= r[max(0, i - 1)] and r[i] <= r[min(n - 1, i + 1)]
        if dip: c = ''
        elif c == 'e' and r[i] > 0.85: c = 'a'
        codes[i] = c
    # no single-frame flicker: a shape must last ≥ 2 frames (else take the previous)
    for i in range(1, n - 1):
        if codes[i] != codes[i - 1] and codes[i] != codes[i + 1]: codes[i] = codes[i - 1]
    out[key] = ''.join(c or '_' for c in codes)
json.dump({'fps': FPS, 'lines': out}, open(os.path.join(EP, 'visemes.json'), 'w'))
print(f"visemes: {len(out)} lines → {EP}/visemes.json")
