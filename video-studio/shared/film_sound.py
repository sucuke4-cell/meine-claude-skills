#!/usr/bin/env python3
"""Puts a sound file under a film at a wished loudness; the peak is measured in the FINISHED file (AAC makes peaks higher) and stays at or below -1 dB.
  python3 film_sound.py <film.mp4> <sound.wav> <out.mp4> [LUFS=-16]"""
import os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
vid, wav, out = sys.argv[1:4]; goal = float(sys.argv[4]) if len(sys.argv) > 4 else -16.; sys.argv = sys.argv[:1]
import sfx_designer as D
def au(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', '48000', '-ac', '2', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2).astype(float)
x = au(wav); knee, top = .6, .84
for _ in range(4): x = x * 10 ** ((goal - D.loud(x)[0]) / 20); q = np.abs(x); x = np.where(q > knee, np.sign(x) * (knee + (top - knee) * np.tanh((q - knee) / (top - knee))), x)
with tempfile.TemporaryDirectory() as t:
    for _ in range(6):
        sf.write(t + '/t.wav', x, 48000); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', t + '/t.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
        y = au(out); pk = 20 * np.log10(np.abs(y).max() + 1e-9)
        if pk <= -1: break
        x = x * 10 ** ((-1.15 - pk) / 20)
print(out, 'LUFS', round(float(D.loud(y)[0]), 1), 'peak', round(float(pk), 1), 'dB')
