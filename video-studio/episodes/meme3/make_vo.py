"""meme3 "In Glossbrook, Everything Has to Shine. Even the Dog." — original story in the viral Frutiger Aero look (glossy 2000s:
bubbles, aqua water, green hills, blue sky, glass) (Nov 2026). humor: strong (user, 2026-11-30; human-speak allowed).
Original cast: Dex (the only matte kid), the mayor (very glossy), a glossy dog. Narrator am_adam 0.82 +6 st (fixed, no effects)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "D": ("am_echo", 1.0, ("rs", 1000, 1100), "en-us"),        # Dex (dry, calm teen)
       "Y": ("bm_george", 1.02, ("rs", 1000, 1060), "en-gb")}     # the mayor (pompous)
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In Glossbrook, everything has to shine. Even the dog.")],0.3),
 (2, 0, [(0.1,"N","glossy","The grass is glossy. The houses are made of glass. The fish swim in bubbles, in the sky.")],0.4),
 (3, 0, [(0.1,"N","dex","Then Dex moved in. Dex was matte.")],1.0),
 (4, 0, [(0.1,"Y","reflect","Young man. You're not reflecting anything.","angry"),
         (0.25,"D","normal","I'm just a normal color.")],0.4),
 (5, 0, [(0.1,"N","polish","So they polished him. Then they waxed him. Then they sprayed him with window cleaner."),
         (0.25,"D","stop","Please stop.")],0.4),
 (6, 0, [(0.15,"N","noon","But then, at noon, the sun hit Glossbrook."),
         (0.25,"N","blind","Every shiny thing reflected it. The whole town went blind.")],0.6),
 (7, 0, [(0.15,"N","only","Only Dex could see. And the mayor was walking straight into the lake.")],0.5),
 (8, 0, [(0.2,"Y","saved","You saved me! How?","excited"),
         (0.25,"D","matte","Matte.")],0.8),
 (9, 0, [(0.15,"N","now","Now everyone in Glossbrook wears one matte thing. The mayor picked a hat. And Dex has a new best friend."),
         (0.2,"N","dog","The dog said no. The dog still shines.")],0.6),
 (10, 0, [(0.3,"N","question","Be honest. Are YOU glossy, or matte?")],1.8),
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
