"""meta1 "We Just Found Out We're Inside a TikTok Story…" — original meta comedy (Dec 2026). humor: strong (user 2026-12-02), human-speak allowed.
Town Loopwick (new): street + Mr. Pemberton's bakery; a cooking-show studio (the "wrong video"). Cast: Juno (13, notices everything), her brother
Ned (8), Mr. Pemberton (has exactly one line), Chef Rosa (the cooking video), a man in the background who has been waving for nine seconds,
and the Narrator — our real narrator (am_adam 0.82 +6 st, unchanged) — who becomes a character.
"""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "J": ("af_nova", 1.04, ("rs", 1000, 1080), "en-us"),      # Juno, 13
       "D": ("am_puck", 1.08, ("rs", 1000, 1260), "en-us"),      # Ned, 8
       "P": ("bm_george", 0.98, ("rs", 1060, 1000), "en-gb"),    # Mr. Pemberton, the baker
       "R": ("af_sarah", 1.02, ("rs", 1000, 1000), "en-us")}     # Chef Rosa (cooking video)
TWIN = None
SCENES = [
 (1, 0, [(0.05,"J","words","Wait. Why are there words under me?")],0.4),
 (2, 0, [(0.1,"N","first","Juno was the first person in Loopwick to notice the captions.")],0.3),
 (3, 0, [(0.15,"J","who","Who said that?!"),
         (0.15,"N","angrily","Said Juno, angrily."),
         (0.1,"J","notangry","I'm NOT angry!","shout"),
         (0.3,"N","angrily2","Said Juno. Angrily.")],0.8),
 (4, 0, [(0.1,"D","button","Juno! The sky has a button!"),
         (0.2,"N","follow","It was the follow button. It wasn't supposed to be there yet.")],0.5),
 (5, 0, [(0.1,"J","waving","Okay. Something is wrong. That man has been waving for nine seconds."),
         (0.3,"N","six","He had been waving for six videos.")],0.8),
 (6, 0, [(0.1,"P","bread","Good morning, Juno! Lovely day for bread!"),
         (0.5,"P","only","…That's it. That's my only line."),
         (0.3,"J","sad","That's so sad."),
         (0.2,"P","peace","I've made peace with it.")],0.8),
 (7, 0, [(0.1,"J","watching","If we're inside a video… then somebody is watching us."),
         (0.3,"N","you","Juno looked straight at you."),
         (0.4,"D","hi","Hi!")],0.8),
 (8, 0, [(0.1,"N","dizzy","Every time the video cut, they got dizzy."),
         (0.6,"J","stopcut","Stop. CUTTING.","shout")],0.5),
 (9, 0, [(0.1,"J","jump","Ned! Jump into the cut!"),
         (0.2,"N","wrong","They jumped. And landed in the wrong video.")],0.3),
 (10, 0, [(0.1,"R","butter","And now we add the butter… who are you?"),
          (0.2,"J","sorry","Sorry! Wrong video!")],0.6),
 (11, 0, [(0.1,"N","fade","Then the edges of the world started to fade."),
          (0.2,"J","whats","What's happening?"),
          (0.2,"N","over","The video was almost over.")],0.6),
 (12, 0, [(0.1,"J","comment","Wait! If they comment, the story keeps going. Right? Right?!"),
          (0.4,"N","probably","Probably."),
          (0.3,"J","please","Comment something. Anything. Please.")],0.6),
 (13, 0, [(0.2,"N","notangry2","Said Juno. Not angrily.")],2.0),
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
