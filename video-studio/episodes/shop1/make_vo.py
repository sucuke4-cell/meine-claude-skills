""""The Hundred-Year Shop" — tsukumogami folklore (objects that wake at 100), original story/town/cast. humor: medium (user, 2026-11-30)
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
       "M": ("af_nicole", 1.0, ("rs", 1000, 1100), "en-us"),      # Mika, 13
       "D": ("am_michael", 0.95, ("rs", 1000, 1000), "en-us"),    # Dad
       "U": ("af_bella", 1.15, ("rs", 1000, 1300), "en-us"),      # the umbrella (squeaky)
       "P": ("bm_george", 0.85, ("rs", 1060, 1000), "en-gb")}     # the teapot (grumpy, old)
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","Every thing that turns one hundred years old... wakes up.","mysterious")],0.15),
 (2, 0, [(0.1,"N","shop","Grandpa left Mika a shop full of old things. Tonight, Dad wanted it all in the trash."),
         (0.2,"D","junk","It's junk, Mika. Out it goes.")],0.2),
 (3, 0, [(0.15,"N","midnight","At midnight, the old clock struck twelve... and every single thing in the shop turned one hundred.","mysterious")],0.3),
 (4, 0, [(0.15,"N","lantern","A paper lantern opened one eye. And a long, red tongue.","scared")],0.2),
 (5, 0, [(0.1,"N","umbrella","An umbrella hopped off the shelf. On one leg."),
         (0.2,"U","hop","Hop! Hop! Who wants to throw US away?","angry")],0.2),
 (6, 0, [(0.15,"P","tea","One hundred years of tea. And THIS is the thanks?","angry")],0.2),
 (7, 0, [(0.15,"N","revenge","Then the doors slammed. Then the shadows grew. And the old things wanted Dad.","scared"),
         (0.2,"D","what","Mika... what is happening?","scared")],0.3),
 (8, 0, [(0.15,"M","wait","Wait! I'm sorry. Thank you... for a hundred years.","sad")],0.4),
 (9, 0, [(0.15,"N","blink","The lantern blinked. The teapot sniffed. And the umbrella cried a little."),
         (0.2,"U","nobody","Nobody ever said thank you!","sad")],0.3),
 (10, 0, [(0.15,"N","now","Now nothing in the shop gets thrown away. And on rainy days, the umbrella walks Mika to school.","happy")],0.3),
 (11, 0, [(0.15,"N","chair","But Dad's old armchair creaked. Tomorrow, it turns one hundred.","mysterious"),
          (0.3,"N","question","What would YOUR things say about you?")],1.8),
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
