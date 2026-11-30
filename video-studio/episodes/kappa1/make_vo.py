""""The Polite River" — Japanese folklore (kappa) retold with an original story, town and cast. humor: strong (user, 2026-11-30)
Narrator am_adam +6 st. Tamsin (15) af_sky up; Uncle Odell bm_george."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "R": ("am_puck", 1.05, ("rs", 1000, 1190), "en-us"),       # Ren, 10, rude
       "G": ("bf_isabella", 0.9, ("rs", 1060, 1000), "en-gb"),    # Grandma Fumi
       "K": ("am_fenrir", 0.92, ("rs", 1000, 1080), "en-us")}     # the kappa: very polite
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","Never swim in Sagiri Bend. The monster there is... very polite.","mysterious")],0.15),
 (2, 0, [(0.1,"N","rule","Grandma Fumi had one rule. Bow to the river. Every time."),
         (0.2,"G","bow","Bow, Ren!"),
         (0.2,"R","eyes","Grandma, it's a river. Rivers don't have eyes.","sarcastic")],0.2),
 (3, 0, [(0.1,"N","never","Ren never bowed. Not to the river. Not to his teacher. Not even to the cat.")],0.3),
 (4, 0, [(0.15,"N","looked","So one evening... the river looked back.","mysterious")],0.4),
 (5, 0, [(0.15,"N","kappa","A kappa. Green skin, a turtle shell, and a dish of water on its head."),
         (0.25,"K","evening","Good evening, young man.","happy")],0.2),
 (6, 0, [(0.15,"R","hi","Uh... hi?","scared"),
         (0.25,"K","rude","No bow? How rude.","angry"),
         (0.2,"N","drag","Kappas drag rude children into the river.","mysterious")],0.2),
 (7, 0, [(0.15,"N","cucumber","Ren threw his cucumber. The kappa caught it. And kept pulling."),
         (0.2,"K","crunch","Delicious. Still rude.","happy"),
         (0.2,"N","knees","The water reached his knees. Then his waist.","scared")],0.2),
 (8, 0, [(0.15,"R","okay","Okay, okay! Grandma said... bow!","shout")],0.4),
 (9, 0, [(0.2,"N","mustbow","And a kappa must always bow back."),
         (0.3,"K","notagain","Oh no. Not again.","tired")],0.3),
 (10, 0, [(0.15,"N","spill","The water spilled from its dish... and the monster went soft as a noodle.")],0.2),
 (11, 0, [(0.15,"G","didyou","Ren! Did you bow?"),
          (0.25,"R","twice","Twice.","tired")],0.3),
 (12, 0, [(0.15,"N","now","Now Ren bows to everyone. His teacher. The mailman. Even the fridge.")],0.3),
 (13, 0, [(0.3,"N","question","Would YOU remember to bow?")],1.8),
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
