"""voice1 "Never Open The Door To A Voice You Know" - all voices + timing. humor: none
RULE: a copied line never gets a new take. SCENES entries with ('=key') play the IDENTICAL recording of that key (door / phone colour is added in make_audio).
Cast (voice lock): N narrator am_adam .82 +6 st | M Mom af_heart | E Eli, 10, am_puck + kid pitch. X = the voice at the door (always '=key')."""
import json, sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H + '/../../shared'); from voice_fx import level
V = H + '/../../voices/'; k = Kokoro(V + ('kokoro-full.onnx' if os.path.exists(V + 'kokoro-full.onnx') else 'kokoro.onnx'), V + 'voices.bin')
SPK = {'N': ('am_adam', .76, (1000, 1414)), 'M': ('af_heart', .86, None), 'E': ('am_puck', 1.0, (1000, 1200))}
# (beat, min length, [(gap, speaker, key, text or '=key', speed factor)], tail)
SCENES = [
 (0, 5.6, [(.55, 'M', 'open', 'Eli, honey, open the door.', 1)], 2.6),
 (1, 9, [(.45, 'X', 'open2', '=open', 1), (.55, 'M', 'only', 'It can only say what it has already heard.', .94), (.75, 'N', 'rule', 'In Hollow End, you never open the door to a voice you know.', .96)], 1.5),
 (2, 11, [(1.5, 'E', 'pass', 'Password?', 1), (.45, 'M', 'blue', 'Blueberry.', .95), (.35, 'E', 'come', 'Come in, Mom!', .88), (1.5, 'M', 'never', 'Only here. Never near the front door.', .92)], 1.6),
 (3, 9, [(.8, 'M', 'back', 'Back by nine. Keep it locked.', .96), (.5, 'M', 'wait', 'Wait for the word.', .9)], 3.2),
 (4, 9, [(2.0, 'X', 'open3', '=open', 1)], 4.4),
 (5, 9.5, [(1.7, 'X', 'back2', '=back', 1)], 4.8),
 (6, 9, [(3.0, 'X', 'blue2', '=blue', 1)], 4.6),
 (7, 12, [(1.7, 'M', 'bridge', 'Still at the bridge, honey. Twenty minutes.', .96), (2.4, 'E', 'word', 'We only said that word... in my room.', .88)], 4.6),
 (8, 9.5, [(3.2, 'X', 'come2', '=come', 1)], 4.6),
 (9, 15, [(1.9, 'M', 'real', 'Eli? Honey, open the door!', 1.04), (1.5, 'X', 'blue3', '=blue', 1), (.25, 'X', 'come3', '=come', 1), (2.4, 'N', 'end1', 'Never open the door to a voice you know.', .95), (.6, 'N', 'end2', 'Would you have opened it?', .95)], 2.0)]
def take(spk, text, f):
    v, sp, rs = SPK[spk]; s, sr = k.create(text, voice=v, speed=sp * f, lang='en-us'); a = np.where(np.abs(s) > .004)[0]; s = s[max(0, a[0] - 1200): a[-1] + 2400]
    if rs: s = resample_poly(s, *rs)
    s = sosfilt(butter(2, 85, 'high', fs=sr, output='sos'), s)
    if spk == 'N': s = s + .5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s); e = np.abs(s); s = s * np.where(e > .25, .25 / np.maximum(e, 1e-6), 1) ** .4
    s = level(s, -19.); q = int(.008 * sr); s[:q] *= np.linspace(0, 1, q); s[-q:] *= np.linspace(1, 0, q); return s, sr
os.makedirs('audio', exist_ok=True); t = 0; vo = {}; scenes = []; seen = {}
for b, ml, L, tail in SCENES:
    s0 = c = t
    for gap, spk, key, text, f in L:
        c += gap; src = text[1:] if text[0] == '=' else key
        if src == key: s, sr = take(spk, text, f); sf.write(f'audio/{key}.wav', s, sr); seen[key] = (len(s) / sr, text)
        d, tx = seen[src]; vo[key] = dict(file=f'audio/{src}.wav', start=round(c, 3), dur=round(d, 3), spk=spk, scene=b, text=tx); c += d
    t = max(c + tail, s0 + ml); scenes.append(dict(id=b, start=round(s0, 3), end=round(t, 3)))
json.dump(dict(scenes=scenes, vo=vo, duration=round(t, 3)), open('timeline.json', 'w'), indent=1)
print(round(t, 2)); [print(q) for q in scenes]; [print(a, v['start'], v['dur'], v['text']) for a, v in vo.items()]
