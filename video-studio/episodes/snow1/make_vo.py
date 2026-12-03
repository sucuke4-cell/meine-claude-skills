"""snow1 "In This Town, Snowmen Come Alive at Night" — batch 2026-12-03, story 4. humor: A BIT (user 2026-12-03), emotional ending.
Town Frostbury (new): Pinecone Lane — one snowy street of wooden porch houses, a pine hill, a small fire station with a bell at the end.
Cast (new): Gus (9, new in town, round glasses, yellow beanie, too-long blue scarf), his crooked snowman Wobbles, the twins Marlow + Cosmo
and their perfect snowman Sir Frostington, Mr. Hollis's gym snowman. Snowmen move with snow_kit (stick arms on 2-bone IK from dance-rig).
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
       "G": ("am_puck", 1.0, ("rs", 1000, 1250), "en-us"),       # Gus, 9
       "C": ("am_eric", 1.06, ("rs", 1000, 1180), "en-us"),      # Cosmo, 10
       "M": ("af_river", 1.04, ("rs", 1000, 1150), "en-us")}     # Marlow, 10
TWIN = None
SCENES = [
 (1, 0, [(0.4,"N","alive","In Frostbury, every snowman comes alive at night."),
         (0.2,"N","protect","To protect the family that built it.")],0.4),
 (2, 0, [(0.1,"N","shovel","They shovel driveways. They chase off raccoons."),
         (0.3,"N","pushups","Mr. Hollis's snowman does push-ups."),
         (0.6,"N","head","And loses his head. Every night.")],0.8),
 (3, 0, [(0.1,"N","new","Gus was new in town. He built his first snowman alone."),
         (0.3,"G","crooked","Okay. You're… a little crooked."),
         (0.3,"C","straight","Yours can't even stand up straight."),
         (0.3,"G","purpose","He's leaning… on purpose.")],0.8),
 (4, 0, [(0.2,"N","woke","That night, Wobbles woke up… and fell over."),
         (0.5,"N","porch","But he sat on Gus's porch all night anyway.")],0.4),
 (5, 0, [(0.3,"N","wave","Gus waved from his window. Wobbles waved back.")],2.0),
 (6, 0, [(0.2,"N","wind","On Christmas Eve, the wind blew hard. Old lights on the twins' porch sparked."),
         (0.4,"N","asleep","Everyone was asleep.")],0.8),
 (7, 0, [(0.2,"N","every","Every snowman on the street woke up. But snowmen can't go near fire.")],1.2),
 (8, 0, [(0.4,"N","didnt","Wobbles didn't stop."),
         (0.3,"N","doors","He banged on every door. He rang the fire bell."),
         (0.5,"N","threw","Then he threw himself onto the flames.")],1.6),
 (9, 0, [(0.3,"N","truck","When the fire truck came, the fire was already out."),
         (0.6,"N","left","All that was left was a bucket. And a crooked carrot.")],1.2),
 (10, 0, [(0.3,"C","saved","He saved our house.","sad"),
          (0.5,"M","leaning","He wasn't crooked. He was leaning toward us.","sad")],1.2),
 (11, 0, [(0.3,"N","morning","The next morning, every kid on Pinecone Lane built a crooked snowman."),
          (0.4,"N","you","What would YOUR snowman look like?")],2.4),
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
