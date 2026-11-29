"""In This Town, Two Tailors Sell a Magic Suit… (spark: The Emperor's New Clothes, Andersen 1837, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "M": ("bm_george", 0.95, ("rs", 1060, 1000), "en-gb"),    # the mayor, pompous
       "B": ("af_nova", 1.05, ("rs", 1000, 1300), "en-us"),      # Bo, 8
       "T": ("am_fenrir", 1.0, ("rs", 1000, 1080), "en-us"),     # the tailor, sly
       "R": ("af_jessica", 1.0, ("rs", 1000, 1060), "en-us")}    # Bo's mom
SCENES = [
 (1, 0, [(0.05,"N","hook","In this town, two tailors sell a magic suit. Anyone foolish... can't see it.")],0.15),
 (2, 0, [(0.15,"N","buys","The mayor buys it. He can't see it either. But he says it's beautiful."),
         (0.2,"M","magnificent","Magnificent!")],0.15),
 (3, 0, [(0.15,"N","parade","At the parade, the whole town claps. Nobody wants to look foolish.")],0.15),
 (4, 0, [(0.15,"N","except","Except little Bo."),
         (0.2,"B","underwear","Why is the mayor in his underwear?")],0.3),
 (5, 0, [(0.15,"N","silence","Gasp. Silence. Bo gets sent home for being rude.")],0.15),
 (6, 0, [(0.15,"N","knock","The next day, the tailors knock on Bo's door, with an invisible dress for his mom."),
         (0.2,"T","smart","Only smart mothers can see it.")],0.15),
 (7, 0, [(0.15,"N","looks","His mom looks at the empty hanger. Then at Bo."),
         (0.2,"R","what","Bo... what do you see?"),
         (0.2,"B","nothing","Nothing, Mom."),
         (0.3,"R","metoo","Me too.")],0.2),
 (8, 0, [(0.15,"N","laughed","And they laughed so loud, the whole street heard. By noon, the whole town was laughing. Even the mayor.")],0.2),
 (9, 0, [(0.2,"N","honest","It takes one honest voice... to set a whole town free."),
         (0.25,"N","question","Would YOU have said it?")],1.6),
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
