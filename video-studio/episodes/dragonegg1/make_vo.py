""""In Emberfall, Every Kid Gets a Dragon… Except Otto" — original story, town Emberfall (mountain town under a volcano), original cast.
humor: strong (user, 2026-11-30: "humorvoll"; rival must be amazed at the end). Script wording checked with human-speak (user allowed it for this script).
Cast: Otto (10, no dragon, a lizard in a jar), Lucius (rival, shadow dragon Nightfang), Nugget (Otto's dragon: tiny → giant), race announcer.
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
       "O": ("am_puck", 1.04, ("rs", 1000, 1190), "en-us"),       # Otto, 10
       "L": ("bm_daniel", 0.95, ("rs", 1000, 1060), "en-gb"),     # Lucius, the rival (posh, smug)
       "A": ("bm_george", 1.0, ("rs", 1060, 1000), "en-gb")}      # race announcer
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In Emberfall, every kid gets a dragon egg on their tenth birthday. Otto got a lizard.")],0.3),
 (2, 0, [(0.1,"N","others","The other kids have dragons that breathe fire, carry the mail, and fly them to school."),
         (0.15,"N","jar","Otto's lizard sleeps in a jar."),
         (0.2,"O","resting","He's resting his wings.","happy")],0.4),
 (3, 0, [(0.1,"L","nice","Nice dragon, Otto. Does it breathe fire, or does it just breathe?","sarcastic")],0.9),
 (4, 0, [(0.1,"N","forest","So Otto walked into the forest under the volcano, where nobody goes."),
         (0.2,"N","tripped","He tripped over a rock. The rock was warm, and it was glowing."),
         (0.2,"O","rocks","Rocks don't glow.","scared")],0.5),
 (5, 0, [(0.15,"N","notrock","It wasn't a rock."),
         (0.6,"N","smallest","Out came the smallest dragon in Emberfall. It sneezed and set Otto's sock on fire."),
         (0.25,"O","nugget","I'm calling you Nugget.","happy")],0.4),
 (6, 0, [(0.1,"N","ate","Nugget ate breakfast, Otto's homework, and the neighbor's fence."),
         (0.2,"N","day3","On day three, he didn't fit in the bed."),
         (0.15,"N","day10","On day ten, he didn't fit in the house."),
         (0.15,"N","day30","On day thirty, the roof gave up.")],0.8),
 (7, 0, [(0.1,"N","race","Then came the Great Dragon Race. Lucius wins it every year."),
         (0.2,"A","ready","Riders, take your places!"),
         (0.2,"L","lizard","Where's your lizard, Otto?","sarcastic")],0.5),
 (8, 0, [(0.2,"N","shadow","Then a shadow covered the whole town.","mysterious"),
         (0.9,"O","bigger","He's a little bigger now.","happy")],0.6),
 (9, 0, [(0.15,"N","silent","Lucius didn't say a word. Nightfang hid behind him.")],0.5),
 (10, 0, [(0.15,"N","won","Otto won the race. Nugget ate the trophy.")],0.6),
 (11, 0, [(0.3,"N","question","What would YOU name your dragon?")],1.8),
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
