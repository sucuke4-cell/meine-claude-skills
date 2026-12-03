"""pets1 "In This Town, Pets Can Talk… But Only on Christmas Eve" — batch 2026-12-03, story 1. humor: strong (user 2026-12-03), emotional ending.
Town Bellmere (new): snowy hillside town, clock tower that shows PET HOUR, Toby's living room with a fireplace, Mrs. Fig's kitchen next door.
Cast (new): Toby (10), his very old golden retriever Barnaby, Mom, Grandpa Walt (dyed moustache) + his parrot Captain Pickles,
Duchess (Mrs. Fig's fat white Persian cat), a goldfish, a hamster, Rocket (the neighbour's hyper dog). Animals talk with human lips (pet_kit).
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
       "T": ("am_puck", 1.04, ("rs", 1000, 1200), "en-us"),      # Toby, 10
       "M": ("af_sarah", 1.0, ("rs", 1000, 1000), "en-us"),      # Mom
       "G": ("am_santa", 0.98, ("rs", 1000, 1000), "en-us"),     # Grandpa Walt
       "B": ("bm_daniel", 0.84, ("rs", 1050, 1000), "en-gb"),    # Barnaby, old dog: slow + warm
       "D": ("bf_emma", 0.94, ("rs", 1000, 1000), "en-gb"),      # Duchess, posh cat
       "P": ("am_eric", 1.12, ("rs", 1000, 1350), "en-us"),      # Captain Pickles, parrot: shrill
       "F": ("am_echo", 0.92, ("rs", 1000, 1080), "en-us"),      # goldfish
       "H": ("am_fenrir", 1.16, ("rs", 1000, 1300), "en-us"),    # hamster: frantic
       "R": ("am_liam", 1.16, ("rs", 1000, 1150), "en-us"),      # Rocket, hyper dog
       "W": ("af_nicole", 1.0, ("rs", 1000, 1000), "en-us")}     # Mrs. Fig
TWIN = None
SCENES = [
 (1, 0, [(0.05,"R","finally","Finally."),
         (0.25,"N","rule","In Bellmere, pets can talk. But only for one hour. On Christmas Eve.")],0.3),
 (2, 0, [(0.1,"N","wait","The whole town waits all year for it. People practise their questions.")],0.4),
 (3, 0, [(0.1,"N","toby","And nobody waited harder than Toby."),
         (0.2,"T","funny","Barnaby's gonna say something SO funny. I just know it.","excited")],0.5),
 (4, 0, [(0.1,"N","bell","Eleven fifty-nine. Then… the bell.")],1.4),
 (5, 0, [(0.1,"D","insult","This food is an insult."),
         (0.35,"D","pillow","Also, I sleep on your pillow every day. With my butt."),
         (0.2,"W","duchess","DUCHESS!","shout")],0.6),
 (6, 0, [(0.1,"P","dyes","GRANDPA DYES HIS MOUSTACHE!","shout"),
         (0.15,"G","pickles","Pickles!"),
         (0.15,"P","cookies","MOM ATE SANTA'S COOKIES!","shout")],1.0),
 (7, 0, [(0.1,"F","important","I had something really important to say…"),
         (0.6,"F","forgot","…blub. Forgot.")],0.6),
 (8, 0, [(0.1,"H","three","Three years. I've been running for three years."),
         (0.2,"H","going","WHERE AM I GOING?!","shout")],0.6),
 (9, 0, [(0.1,"R","love","I love you, I love you, I love you— SQUIRREL!","excited"),
         (0.5,"R","sorry","…Sorry. I love you.")],0.6),
 (10, 0, [(0.1,"T","turn","Okay, Barnaby. Your turn!","excited"),
          (0.5,"N","joke","But Barnaby didn't tell a joke.")],1.0),
 (11, 0, [(0.2,"B","walk","Thank you for every walk, Toby. Even the rainy ones."),
          (0.6,"B","world","You were my whole world.")],0.8),
 (12, 0, [(0.2,"B","tired","I'm very tired now."),
          (0.5,"B","next","Next Christmas… I won't be here to talk."),
          (0.8,"B","about","So I wanted my hour to be about you.")],1.0),
 (13, 0, [(0.2,"N","quiet","For the rest of the hour, nobody in Bellmere said a word.")],2.2),
 (14, 0, [(0.2,"N","window","Next Christmas Eve, Toby still sat by the window at midnight."),
          (0.4,"N","case","Just in case."),
          (0.7,"N","you","What would YOUR pet say to you?")],2.2),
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
