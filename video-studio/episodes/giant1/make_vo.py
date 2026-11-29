"""In This World, a Giant Lives Above the Clouds… (spark: Jack and the Beanstalk, English folk tale, public domain; story is ours).
Narrator am_adam +6 st. pace-and-polish: gaps 0.15-0.3 s."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "G": ("am_santa", 0.9, ("rs", 1150, 1000), "en-us"),      # the giant kid: big, deep but childlike
       "J": ("am_puck", 1.05, ("rs", 1000, 1240), "en-us")}      # Jasper, 11
SCENES = [
 (1, 0, [(0.05,"N","hook","In this world, a giant lives above the clouds... and every night, something in town disappears.")],0.15),
 (2, 0, [(0.15,"N","gone","A bicycle. A swing. The whole carousel from the park.")],0.15),
 (3, 0, [(0.15,"N","beans","So Jasper planted the magic beans his grandpa left him... and climbed.")],0.15),
 (4, 0, [(0.15,"N","up","Up through the clouds, past the birds, all the way to a castle in the sky.")],0.15),
 (5, 0, [(0.15,"N","inside","Inside, he found every missing thing... and the giant.")],0.25),
 (6, 0, [(0.25,"G","please","Please don't tell! I just wanted someone to play with.")],0.2),
 (7, 0, [(0.15,"N","kid","The giant was a kid. A giant kid. All alone in the sky."),
         (0.25,"J","come","Then come down and play with us!")],0.2),
 (8, 0, [(0.2,"N","saturday","Now every Saturday, the giant climbs down... and the whole town plays on the biggest playground in the world.")],0.2),
 (9, 0, [(0.2,"N","thief","Sometimes the scariest thief... just needs a friend."),
          (0.25,"N","question","Who looks scary... but just needs a friend?")],1.6),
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
