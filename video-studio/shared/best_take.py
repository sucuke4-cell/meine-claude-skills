#!/usr/bin/env python3
"""Which take of a spoken line is right? Listens to each one and compares it with the wanted text (finds swallowed, invented and wrong words).
  python3 best_take.py "The wanted text." de take1.wav take2.wav ...
Best first. 1.00 = every word as written. It does not judge the feeling of the voice."""
import difflib, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
want, lang, *F = sys.argv[1:]; m = WhisperModel('small', compute_type='int8')
def n(s): return re.sub(r'[^a-z0-9äöüß ]', '', s.lower()).split()
R = []
for f in F:
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    seg, info = m.transcribe(a, language=lang, beam_size=5); h = ' '.join(s.text.strip() for s in seg); R.append((round(difflib.SequenceMatcher(None, n(want), n(h)).ratio(), 2), round(info.duration, 2), f, h))
for r in sorted(R, reverse=True): print(*r)
