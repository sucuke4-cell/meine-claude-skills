"""41 Aboard — Part 1 "Forty Seats" (series-engine: series/forty-one-aboard). Original story + cast.
Narrator am_adam +6 st. Tamsin (15) af_sky up; Uncle Odell bm_george."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "T": ("af_sky", 1.0, ("rs", 1000, 1120), "en-us"),        # Tamsin, 15
       "O": ("bm_george", 0.9, ("rs", 1100, 1000), "en-gb")}     # Uncle Odell, the captain
SCENES = [
 (1, 0, [(0.05,"N","hook","Forty seats. But tonight... forty-one passengers.","mysterious")],0.15),
 (2, 3.4, [(0.1,"N","count","Tamsin counted every one of them aboard.")],0.1),
 (3, 0, [(0.1,"N","ramp","Forty. The ramp went up... and her counter clicked. By itself.","mysterious"),
         (0.25,"T","what","Forty-one?","scared")],0.25),
 (4, 3.0, [(0.15,"N","again","She counted again. Every seat. Every face. Forty."),
         (0.2,"N","still","But the counter still said forty-one.","mysterious")],0.25),
 (5, 0, [(0.2,"O","radio","Tamsin. Did you say the number out loud?","whisper"),
         (0.2,"T","yes","Yes... why?","scared"),
         (0.2,"O","knows","Because now it knows you counted.","whisper")],0.2),
 (6, 6.0, [(0.2,"N","coats","On the back deck stood two men in yellow coats."),
         (0.15,"N","same","Same coat. Same face. Same smile.","mysterious")],0.2),
 (7, 0, [(0.2,"N","onlyone","One of them is a passenger. The other one... is not.","mysterious"),
         (0.2,"T","trust","Who do I trust now?","whisper"),
         (0.3,"N","question","Which one would YOU point at?")],1.8),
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
