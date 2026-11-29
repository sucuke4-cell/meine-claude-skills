"""In This Town, a Headless Rider Comes Every Halloween… (spark: The Legend of Sleepy Hollow, Irving 1820, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "K": ("am_liam", 1.05, ("rs", 1000, 1300), "en-us"),     # Kai, 10, new in town
       "H": ("am_onyx", 0.8, ("rs", 1250, 1000), "en-us")}      # the headless rider: very deep, slow (voice comes from his lantern)
SCENES = [
 (1, 0, [(0.05,"N","hook","In this town, a headless rider comes through every Halloween night.")],0.15),
 (2, 0, [(0.15,"N","lock","Everyone locks their doors. Everyone hides."),
         (0.15,"N","takes","Because every year... he takes things back.")],0.15),
 (3, 0, [(0.15,"N","last","Last year, Mr. Pell's old trumpet. The year before, a whole swing.")],0.15),
 (4, 0, [(0.15,"N","kai","But Kai is new in town. And nobody told him the rules.")],0.15),
 (5, 0, [(0.15,"N","bells","So when the bells ring at midnight, Kai is still outside..."),
         (0.15,"N","dog","looking for his lost dog, Biscuit.")],0.15),
 (6, 0, [(0.15,"N","shake","Then the ground starts to shake."),
         (0.3,"K","who","W-who are you?")],0.2),
 (7, 0, [(0.2,"N","sack","The rider opens his sack. Trumpets. Teddy bears. Kites. Hundreds of lost things."),
         (0.3,"H","every","Every lost thing in this town comes to me."),
         (0.25,"H","only","I only keep what people stopped looking for.")],0.2),
 (8, 0, [(0.25,"K","still","Then you can't keep my dog. I never stopped looking."),
         (0.4,"N","whistle","The rider is quiet. Then he whistles.")],0.9),
 (9, 0, [(0.2,"N","morning","The next morning, Mr. Pell finds his trumpet on the doorstep."),
         (0.15,"N","note","With a note. Keep looking.")],0.2),
 (10, 0, [(0.25,"N","lost","Some things are only lost... when you stop looking."),
          (0.25,"N","question","What did YOU stop looking for?")],1.6),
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
