"""In This Town, You Can Only Say 100 Words a Day… — block style. Town: Quietmoor. Narrator: high male (am_adam +6 st by resampling)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"), "T": ("am_puck", 0.95, ("rs", 1000, 1260), "en-us"),
       "G": ("bm_george", 0.8, ("rs", 1000, 944), "en-gb"), "R": ("am_echo", 1.1, ("rs", 1000, 1189), "en-us")}
SCENES = [
 (1, 4.0, [(0.15,"N","hook","In this town, you can only say one hundred words a day.")],0.5),
 (2, 8.0, [(0.2,"N","hands","So in Quietmoor, people talk with their hands... with notes... with looks."),
           (0.3,"N","dogs","Only the dogs are loud.")],0.5),
 (3, 7.5, [(0.2,"N","theo","But Theo never used his words."),
           (0.2,"N","notonce","Not at school. Not at home. Not once, in a whole year.")],0.4),
 (4, 7.0, [(0.2,"R","rex","Hey, Silent Theo! Cat got your tongue?"),
           (0.3,"N","smiled","Theo just smiled.")],0.4),
 (5, 10.0, [(0.2,"N","visit","Every afternoon, he visited his grandpa."),
            (0.25,"N","tap","They talked by tapping. One tap for yes. Two for no."),
            (0.25,"N","three","Three, for I love you.")],0.5),
 (6, 6.0, [(0.2,"N","doctor","Then one rainy night, the doctor said Grandpa didn't have much time left.")],0.5),
 (7, 9.5, [(0.2,"N","secret","But Theo had a secret."),
           (0.25,"N","dont","In Quietmoor, the words you don't use... don't disappear."),
           (0.3,"N","addup","They add up.")],0.6),
 (8, 5.5, [(0.2,"N","ran","Theo ran through the rain.")],0.4),
 (9, 12.0, [(0.3,"T","itsme","Grandpa, it's me. I saved all my words for you."),
            (0.3,"N","allnight","And Theo talked all night."),
            (0.2,"N","everything","About the kite. The stars. Every single thing he never said.")],0.5),
 (10, 10.0, [(0.2,"N","sunrise","At sunrise, Grandpa had just three words left."),
             (0.5,"G","proud","Proud of you."),
             (0.4,"N","oldway","Theo still had twelve words. But he answered the old way.")],0.6),
 (11, 5.5, [(0.3,"N","question","Who would you save your words for?")],3.0),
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
