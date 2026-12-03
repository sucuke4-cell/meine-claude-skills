"""thoughts1 "In This Town, Everyone Can Hear Your Thoughts… for 1 Minute a Day" — batch 2026-12-03, story 3. humor: STRONG (user 2026-12-03),
turns warm at the end. Town Quillford (new): town square with a big clock, school with a maths class + empty music room, Dad's diner.
Cast (new): Dev (14, braces, orange hoodie), Ramona (green beret), Otis (15, quiet, big brown parka), Mr. Pratt (maths), Mayor Grimsby,
Dev's dad (diner), a bride. THOUGHT lines (keys in THOUGHT) get an echo so you hear they are thoughts. Narrator am_adam 0.82 +6 st (unchanged)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "D": ("am_liam", 1.06, ("rs", 1000, 1120), "en-us"),      # Dev, 14
       "O": ("am_echo", 0.9, ("rs", 1000, 1060), "en-us"),       # Otis, 15, quiet
       "R": ("af_bella", 1.0, ("rs", 1000, 1080), "en-us"),      # Ramona
       "P": ("bm_fable", 0.96, ("rs", 1000, 1000), "en-gb"),     # Mr. Pratt
       "Y": ("am_onyx", 0.95, ("rs", 1000, 1000), "en-us"),      # Mayor Grimsby
       "F": ("am_michael", 1.0, ("rs", 1000, 1000), "en-us"),    # Dev's dad
       "B": ("af_kore", 1.02, ("rs", 1000, 1000), "en-us")}      # the bride
THOUGHT = {"ring", "pants", "floor", "x", "hair", "stop", "day", "mirror", "first", "best"}
TWIN = None
SCENES = [
 (1, 0, [(0.05,"B","ring","…Is that his MOM's ring?"),
         (0.3,"N","rule","In Quillford, everyone can hear your thoughts. For one random minute a day.")],0.4),
 (2, 0, [(0.1,"Y","pants","I'm not wearing pants under this podium."),
         (0.5,"F","floor","That burger fell on the floor. Twice.")],0.8),
 (3, 0, [(0.1,"N","onerule","Dev had one rule. Never think about Ramona."),
         (0.25,"D","dont","Don't think about her. Don't think about her.","whisper")],0.5),
 (4, 0, [(0.1,"P","pencils","Five minutes left. Pencils moving."),
         (0.35,"D","x","What is x… x is my ex… I don't have an ex…"),
         (0.25,"D","hair","Ramona has really nice hair."),
         (0.3,"N","thirty","Thirty heads turned. Including Ramona's.")],1.2),
 (5, 0, [(0.05,"D","stop","Stop thinking. Do NOT think about Ramona. Don't think about—","scared")],1.0),
 (6, 0, [(0.2,"N","hid","Dev hid in the empty music room. Then he heard someone else's minute.")],0.8),
 (7, 0, [(0.2,"O","day","Day two hundred and twelve, eating lunch alone."),
         (0.6,"O","mirror","I practise saying hi every morning. In the mirror."),
         (0.6,"O","first","Maybe tomorrow… someone says it first."),
         (0.5,"N","know","Otis didn't know anyone could hear him.")],1.0),
 (8, 0, [(0.3,"D","hi","Hi."),
         (0.6,"O","heard","…You heard all that?"),
         (0.3,"D","even","Yeah. I also told thirty people Ramona has nice hair. So… we're even.")],1.4),
 (9, 0, [(0.2,"N","next","The next day, Dev didn't eat lunch alone. Neither did Otis."),
         (0.3,"R","sit","Can I sit here?"),
         (0.6,"D","best","Best. Day. Ever.","excited")],1.6),
 (10, 0, [(0.2,"N","ruin","Which minute would ruin YOUR day?")],2.4),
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
        if key in THOUGHT:   # thoughts: own voice + short echo + a soft room (you hear it is a thought, it stays understandable)
            d1, d2 = int(0.085 * sr), int(0.17 * sr); e = np.zeros(len(s) + d2); e[:len(s)] += s; e[d1:d1 + len(s)] += 0.32 * s; e[d2:d2 + len(s)] += 0.14 * s; s = e
        s = level(s, -19.0)   # every line equally loud (whispers too)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
