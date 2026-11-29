"""In This World, Things Come Alive on Their 100th Birthday… — Willowmere. Narrator: high male (am_adam +6 st by resampling).
pace-and-polish: gaps 0.15-0.3 s, scene length = speech + short tail (no forced minimum), target >= 200 words/min."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "M": ("af_kore", 1.0, ("rs", 1000, 1150), "en-us"),      # Mila, 10
       "G": ("bf_alice", 0.9, ("rs", 1060, 1000), "en-gb"),     # Grandma June, slower, a bit lower
       "P": ("bm_daniel", 0.82, ("rs", 1180, 1000), "en-gb"),   # the piano: slow, deep, warm
       "T": ("am_puck", 1.08, ("rs", 1000, 1260), "en-us")}     # the toaster
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, things come alive on their hundredth birthday.")],0.15),
 (2, 0, [(0.15,"N","toaster","A toaster turns a hundred and starts telling jokes."),
         (0.15,"T","roll","I'm on a roll!")],0.15),
 (3, 0, [(0.15,"N","bike","A bicycle turns a hundred and refuses to go uphill.")],0.15),
 (4, 0, [(0.15,"N","count","In Willowmere, everyone counts down to their oldest thing's birthday.")],0.15),
 (5, 0, [(0.15,"N","piano","Mila's grandma has a piano. It turns a hundred on Sunday."),
         (0.2,"N","eleven","Nobody has played it in eleven years. Not since Grandpa Eli died.")],0.15),
 (6, 0, [(0.15,"N","grumpy","Everyone says it will wake up grumpy.")],0.15),
 (7, 0, [(0.15,"N","learn","So Mila decides to learn Grandpa's song for it."),
         (0.2,"N","day1","Day one. Wrong notes. The cat leaves the room."),
         (0.2,"N","day2","Day two. Worse. The old clock squeezes its eyes shut."),
         (0.2,"N","day3","Day three. The song has no ending. Grandpa never wrote it down.")],0.15),
 (8, 0, [(0.15,"N","midnight","Sunday. Midnight."),
         (0.25,"N","opened","The piano opens its eyes."),
         (0.3,"P","where","Where... is Eli?"),
         (0.3,"G","gone","He's gone, old friend.")],0.15),
 (9, 0, [(0.2,"M","learned","I learned his song. But it has no ending."),
         (0.3,"P","taught","It has one. He taught it to me."),
         (0.2,"N","keys","And for the first time in eleven years, the keys move by themselves."),
         (1.6,"G","wedding","Eli wrote that for our wedding."),
         (0.3,"P","promise","He made me promise... to play it for you. On my hundredth birthday.")],0.15),
 (10, 0, [(0.25,"N","wait","Some things wait a hundred years... just to say one thing."),
          (0.25,"N","question","What would YOUR oldest thing say?")],1.6),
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
