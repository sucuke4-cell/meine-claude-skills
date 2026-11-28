"""In This Town, Every Smile Costs $1 — block style, 'In This Town' formula. Narrator: high male (am_adam +6 st by resampling)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"), "P": ("am_puck", 1.0, ("rs", 1000, 1260), "en-us"),
       "M": ("af_heart", 0.92, 1.0, "en-us"), "S": ("am_echo", 1.08, ("rs", 1000, 1189), "en-us")}
SCENES = [
 (1, 4.2, [(0.15,"N","hook","In this town, every smile costs one dollar.")],0.3),
 (2, 8.0, [(0.2,"N","rich","The rich, up on Goldcrest Hill, smile all day long."),
           (0.2,"N","tin","Down on Tin Street... nobody can afford to.")],0.4),
 (3, 7.5, [(0.2,"N","three","Pip had three dollars to his name."),
           (0.25,"N","never","And his mom had never smiled at him. Not once.")],0.4),
 (4, 7.0, [(0.2,"S","tinboy","Hey, Tin boy! Smile! Oh wait... you can't afford it!"),
           (0.25,"N","care","Pip told himself he didn't care.")],0.4),
 (5, 5.5, [(0.2,"N","birthday","On his tenth birthday, Pip woke up..."),
           (0.2,"N","empty","and the house was empty.")],0.4),
 (6, 9.0, [(0.2,"N","sink","Under the sink, he found a jar."),
           (0.2,"N","name","With his name on it."),
           (0.3,"N","inside","Inside... three hundred and sixty-five dollars.")],0.4),
 (7, 7.0, [(0.2,"N","oneday","One dollar for every day she didn't smile."),
           (0.25,"N","saved","She had saved them all... for today.")],0.5),
 (8, 7.0, [(0.3,"M","happy","Happy birthday, baby."),
           (0.25,"N","again","And she smiled. And smiled. And smiled.")],0.4),
 (9, 9.0, [(0.2,"P","wait","Mom, wait. You don't have to pay for this one."),
           (0.25,"N","back","Pip smiled back at her..."),
           (0.2,"N","up","and his meter went up.")],0.5),
 (10, 8.0, [(0.2,"N","keep","Because in this town, a smile you keep costs a dollar."),
            (0.3,"N","free","But a smile you give away... is free.")],0.6),
 (11, 7.5, [(0.2,"N","sunset","By sunset, all of Tin Street was smiling at each other."),
            (0.25,"N","paying","And up on the hill... the rich were still paying.")],0.6),
 (12, 4.6, [(0.3,"N","question","Who would you give your smile to?")],3.0),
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
