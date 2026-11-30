"""meme2 "In Our Town, Nobody Says I Love You. You Flex It." — original story from the viral "bicep heart" flex trend (Nov 2026).
humor: strong (user, 2026-11-30; human-speak allowed). Original cast: Leo (noodle arms), Mia (birthday girl), Brock (huge rival), town folks.
Narrator am_adam 0.82 +6 st (fixed, no effects)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "L": ("am_puck", 1.02, ("rs", 1000, 1120), "en-us"),       # Leo (teen, nervous)
       "M": ("af_bella", 1.0, ("rs", 1000, 1040), "en-us"),       # Mia
       "B": ("am_fenrir", 0.92, ("rs", 1120, 1000), "en-us")}     # Brock (huge, deep, slow)
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In our town, you never say I love you. You flex it.")],0.3),
 (2, 0, [(0.1,"N","everyone","The mailman flexes it. Your grandma flexes it. Even the baby flexes it.")],0.4),
 (3, 0, [(0.1,"N","noodle","Leo has noodle arms. When Leo flexes, it looks like a sad paperclip.")],0.4),
 (4, 0, [(0.1,"N","birthday","And tomorrow is Mia's birthday."),
         (0.2,"L","oneday","I have one day to get biceps.","scared")],0.4),
 (5, 0, [(0.1,"N","lifted","He lifted weights. Then he lifted his cat. Then he lifted a spoon."),
         (0.3,"N","spoon","The spoon won.")],0.6),
 (6, 0, [(0.1,"N","party","Then came the party."),
         (0.2,"B","watch","Watch this, noodle.","sarcastic")],1.6),
 (7, 0, [(0.15,"N","turn","Then it was Leo's turn. Everybody stared.")],0.6),
 (8, 0, [(0.1,"N","only","So Leo did the only thing he could.")],0.9),
 (9, 0, [(0.25,"M","finally","Finally. Someone who uses his hands.","happy"),
         (0.2,"N","smiled","But Mia wasn't looking at Brock anymore. She smiled at Leo.")],0.5),
 (10, 0, [(0.15,"N","stuck","Brock flexed so hard, his arms got stuck. They're still stuck.")],0.7),
 (11, 0, [(0.3,"N","question","Pick one. Would YOU send a bicep heart, or a finger heart?")],1.8),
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
