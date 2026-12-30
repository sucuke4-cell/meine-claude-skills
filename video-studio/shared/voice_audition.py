#!/usr/bin/env python3
"""The user picks the voice of a new character by ear: one sentence in several voices. Run in video-studio after setup.sh.
  python3 shared/voice_audition.py <folder> "The sentence." girl|woman|boy|man|all [speed=1.0] [semitones=0]
Files are numbered in the order in which they are named in the chat. English voices (Kokoro, free); German: german_voice.py."""
import os, sys, numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
from kokoro_onnx import Kokoro
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices/'); out, text, kind = sys.argv[1:4]; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.; semi = float(sys.argv[5]) if len(sys.argv) > 5 else {'girl': 2, 'boy': 3}.get(kind, 0.)
F = ['af_heart', 'af_bella', 'af_sarah', 'af_nova', 'bf_emma', 'af_kore']; M = ['am_liam', 'am_puck', 'am_michael', 'am_fenrir', 'am_eric', 'bm_george']; os.makedirs(out, exist_ok=True); k = Kokoro(H + 'kokoro.onnx', H + 'voices.bin')
def polish(s, sr): s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s); s = s + .5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s); e = np.abs(s); s = s * np.where(e > .25, .25 / np.maximum(e, 1e-6), 1.) ** .4; return s / np.abs(s).max() * .8
for i, v in enumerate({'girl': F, 'woman': F, 'boy': M, 'man': M}.get(kind, F + M), 1):
    s, sr = k.create(text, voice=v, speed=speed / 2 ** (semi / 12), lang='en-gb' if v[0] == 'b' else 'en-us'); s = polish(resample_poly(s, 1000, round(1000 * 2 ** (semi / 12))), sr); sf.write(f'{out}/{i}_{v}.wav', s, sr); print(i, v, round(len(s) / sr, 1), 's')
