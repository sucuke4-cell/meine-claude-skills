"""crew1 voices → timeline.json. The German lines are made beforehand by gen_vo.py (Chatterbox venv): audio/raw_<key>.wav.
This step (system python, called by build.sh) trims, levels (voice_fx.level) and lays the lines out like every other make_vo.py."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import level
from lines import SCENES
missing = [k for _, segs, _ in SCENES for _, _, k, _ in segs if not os.path.exists(f'audio/raw_{k}.wav')]
if missing: sys.exit(f'crew1: run gen_vo.py first (Chatterbox venv) — missing {missing}')
def polish(s, sr):
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s); s = s + 0.5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s)
    env = np.abs(s); g = np.where(env > 0.25, 0.25 / np.maximum(env, 1e-6), 1.0) ** 0.4; return s * g
def chunks(text):
    return text.replace("...", "…").split()
SR = 24000; t, scenes, caps, vo = 0.0, [], [], {}
for sid, segs, tail in SCENES:
    start, cur = t, t
    for gap, spk, key, text in segs:
        cur += gap; s, sr = sf.read(f'audio/raw_{key}.wav')
        if s.ndim > 1: s = s.mean(axis=1)
        if sr != SR: s = resample_poly(s, SR, sr); sr = SR
        a = np.where(np.abs(s) > 0.012)[0]; s = s[max(0, a[0] - 600): a[-1] + 2400] if len(a) else s
        s = polish(s, sr) if spk == 'N' else sosfilt(butter(2, 80, 'high', fs=sr, output='sos'), s)
        s = level(s, -19.0); f = f'audio/{key}.wav'; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = cur + tail; scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"lang": "de", "scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
print('crew1 timeline', round(t, 1), 's')
