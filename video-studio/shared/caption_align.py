#!/usr/bin/env python3
"""caption_align.py <episode> — put every one-word caption EXACTLY on the spoken word (skill: story-video-studio / short-form, 2026-12-01).
Before: make_vo.py spread the words of a line over its duration by word length (an estimate — words popped a bit early or late).
Now: each VO line wav is transcribed with faster-whisper (already installed, model 'small', CPU, word timestamps); the heard words are
matched to the script words (we know the exact text) with difflib; matched script words get the real start time, words whisper missed
are interpolated between their matched neighbours. A word stays on screen until the next word starts (last word: until the line ends).
Rewrites timeline.json captions in place and prints how far the captions moved. Runs in build.sh right after make_vo.py.
(Lighter alternative to WhisperX — decision log 2026-12-01: WhisperX needs PyTorch/GPU, faster-whisper is enough for known text.)"""
import difflib, json, os, re, sys
import numpy as np
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
try:
    from faster_whisper import WhisperModel
except ImportError:
    sys.exit('caption_align: faster-whisper missing (pip install faster-whisper) — captions stay estimated')
import soundfile as sf
from scipy.signal import resample_poly
ep = sys.argv[1].rstrip('/'); P = os.path.join(ep, 'timeline.json'); TL = json.load(open(P))
norm = lambda w: re.sub(r'[^a-z0-9äöüß]', '', w.lower())   # crew1 (German): keep umlauts; language comes from timeline.json 'lang'
model = WhisperModel(os.environ.get('ALIGN_MODEL', 'small'), device='cpu', compute_type='int8')
caps = TL['captions']; moved = []; done = 0
for key, v in TL['vo'].items():
    idx = [i for i, c in enumerate(caps) if c['spk'] == v['spk'] and c['start'] >= v['start'] - 0.01 and c['start'] < v['start'] + v['dur'] + 0.01]
    if not idx: continue
    if not v.get('file'): continue                      # song / music slots (fries1) have no voice file
    y, sr = sf.read(os.path.join(ep, v['file'])); y = (y.mean(1) if y.ndim > 1 else y).astype(np.float32)
    if sr != 16000: y = resample_poly(y, 16000, sr).astype(np.float32)
    segs, _ = model.transcribe(y, language=TL.get('lang', 'en'), word_timestamps=True, initial_prompt=v['text'], vad_filter=False)
    heard = [(w.start, w.end, norm(w.word)) for s in segs for w in (s.words or []) if norm(w.word)]
    words = [caps[i]['text'] for i in idx]; script = [norm(w) for w in words]
    hn = [h[2] for h in heard]; t_start = [None] * len(script)
    for a, b, n in difflib.SequenceMatcher(None, script, hn, autojunk=False).get_matching_blocks():
        for k in range(n): t_start[a + k] = heard[b + k][0]
    for k, w in enumerate(script):   # fuzzy pass: 'kitty' vs 'kittycat', numbers vs words
        if t_start[k] is None:
            for s0, e0, h in heard:
                if h and w and (h.startswith(w[:4]) or w.startswith(h[:4])) and (k == 0 or t_start[k - 1] is None or s0 > t_start[k - 1]): t_start[k] = s0; break
    known = [(k, t) for k, t in enumerate(t_start) if t is not None]
    if len(known) < max(1, len(script) // 3): continue   # whisper heard too little → keep the estimate for this line
    est = [caps[i]['start'] - v['start'] for i in idx]
    for k in range(len(script)):   # interpolate misses between matched neighbours (fallback: shift the estimate)
        if t_start[k] is None:
            prev = max([(kk, t) for kk, t in known if kk < k], default=None); nxt = min([(kk, t) for kk, t in known if kk > k], default=None)
            if prev and nxt: t_start[k] = prev[1] + (nxt[1] - prev[1]) * (k - prev[0]) / (nxt[0] - prev[0])
            elif prev: t_start[k] = prev[1] + (est[k] - est[prev[0]])
            else: t_start[k] = max(0.0, nxt[1] - (est[nxt[0]] - est[k]))
    for k in range(1, len(t_start)): t_start[k] = max(t_start[k], t_start[k - 1] + 0.06)   # keep the order, ≥ 2 frames per word
    for k, i in enumerate(idx):
        new = round(v['start'] + min(t_start[k], v['dur'] - 0.05), 3); moved.append(abs(new - caps[i]['start'])); caps[i]['start'] = new
    for k, i in enumerate(idx): caps[i]['end'] = round(caps[idx[k + 1]]['start'], 3) if k + 1 < len(idx) else round(v['start'] + v['dur'], 3)
    done += 1
json.dump(TL, open(P, 'w'), indent=1)
m = np.array(moved) if moved else np.zeros(1)
print(f'CAPTION ALIGN {ep}: {done}/{len(TL["vo"])} lines aligned to the spoken words · captions moved by {m.mean() * 1000:.0f} ms on average (max {m.max() * 1000:.0f} ms)')
