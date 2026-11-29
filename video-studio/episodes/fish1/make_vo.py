"""In This World, a Magic Fish Grants Wishes… (spark: The Fisherman and His Wife, Grimm, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "F": ("af_nova", 1.1, ("rs", 1000, 1350), "en-us"),       # the golden fish: tiny, bubbly
       "G": ("bf_emma", 0.95, ("rs", 1040, 1000), "en-gb")}      # Greta, the wife
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, a magic fish grants wishes... but every wish costs the sea a little of its calm.")],0.15),
 (2, 0, [(0.15,"N","caught","Old Tobi caught it on a Tuesday, and let it go for free."),
         (0.2,"F","thanks","Thank you! Wish for anything!")],0.15),
 (3, 0, [(0.15,"N","home","Tobi only wanted to go home. But his wife Greta had ideas."),
         (0.2,"G","bigger","A bigger house!")],0.15),
 (4, 0, [(0.15,"N","poof1","Poof. A big house. The waves grew a little taller.")],0.15),
 (5, 0, [(0.2,"G","palace","A palace!"),
         (0.2,"N","poof2","Poof. A palace. The sky turned grey.")],0.15),
 (6, 0, [(0.2,"G","sun","I want to control the sun!"),
         (0.2,"N","roared","The sea roared. Lightning cracked. The palace began to slide into the water.")],0.2),
 (7, 0, [(0.2,"N","window","And Greta finally looked out the window... at Tobi, alone in the storm, holding on to their little old boat.")],0.3),
 (8, 0, [(0.3,"G","wish","I wish... we were home."),
         (0.25,"N","poof3","Poof. The tiny hut. The calm sea. Tobi, safe.")],0.3),
 (9, 0, [(0.2,"N","cost","Some wishes cost more than you can see."),
          (0.25,"N","question","What would YOU never trade?")],1.6),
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
    for seg in segs:
        gap, spk, key, text = seg[:4]; emo = seg[4] if len(seg) > 4 else None   # optional 5th field = emotion (skill: voice-emotion)
        voice, speed, pitch, lang = SPK[spk]; cur += gap
        s, sr = k.create(text, voice=voice, speed=speed * (EMO[emo]['speed'] if emo else 1), lang=lang)
        a = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, a[0] - 600): a[-1] + 2400] if len(a) else s
        if isinstance(pitch, tuple): s = resample_poly(s, pitch[1], pitch[2])
        elif pitch != 1.0: s = np.interp(np.arange(0, len(s), pitch), np.arange(len(s)), s)
        if emo: s = perform(s, sr, emo)
        if spk == "N": s = polish(s, sr)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
