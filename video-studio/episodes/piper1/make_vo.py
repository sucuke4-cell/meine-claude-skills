"""In This Town, Music Has Been Forbidden for 100 Years… (spark: The Pied Piper of Hamelin, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "L": ("af_bella", 1.0, ("rs", 1000, 1150), "en-us"),      # Lena, 11, deaf (hearing aids)
       "P": ("bm_fable", 0.92, ("rs", 1000, 1000), "en-gb")}     # the piper: warm, storyteller voice
SCENES = [
 (1, 0, [(0.05,"N","hook","In this town, music has been forbidden for a hundred years.")],0.15),
 (2, 0, [(0.15,"N","ago","Because a hundred years ago, a man with a flute came here... and every child followed him.")],0.15),
 (3, 0, [(0.15,"N","tonight","Tonight, it's exactly one hundred years. Parents lock the doors. Windows shut tight.")],0.15),
 (4, 0, [(0.15,"N","midnight","At midnight, the flute plays. And the children walk out of their houses.")],0.2),
 (5, 0, [(0.15,"N","except","All except Lena. Lena can't hear. Her hearing aids are on her nightstand."),
         (0.15,"N","feels","But she feels the floor shaking... and sees every kid in town walking to the mountain.")],0.15),
 (6, 0, [(0.15,"N","follows","So she follows. Into the dark. Expecting a monster.")],0.2),
 (7, 0, [(0.2,"N","instead","Instead... she finds a hundred kids. Dancing.")],0.3),
 (8, 0, [(0.2,"P","forgot","Your town forgot how to sing. I only came back to teach them."),
         (0.25,"L","grownups","Then teach the grown-ups too.")],0.2),
 (9, 0, [(0.15,"N","morning","So the next morning, a hundred kids marched home... playing music."),
         (0.15,"N","sang","And for the first time in a hundred years... the whole town sang.")],0.3),
 (10, 0, [(0.2,"N","rules","Some rules are older than the reasons for them."),
          (0.25,"N","question","What song would YOU play?")],1.6),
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
