"""gifts1 "In This Town, Every Gift Shows How Much Love It Took" — batch 2026-12-03, story 2. humor: NONE (user 2026-12-03). Quiet, emotional.
Town Lanternby (new): paper lanterns over snowy streets, a school hall with a tree, Sadie's tiny row-house kitchen by the railway, Preston's empty glass villa.
Cast (new): Sadie (11, poorest kid, red braid, patched grey coat), Preston (12, richest kid, alone), Sadie's mom (night-shift cleaner),
Preston's dad (always on the phone), classmate Nell. Narrator am_adam 0.82 +6 st (unchanged)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "S": ("af_nova", 0.98, ("rs", 1000, 1120), "en-us"),      # Sadie, 11
       "P": ("am_michael", 0.96, ("rs", 1000, 1180), "en-us"),   # Preston, 12
       "M": ("af_heart", 0.92, ("rs", 1000, 1000), "en-us"),     # Sadie's mom (tired, warm)
       "K": ("af_sky", 1.04, ("rs", 1000, 1100), "en-us")}       # classmate Nell
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","number","In Lanternby, every gift shows a number."),
         (0.3,"N","notprice","Not the price. The love it took.")],0.5),
 (2, 0, [(0.1,"N","flowers","Flowers from a gas station. One."),
         (0.3,"N","soup","Grandma's soup. Eight hundred.")],0.6),
 (3, 0, [(0.1,"N","santa","At school, it was Secret Santa week."),
         (0.2,"N","drew","Sadie drew the one name nobody wanted."),
         (0.25,"K","what","Preston? What can SHE give HIM?","whisper")],0.6),
 (4, 0, [(0.1,"N","everything","Preston had everything. Sadie had nothing to buy anything with.")],0.6),
 (5, 0, [(0.1,"N","nights","So every night for three weeks, she unpicked her mom's old red scarf… and knitted."),
         (0.4,"M","bed","Sadie, love. Go to bed.","tired"),
         (0.3,"S","almost","Almost done."),
         (0.4,"N","twice","She started over twice.")],0.8),
 (6, 0, [(0.1,"N","courier","On gift day, Preston's present came by courier. From his dad."),
         (0.3,"N","phone","The newest phone. The number said…"),
         (0.6,"N","three","three."),
         (0.4,"P","whatever","Whatever. It's fine.")],0.8),
 (7, 0, [(0.1,"N","newspaper","Then Sadie handed him something wrapped in newspaper."),
         (0.3,"K","sock","Is that… a sock?","whisper"),
         (0.6,"N","climb","Then the number started to climb.")],2.6),
 (8, 0, [(0.2,"N","nines","Nine thousand, nine hundred and ninety-nine.")],1.2),
 (9, 0, [(0.2,"P","nobody","Nobody's ever… made me something before.","sad"),
         (0.6,"N","crooked","It was crooked. He didn't take it off.")],1.0),
 (10, 0, [(0.1,"N","note","That night, Preston left the phone on his dad's desk. With a note."),
          (0.6,"N","read","His dad read it… and put his own phone down.")],1.0),
 (11, 0, [(0.2,"N","morning","On Christmas morning, there was a small box at Sadie's door."),
          (0.5,"N","best","What's the best gift YOU ever got?")],2.4),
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
        # keep soft onsets (sh, j, f): threshold 0.01 + 25 ms pre-roll cut 'She started…' to '…e started' (gifts1/pets1 lesson)
        a = np.where(np.abs(s) > 0.004)[0]; s = s[max(0, a[0] - 2400): a[-1] + 2400] if len(a) else s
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
