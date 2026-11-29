"""In This World, the Seasons Are Made Down the Well… (spark: Mother Hulda, Grimm, public domain; story + names are ours).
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
       "T": ("af_bella", 1.0, ("rs", 1000, 1150), "en-us"),       # cousin Tess, lazy
       "O": ("am_santa", 0.9, ("rs", 1150, 1000), "en-us"),       # the tired old oven
       "C": ("af_nova", 1.0, ("rs", 1000, 1250), "en-us")}        # the heavy snow cloud
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, whoever falls down the well lands where the seasons are made.")],0.15),
 (2, 0, [(0.15,"N","fell","Mira leaned too far over the old well... and fell.")],0.2),
 (3, 0, [(0.15,"N","meadow","She woke in a meadow above the clouds. A tired old oven groaned."),
         (0.15,"O","burning","My bread is burning... please."),
         (0.1,"N","loaves","Mira pulled out every loaf.")],0.15),
 (4, 0, [(0.15,"N","cloud","A snow cloud was too heavy to float."),
         (0.15,"C","shake","Shake me?"),
         (0.1,"N","snowed","She shook it... and down on earth, it snowed.")],0.15),
 (5, 0, [(0.15,"N","gold","Old Nana Frost smiled, and sent her home... covered in gold.")],0.2),
 (6, 0, [(0.15,"N","tess","Her cousin Tess jumped in the next day. The oven groaned."),
         (0.15,"T","notmy","Not my job."),
         (0.1,"N","ignored","She ignored the cloud, too.")],0.15),
 (7, 0, [(0.15,"N","tar","And when she came home... it rained sticky black tar."),
         (0.15,"T","ew","Ewww!")],0.2),
 (8, 0, [(0.15,"N","care","Nana Frost never cared about the work. She cared how you treat the tired ones.")],0.2),
 (9, 0, [(0.2,"N","kind","Kindness pays in ways you can't see."),
          (0.25,"N","question","Who do YOU walk past?")],1.6),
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
