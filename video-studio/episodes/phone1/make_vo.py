"""phone1 "The Phone That Rings Ten Minutes Early" - voices. make_vo.py <voices dir> [preview]
N = usual narrator, A = Ada (12), F = Finn (7), P = Ada through the phone. The call is ONE sound file, used twice (beat 4 through the phone, beat 10 live)."""
import json, sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import level
V = sys.argv[1]; PRE = 'preview' in sys.argv; os.makedirs('audio', exist_ok=True); k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", .82, 1.414), "A": ("af_heart", .97, 1.10), "F": ("af_sky", .92, 1.24)}   # voice, speed, pitch (one per person, never changed)
CALL = [("Ada!", .16), ("Take the umbrella!", .22), ("And don't let Finn on the bridge!", 0)]
# (scene, min length, lines (gap, speaker, key, text[, speed factor]), tail)
PREVIEW = [
 (1, 7.0, [(1.7, "N", "hook", "Every night at nine, this phone rings."), (.25, "N", "yourself", "Pick it up, and you hear yourself."), (.30, "N", "ten", "Ten minutes from now.")], .5),
 (2, 5.0, [(1.9, "A", "gotyou", "Got you!"), (.55, "F", "always", "You always get me.")], .5),
 (3, 8.0, [(1.9, "P", "call", "Ada! Take the umbrella! And don't let Finn on the bridge!"), (1.0, "A", "finn", "Finn?")], 1.5),
 (4, 8.0, [(.3, "N", "nobridge", "Now the bridge is gone."), (.35, "N", "only", "And the only way back... is up there.")], 5.2)]
def polish(s, sr):
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s); s = s + .5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s); e = np.abs(s); return s * np.where(e > .25, .25 / np.maximum(e, 1e-6), 1.) ** .4
def say(text, spk, f=1.):
    v, sp, p = SPK[spk]; s, sr = k.create(text, voice=v, speed=sp * f, lang='en-us'); a = np.where(np.abs(s) > .004)[0]; s = s[max(0, a[0] - 1400): a[-1] + 2000]; return level(polish(resample_poly(s, 1000, int(1000 * p)), sr), -19.), sr
def call():
    out = []; t = 0; parts = []
    for text, gap in CALL: s, sr = say(text, 'A', 1.10); parts.append((t, len(s) / sr, text)); out += [s, np.zeros(int(gap * sr))]; t += len(s) / sr + gap
    return np.concatenate(out), sr
def phone(s, sr):
    x = sosfilt(butter(3, [380, 3300], 'band', fs=sr, output='sos'), s); x = np.tanh(x / (np.abs(x).max() + 1e-9) * 2.2); return level(x, -18.5)
t = 0.; scenes, vo, caps = [], {}, []
for sid, ml, segs, tail in PREVIEW:
    st = cur = t
    for gap, spk, key, text, *f in segs:
        cur += gap
        if key == 'call': s, sr = call(); sf.write('audio/call_live.wav', s, sr); s = phone(s, sr)
        else: s, sr = say(text, spk, *f)
        sf.write(f'audio/{key}.wav', s, sr); d = len(s) / sr; vo[key] = dict(file=f'audio/{key}.wav', start=round(cur, 3), dur=round(d, 3), spk=spk, scene=sid, text=text); W = text.split(); tot = sum(len(w) + 2 for w in W); c = cur
        for w in W: e = c + d * (len(w) + 2) / tot; caps.append(dict(text=w, start=round(c, 3), end=round(e, 3), spk=spk)); c = e
        cur += d
    t = max(cur + tail, st + ml); scenes.append(dict(id=sid, start=round(st, 3), end=round(t, 3)))
json.dump(dict(scenes=scenes, vo=vo, captions=caps, duration=round(t, 3)), open('timeline.json', 'w'), indent=1); print(round(t, 2), {k: (v['start'], v['dur']) for k, v in vo.items()}, [(s['id'], s['start'], s['end']) for s in scenes])
