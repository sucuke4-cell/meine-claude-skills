#!/usr/bin/env python3
"""The voice samples that german_voice.py copies: our narrator and the crew1 cast. They lie in voice_refs/*.flac (in git, own Kokoro voices, no real person) and setup.sh puts them into voices/.
  python3 shared/voice_refs.py        makes them again, only needed when one is missing or a new cast voice is added below (run in video-studio, after setup.sh)
Why: until 2026-12-30 they were in no repo and the German voice could not be made in a new session."""
import os, sys, numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
from kokoro_onnx import Kokoro
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); O = H + '/voice_refs/'; os.makedirs(O, exist_ok=True); k = Kokoro(H + '/voices/kokoro.onnx', H + '/voices/voices.bin')
def polish(s, sr):   # the same as in the story videos (episodes/mog1/make_vo.py)
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s); s = s + .5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s); e = np.abs(s); return s * np.where(e > .25, .25 / np.maximum(e, 1e-6), 1.) ** .4
def save(name, s, sr): s = s / np.abs(s).max() * .85; sf.write(O + name + '.flac', s, sr); print(name, round(len(s) / sr, 1), 's')
parts = []   # narrator: am_adam at .82, six semitones up (fixed since the first video)
for t in ('In Chiselton, every argument is settled with a mog battle.', 'Last slice of pizza? Mog battle. Parking spot? Mog battle.', 'The mayor won the election with his side profile.', "Then there's Wes. Wes has never won a mog battle.", 'He lost to a door. He lost to a toddler.'):
    s, sr = k.create(t, voice='am_adam', speed=.82, lang='en-us'); s = polish(resample_poly(s, 1000, 1414), sr); parts += [s / np.abs(s).max(), np.zeros(int(sr * .35))]
save('narrator_ref', np.concatenate(parts), sr)
T = 'Okay, listen. I have been thinking about this all day, and honestly, I think we should just sit down, talk it through, and settle it together. Fair?'
for name, v, sp, (up, down) in (('jonas', 'am_puck', 1, (1000, 1120)), ('emre', 'am_fenrir', 1, (1, 1)), ('yusuf', 'am_michael', 1, (1, 1)), ('dilara', 'af_bella', 1, (1, 1)), ('hakan', 'am_onyx', .95, (1080, 1000))):
    s, sr = k.create(T, voice=v, speed=sp, lang='en-us'); save(name, resample_poly(s, up, down), sr)
