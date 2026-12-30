#!/usr/bin/env python3
"""Reads the sound of a reference video for a silent lip-sync remake: how open the mouth is per picture, when syllables start, the words, the tempo.
  python3 ref_voice.py <video or sound> <out voice.json> [language, e.g. en | de | none]
voice.json: fps 30, rms (0..1 per picture, speech band only), onsets (s), words [[from, to, word]], tempo. The sound itself is never put into our video or the repo: the user adds the original in TikTok."""
import json, subprocess, sys
import numpy as np, librosa
from scipy.signal import butter, sosfilt
src, out = sys.argv[1:3]; lang = sys.argv[3] if len(sys.argv) > 3 else 'en'; sr = 24000
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
v = sosfilt(butter(4, [300, 3400], 'band', fs=sr, output='sos'), a); h = sr // 30; r = np.sqrt((v[:len(v) // h * h].reshape(-1, h) ** 2).mean(1)); r = np.clip(r / max(1e-6, np.percentile(r, 95)), 0, 1)
on = librosa.onset.onset_detect(y=a, sr=sr, units='time'); tempo = float(np.ravel(librosa.beat.beat_track(y=a, sr=sr)[0])[0]); words = []
if lang != 'none':
    from faster_whisper import WhisperModel
    for s in WhisperModel('small', compute_type='int8').transcribe(librosa.resample(a, orig_sr=sr, target_sr=16000), word_timestamps=True, language=lang)[0]: words += [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in s.words]
json.dump(dict(fps=30, rms=[round(float(x), 3) for x in r], onsets=[round(float(x), 3) for x in on], words=words, tempo=round(tempo, 1)), open(out, 'w'))
print(len(r), 'pictures,', len(on), 'starts, tempo', round(tempo), '|', ' '.join(f'{a}:{w}' for a, _, w in words))
