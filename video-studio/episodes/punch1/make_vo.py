"""punch1 "In This Town, Every Baby Monkey Gets a Hug… Except Tilly" — trend batch 2026-12-04 (inspired by the Punch-the-monkey trend,
own story, own characters). humor: none (Claude's choice: an emotional story). Place: Monkey Hollow, a jungle enclosure (new).
Cast (new): Tilly (baby monkey) + her plush orangutan Mister Bobo, Grandpa Rufus (old silver monkey), the troop, a new baby at the end.
Narrator am_adam 0.82 +6 st (unchanged)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "T": ("af_sky", 1.0, ("rs", 1000, 1300), "en-us"),       # Tilly, small
       "G": ("bm_george", 0.82, ("rs", 1060, 1000), "en-gb")}   # Grandpa Rufus, old and slow
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","every","In Monkey Hollow, every baby monkey gets a hug.")],0.4),
 (2, 2.4, [(0.2,"N","except","Every baby… except Tilly.","sad")],0.8),
 (3, 0, [(0.1,"N","mom","Her mom left when she was two weeks old."),
         (0.3,"N","bobo","All she had was Mister Bobo.")],0.6),
 (4, 3.4, [(0.1,"N","tried","Every day, she tried to join the others.")],1.0),
 (5, 0, [(0.2,"N","night","And every night, she hugged Mister Bobo… and pretended he hugged back.","sad")],1.0),
 (6, 0, [(0.2,"N","grandpa","Then one morning, old Grandpa Rufus sat down next to her.")],0.4),
 (7, 0, [(0.1,"G","friend","That's a fine friend you've got there."),
         (0.4,"T","name","He's… Mister Bobo.","whisper")],0.6),
 (8, 0, [(0.1,"N","stayed","He didn't say much. He just stayed.")],0.6),
 (9, 3.2, [(0.1,"N","again","The next day, he stayed again. And the day after that.")],0.5),
 (10, 2.8, [(0.2,"N","alone","Until one day, Tilly wasn't alone anymore.")],1.2),
 (11, 0, [(0.2,"N","years","Years later, a new baby came to Monkey Hollow. Alone.")],0.6),
 (12, 3.0, [(0.2,"N","knew","Tilly knew exactly what to do.")],1.8),
 (13, 0, [(0.2,"N","you","Who was YOUR Mister Bobo?")],2.6),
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
