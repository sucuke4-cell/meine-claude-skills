"""meme1 "In This Town, Every House Has a Karate Cat… Ours Is Orange" — original story from the viral "karate cat" + "orange cat" memes (Nov 2026).
humor: strong (user, 2026-11-30: "sehr lustig, humorvoll"; human-speak allowed for the script). Town (unnamed, "our town"), original cast:
Mango (lazy orange guard cat, block-style animal avatar), Mrs. Pryce (neighbour with a pool), a burglar, a police officer.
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
       "P": ("bf_isabella", 0.96, ("rs", 1040, 1000), "en-gb"),   # Mrs. Pryce, neighbour (dry, posh)
       "B": ("am_onyx", 0.95, ("rs", 1040, 1000), "en-us"),       # burglar (low, sneaky; am_michael said "kitty" like "carry")
       "O": ("am_eric", 1.0, ("rs", 1000, 1000), "en-us"),        # police officer
       "C": ("af_sky", 1.05, ("rs", 1000, 1260), "en-us")}        # Mango (tiny high voice: only "Hi-yah!" and "Meow.")
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In our town, every house has a guard cat that knows karate. Ours is orange.")],0.3),
 (2, 0, [(0.1,"N","belts","The neighbor's cat has a black belt. The other neighbor's cat has a brown belt."),
         (0.2,"N","ate","Our cat, Mango, ate his belt.")],0.5),
 (3, 0, [(0.1,"P","failed","That cat failed karate school. Twice. He fell asleep during the exam.","sarcastic")],0.4),
 (4, 0, [(0.1,"N","sleeps","Mango sleeps nineteen hours a day. The other five hours, he thinks about sleeping.")],0.4),
 (5, 0, [(0.15,"N","night","Then, one night, a burglar climbed through our window.","mysterious"),
         (0.25,"B","kitty","Nice kitty cat. Good, sleepy kitty cat.","sarcastic")],0.3),
 (6, 0, [(0.1,"N","tail","The burglar stepped on Mango's tail."),
         (0.5,"N","mistake","Big mistake.")],0.3),
 (7, 0, [(0.2,"N","eye","But Mango wasn't asleep. He opened one eye."),
         (0.35,"C","hiyah","Hi-yah!","shout")],0.2),
 (8, 0, [(0.1,"N","kick","Kick. Then another kick. Then a spin kick. The burglar flew out the window, over the fence, and into Mrs. Pryce's pool.","excited")],1.2),
 (9, 0, [(0.15,"O","who","Okay. Who did this?"),
         (0.5,"C","meow","Meow.")],0.5),
 (10, 0, [(0.15,"N","blackbelt","The next day, Mango got his black belt. He ate that one too. Mrs. Pryce still doesn't trust him.")],0.5),
 (11, 0, [(0.3,"N","question","Be honest. Is YOUR cat a guard cat, or a pillow?")],1.8),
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
