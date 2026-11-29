"""In This World, Tiny Elves Make Shoes at Night… (spark: The Elves and the Shoemaker, Grimm, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "I": ("af_heart", 1.02, ("rs", 1000, 1150), "en-us"),    # Ivy, 10
       "A": ("bm_lewis", 0.9, ("rs", 1060, 1000), "en-gb")}     # Mr. Ambrose, the old shoemaker
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, tiny elves make shoes at night... and nobody ever thanks them.")],0.15),
 (2, 0, [(0.15,"N","last","Mr. Ambrose has one piece of leather left. Tomorrow, his shop closes forever.")],0.15),
 (3, 0, [(0.15,"N","morning","But the next morning... there's a perfect pair of shoes on his table.")],0.15),
 (4, 0, [(0.15,"N","sold","They sell in one minute. So he buys more leather. Two pairs. Ten pairs. A line around the block.")],0.15),
 (5, 0, [(0.15,"N","ivy","His daughter Ivy wants to know who's doing it. So one night, she hides."),
         (0.2,"N","midnight","At midnight, three elves climb out of the floor. Their clothes are full of holes. Their feet are bare.")],0.15),
 (6, 0, [(0.25,"I","except","They make shoes for everyone... except themselves.")],0.15),
 (7, 0, [(0.15,"N","sew","So Ivy and her dad stay up all night... and make three tiny pairs of shoes. And three tiny coats.")],0.15),
 (8, 0, [(0.15,"N","find","The elves find them. They dance. They laugh. And then... they're gone.")],0.2),
 (9, 0, [(0.15,"A","who","Who will make the shoes now?"),
         (0.2,"N","learned","So he learned. Badly. Then better. Then... perfectly.")],0.15),
 (10, 0, [(0.15,"N","note","A year later, a tiny note appears on the table."),
          (0.2,"I","read","Thank you for the shoes. Now YOU are the magic.")],0.25),
 (11, 0, [(0.2,"N","words","Two little words can change everything."),
          (0.25,"N","question","Who do YOU need to thank?")],1.6),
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
