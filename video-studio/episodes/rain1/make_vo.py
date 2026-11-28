"""In This Town, It Only Rains on People Who Are Sad… — Sunnybrook. Narrator: high male (am_adam +6 st by resampling)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"), "R": ("af_sky", 1.0, ("rs", 1000, 1122), "en-us"),
       "B": ("am_eric", 1.0, ("rs", 1000, 1260), "en-us")}
SCENES = [
 (1, 4.6, [(0.12,"N","hook","In this town, it only rains on people who are sad.")],0.3),
 (2, 7.0, [(0.2,"N","drizzle","Drop your ice cream? Five seconds of drizzle."),
           (0.3,"N","storm","Lose your job? Three days of storm.")],0.4),
 (3, 9.0, [(0.2,"N","umbrella","So everyone in Sunnybrook carries an umbrella."),
           (0.3,"N","hale","And nobody goes near old Mister Hale's house. It's been raining on him for eleven years.")],0.4),
 (4, 10.0, [(0.2,"N","benji","The only kid who's never been wet... is Benji."),
            (0.25,"N","never","Funniest kid in school. Never alone. Not for one second."),
            (0.3,"B","sunny","Sunny side up, everybody!")],0.5),
 (5, 7.0, [(0.2,"N","moved","Then Ruby's best friend moved away."),
           (0.3,"N","started","And Ruby's rain started.")],0.5),
 (6, 11.0, [(0.2,"N","smile","She tried smiling. Fake smiles make thunder."),
            (0.3,"N","run","She tried running. The rain ran faster."),
            (0.3,"N","bed","She tried hiding at home. It rained on her bed.")],0.4),
 (7, 6.5, [(0.2,"N","away","At school, everyone stepped away. Nobody wanted to get wet.")],0.4),
 (8, 8.0, [(0.2,"N","except","Everyone... except Benji."),
           (0.35,"B","sit","Mind if I sit here?"),
           (0.35,"N","stopped","And Ruby's rain stopped.")],0.6),
 (9, 13.0, [(0.3,"N","alone","That afternoon, Ruby saw Benji walking home. Alone."),
            (0.3,"N","biggest","And the biggest storm she had ever seen was pouring down on him."),
            (0.4,"R","howlong","Benji... how long?"),
            (0.4,"B","dad","Since my dad left. That's why I'm never alone.")],0.6),
 (10, 10.0, [(0.3,"N","walked","So Ruby walked him home."),
             (0.25,"N","stays","Because in Sunnybrook, the rain stops when someone stays."),
             (0.35,"R","sideup","Sunny side up?"),
             (0.3,"B","sideup2","Sunny side up.")],0.5),
 (11, 9.0, [(0.3,"N","nextday","The next day, the whole school walked to Mister Hale's house."),
            (0.35,"N","sun","And for the first time in eleven years... the sun came out on his porch.")],0.8),
 (12, 5.0, [(0.3,"N","question","Who would you stay with?")],3.0),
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
