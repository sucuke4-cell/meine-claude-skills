"""In This Town, Everyone Can See the Countdown to Their Best Day… — big city Larkston. Narrator: high male (am_adam +6 st by resampling)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"), "K": ("am_liam", 0.95, ("rs", 1000, 1260), "en-us"),
       "W": ("af_nova", 1.05, ("rs", 1000, 1122), "en-us"), "S": ("am_michael", 0.92, 1.0, "en-us")}
SCENES = [
 (1, 5.0, [(0.15,"N","hook","In this town, a counter shows how many days until the best day of your life.")],0.4),
 (2, 9.0, [(0.2,"N","plan","People plan everything around it."),
           (0.25,"N","zero","And when someone's counter hits zero... the whole street celebrates.")],0.6),
 (3, 9.0, [(0.2,"N","always","Nico's counter had always said zero."),
           (0.25,"W","already","Zero? So your best day... already happened?"),
           (0.25,"N","scared","Nico was scared it was true.")],0.4),
 (4, 8.0, [(0.2,"N","race","He won the race. Still zero."),
           (0.3,"N","puppy","He got a puppy. Still zero.")],0.4),
 (5, 8.5, [(0.3,"K","over","Dad... what if my best day is already over?"),
           (0.4,"N","tape","His dad didn't answer. He found an old tape instead.")],0.5),
 (6, 10.0, [(0.3,"N","office","Ten years ago, Sam walked into an office..."),
            (0.3,"N","baby","and came out holding a baby boy."),
            (0.4,"S","buddy","Hi, buddy. I'm your dad.")],0.6),
 (7, 7.5, [(0.2,"N","hitzero","That was the day Sam's counter hit zero."),
           (0.3,"N","never","And it never moved again.")],0.5),
 (8, 9.0, [(0.3,"S","broken","Your counter isn't broken, Nico."),
           (0.3,"S","since","It's zero because every day since... has been the best one.")],0.6),
 (9, 6.0, [(0.3,"N","mind","Nico's counter still says zero. He doesn't mind anymore.")],0.6),
 (10, 5.0, [(0.3,"N","question","What would your counter say?")],3.0),
]
def polish(s, sr):
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s)
    s = s + 0.5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s)
    env = np.abs(s); g = np.where(env > 0.25, 0.25 / np.maximum(env, 1e-6), 1.0) ** 0.4
    return s * g
def chunks(text, n=2):
    w = text.replace("...", "…").split(); out = []; i = 0
    while i < len(w):
        take = n if n > 1 and not (len(w[i]) > 7 or i + 1 >= len(w) or len(w[i + 1]) > 7) else 1
        out.append(" ".join(w[i:i + take])); i += take
    return out
t, scenes, caps, vo = 0.0, [], [], {}
for sid, ml, segs, tail in SCENES:
    start, cur = t, t
    for gap, spk, key, text in segs:
        voice, speed, pitch, lang = SPK[spk]; cur += gap
        s, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        a = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, a[0] - 600): a[-1] + 2400] if len(a) else s
        if isinstance(pitch, tuple): s = resample_poly(s, pitch[1], pitch[2])
        elif pitch != 1.0: s = np.interp(np.arange(0, len(s), pitch), np.arange(len(s)), s)
        if spk == "N": s = polish(s, sr)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
