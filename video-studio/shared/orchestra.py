"""Real-instrument scores for our videos (skill: orchestra-score).
Uses the MIT sampler of Lemo-Opuscar (~/lemo-opuscar, install: skill opuscar-styles) with CC0 orchestra samples (VSCO 2 CE).
  from orchestra import S, score_to_mono
  S.seed(7); x = S.render([(0, 'cellos', 'D3', 4, .5, 0)], dur=6); x = S.room(x, size=.7, mix=.3)
  bed = score_to_mono(x, 48000)   # mono float array at our foley SR, ready for make_audio.py
"""
import os, sys
import numpy as np
LIB = os.environ.get('LEMO_OPUSCAR_HOME', os.path.expanduser('~/lemo-opuscar'))
if not os.path.isdir(os.path.join(LIB, 'core', 'audio')):
    raise SystemExit(f'orchestra: Lemo-Opuscar not found at {LIB} — install it (skill opuscar-styles): '
                     'git clone + sh tools/fetch.sh instruments vsco2ce')
sys.path.insert(0, LIB)
from core.audio import sampler as S   # noqa: E402

def score_to_mono(x, sr=48000):
    """(N,2) at 48 kHz → mono at sr."""
    m = x.mean(axis=1) if x.ndim == 2 else x
    if sr != 48000: m = np.interp(np.arange(0, len(m), 48000 / sr), np.arange(len(m)), m)
    return m.astype(np.float64)
