"""In This World, Wolves Are Afraid of the Forest… (Red Riding Hood, reversed; Grimm/Perrault are public domain).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s, no forced scene minimum."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "W": ("bf_emma", 0.9, ("rs", 1120, 1000), "en-gb"),     # Grandma Wolf: warm, low, a bit raspy
       "P": ("af_river", 1.05, ("rs", 1000, 1300), "en-us"),   # Pip, the smallest cub
       "R": ("af_aoede", 1.0, ("rs", 1000, 1122), "en-us")}    # Rosie, the girl in the red hood
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, wolves are the ones who are afraid of the forest.")],0.15),
 (2, 0, [(0.15,"N","night","Every night, Grandma Wolf tells the cubs about the girl in the red hood."),
         (0.2,"W","taller","She's taller than a tree... and she eats little wolves for breakfast!")],0.2),
 (3, 0, [(0.15,"N","pip","Pip is the smallest cub. He believes every word.")],0.15),
 (4, 0, [(0.15,"N","chase","So when he chases a butterfly too far... and every tree looks the same..."),
         (0.15,"N","trouble","Pip knows he's in trouble.")],0.15),
 (5, 0, [(0.2,"N","steps","Then he hears footsteps. And sees... red."),
         (0.3,"P","please","Please don't eat me!"),
         (0.25,"R","eat","Eat you? You're smaller than my cat.")],0.2),
 (6, 0, [(0.15,"N","rosie","Her name is Rosie. She knows every path in this forest."),
         (0.15,"N","sandwich","She shares her sandwich. She shows him the star that points home.")],0.15),
 (7, 0, [(0.15,"N","edge","At the edge of the den, Pip turns around... but Rosie is gone.")],0.15),
 (8, 0, [(0.15,"N","tells","Pip tells Grandma everything."),
         (0.2,"W","hood","A red hood?"),
         (0.2,"N","photo","Grandma takes out an old photo."),
         (0.25,"W","sixty","Sixty years ago, I got lost too. A girl in red walked me home."),
         (0.3,"W","madeup","I made up the scary stories... so you'd never go that far.")],0.2),
 (9, 0, [(0.2,"N","morning","The next morning, a basket stands at the den."),
         (0.15,"N","note","Two sandwiches... and a note."),
         (0.2,"R","ruth","From Ruth. Tell her I said hi.")],0.3),
 (10, 0, [(0.25,"N","monsters","Some monsters are just stories... told by someone who loves you."),
          (0.25,"N","question","Who told YOU the scariest story?")],1.6),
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
