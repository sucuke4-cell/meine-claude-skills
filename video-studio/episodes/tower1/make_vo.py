"""In This World, a Tower Has No Door… (spark: Rapunzel, Grimm, public domain; story + names are ours).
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
       "L": ("af_sky", 1.0, ("rs", 1000, 1150), "en-us"),        # Lyra, 12
       "W": ("bf_isabella", 0.88, ("rs", 1100, 1000), "en-gb")}  # old Wren
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, a tower has no door... and the girl inside has never touched the ground.")],0.15),
 (2, 0, [(0.15,"N","braid","Only old Wren visited, climbing up Lyra's thirty-meter braid."),
         (0.2,"W","rope","Lyra! Rope down!")],0.15),
 (3, 0, [(0.15,"L","why","Why can't I ever go down there?"),
         (0.15,"W","safe","Because the ground isn't safe.")],0.15),
 (4, 0, [(0.15,"N","night","One night, Lyra tied her braid to the window... and climbed down.")],0.15),
 (5, 0, [(0.15,"N","grass","The grass was soft. The river was beautiful. Then she saw the marks on the trees... high above her head.")],0.2),
 (6, 0, [(0.2,"W","flood","The flood comes every eighteen years. And it comes this spring."),
         (0.15,"N","notin","Wren wasn't keeping her in. She was keeping the water out.")],0.2),
 (7, 0, [(0.2,"L","teach","Then teach me. I don't want to hide. I want to be ready.")],0.15),
 (8, 0, [(0.15,"N","boat","So they built a boat. And when the flood came, Lyra rowed the whole village to the hill.")],0.2),
 (9, 0, [(0.2,"N","free","Safe isn't the same as free."),
          (0.25,"N","question","Would YOU stay in the tower?")],1.6),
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
