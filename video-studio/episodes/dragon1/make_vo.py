""""The Dragon Who Applied at the Bakery" — original story, town Crumbleford, original cast. humor: strong (user, 2026-11-30: "mit viel Humor")
kinds: deadpan rule-of-three, a polite dragon with a scary CV, a running sneeze gag (2x, the 2nd pays off), "a very modern oven", the sign at the end.
Narrator am_adam 0.82 +6 st (fixed, no effects). Bramble bm_lewis low; Poppy af_heart up; Gerald bm_fable low + polite; Inspector Prim bf_emma."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "B": ("bm_lewis", 0.92, ("rs", 1070, 1000), "en-gb"),     # Mr. Bramble, grumpy baker
       "P": ("af_heart", 1.04, ("rs", 1000, 1140), "en-us"),     # Poppy, 10, his daughter
       "G": ("bm_fable", 0.94, ("rs", 1120, 1000), "en-gb"),     # Gerald, a very polite dragon
       "I": ("bf_emma", 0.96, ("rs", 1000, 1040), "en-gb")}      # Inspector Prim
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","Crumbleford's only oven broke. And the only one who applied... was a dragon.")],0.2),
 (2, 0, [(0.1,"N","hated","Mr. Bramble hated three things. Cold bread. Loud customers. And dragons."),
         (0.25,"B","no","No.","sarcastic")],0.3),
 (3, 0, [(0.1,"G","gerald","Good morning! I'm Gerald. I've burned down two castles.","happy"),
         (0.35,"G","pro","Professionally.","happy"),
         (0.2,"P","dad","Dad, he has experience!","excited")],0.2),
 (4, 0, [(0.1,"N","line","But the line was out the door... and the oven was stone cold."),
         (0.2,"B","oneday","One day. ONE.","angry")],0.2),
 (5, 0, [(0.1,"N","breathed","Gerald breathed on the dough. Four seconds. Golden. Perfect.")],0.4),
 (6, 0, [(0.1,"N","allergic","There was one tiny problem. Gerald was allergic to flour."),
         (0.2,"G","ah1","Ah... ah...","scared"),
         (1.0,"B","hat","My hat.","tired")],0.3),
 (7, 0, [(0.1,"N","door","Then the door opened. Inspector Prim. She once closed a bakery... for one crumb.","mysterious"),
         (0.2,"P","hide","Hide him!","scared")],0.2),
 (8, 0, [(0.1,"N","oven","You can't hide a dragon. So Gerald became... an oven."),
         (0.3,"I","breathing","This oven is breathing.","sarcastic"),
         (0.2,"B","modern","It's a very modern oven.","sarcastic")],0.2),
 (9, 0, [(0.1,"N","tapped","Prim tapped the flour sack."),
         (0.25,"G","ah2","Ah... ah...","scared")],1.0),
 (10, 0, [(0.15,"N","gone","Her clipboard was gone. But in her hand... one perfect croissant."),
          (0.5,"I","stars","Five stars. Hire him.","happy")],0.3),
 (11, 0, [(0.15,"N","sign","Now Crumbleford has the best bread in the kingdom. And a very proud baker."),
          (0.2,"B","stay","Fine. He can stay.","happy")],1.8),
 (12, 0, [(0.2,"N","question","Would YOU hire a dragon?")],1.6),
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
        s, sr = k.create(text, voice=voice, speed=speed * ((narrator_emo(emo) if spk == 'N' else EMO[emo]['speed']) if emo else 1), lang=lang)
        if spk == "X" and TWIN:   # two identical men speak together: second voice, slightly offset, summed
            s2, _ = k.create(text, voice=TWIN[0], speed=TWIN[1], lang=TWIN[3]); s2 = resample_poly(s2, TWIN[2][1], TWIN[2][2])
            s = resample_poly(s, pitch[1], pitch[2]); L = max(len(s), len(s2) + 600); a = np.zeros(L); a[:len(s)] += s * 0.6; a[600:600 + len(s2)] += s2 * 0.6; s = a; pitch = 1.0
        a = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, a[0] - 600): a[-1] + 2400] if len(a) else s
        if isinstance(pitch, tuple): s = resample_poly(s, pitch[1], pitch[2])
        elif pitch != 1.0: s = np.interp(np.arange(0, len(s), pitch), np.arange(len(s)), s)
        if emo and spk != 'N': s = perform(s, sr, emo)   # the narrator keeps his exact voice
        if spk == "N": s = polish(s, sr)
        s = level(s, -19.0)   # every line equally loud (whispers too)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
