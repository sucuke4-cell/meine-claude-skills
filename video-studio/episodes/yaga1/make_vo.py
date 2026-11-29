"""In This World, the Witch in the Forest Grants Any Wish… (spark: Vasilisa / Baba Yaga, Russian folk tale, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "Y": ("bf_lily", 0.88, ("rs", 1180, 1000), "en-gb"),      # the forest witch: old, low, crackly
       "V": ("af_heart", 1.0, ("rs", 1000, 1120), "en-us")}      # Vera, 12
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, the witch in the deep forest grants any wish... if you survive three nights of her chores.")],0.15),
 (2, 0, [(0.15,"N","legs","Her house walks on giant chicken legs.")],0.2),
 (3, 0, [(0.15,"N","vera","Vera's village had no fire left for winter. So Vera knocked on the witch's door.")],0.15),
 (4, 0, [(0.15,"N","night1","Night one. Sort a mountain of seeds from the dirt."),
         (0.15,"N","night2","Night two. Sweep a house that keeps growing."),
         (0.15,"N","night3","Night three. Cook a feast for a hundred guests.")],0.15),
 (5, 0, [(0.15,"N","failed","Every night, Vera failed. But every night, she shared her bread with a ragged little doll in the corner.")],0.2),
 (6, 0, [(0.2,"Y","chores","You failed every chore."),
         (0.25,"V","know","I know."),
         (0.3,"Y","test","The chores were never the test.")],0.2),
 (7, 0, [(0.2,"N","doll","The doll stood up. Its eyes blinked."),
         (0.25,"Y","kicked","Everyone before you finished the chores... and kicked my doll out of the way. You're the first who fed her.")],0.2),
 (8, 0, [(0.2,"N","lantern","Vera went home with a lantern that never goes out. Her whole village stayed warm all winter.")],0.2),
 (9, 0, [(0.2,"N","kind","Kindness was the only chore that counted."),
         (0.25,"N","question","Who would YOU share your bread with?")],1.6),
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
