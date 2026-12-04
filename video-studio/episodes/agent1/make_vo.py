"""agent1 "In This Town, Everyone Auditions to Be the Next Secret Agent…" — trend batch 2026-12-04 (secret-agent casting trend; own
characters, no real actors). humor: strong (Claude's choice). Place: Marigold Manor (new) — the casting hall with a slow-mo runway, a laser
maze and a safe room. Cast (new): Director Vance, three hopeless candidates, Mrs. Tilda the cleaning lady (ex-agent). Narrator am_adam."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "D": ("af_jessica", 0.98, ("rs", 1000, 1000), "en-us"),    # Director Vance
       "M": ("bf_emma", 0.9, ("rs", 1060, 1000), "en-gb")}        # Mrs. Tilda
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","every","In Marigold, everyone auditions to be the next secret agent.")],0.3),
 (2, 0, [(0.1,"N","test1","Test one: the slow-motion entrance.")],1.6),
 (3, 0, [(0.1,"N","test2","Test two: the laser maze.")],1.8),
 (4, 0, [(0.1,"N","test3","Test three: the safe.")],1.6),
 (5, 0, [(0.1,"D","next","Next! NEXT!","angry")],0.5),
 (6, 0, [(0.1,"N","nobody","Nobody noticed Mrs. Tilda, the cleaning lady.")],0.4),
 (7, 2.6, [(0.1,"N","mopped","She mopped right through the lasers.")],0.4),
 (8, 2.2, [(0.1,"N","coffee","She caught a falling coffee without looking.")],0.4),
 (9, 2.6, [(0.1,"N","safe","And while dusting… she opened the safe.")],0.8),
 (10, 0, [(0.1,"D","who","Who… are you?","scared")],0.5),
 (11, 0, [(0.2,"M","retired","Agent Double-O-One. Retired.")],1.4),
 (12, 0, [(0.2,"N","you","Who would YOU cast?")],2.4),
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
