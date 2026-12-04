"""party1 "In This Town, Everybody Goes Out Partying… Except Me" — trend batch 2026-12-04 (Huss Huss Huss trend, own story). humor: strong
(Claude's choice, user allowed), human-speak allowed. Town Glowmont (new): neon party street, an empty outdoor court, the arena.
Cast (new): Benny (13, baller, red headband), Teddy (his friend, party guy), Coach Barlow, Grandma Pearl, Mayor Quint, the referee. Narrator am_adam 0.82 +6 st (unchanged)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "B": ("am_puck", 1.02, ("rs", 1000, 1150), "en-us"),      # Benny, 13
       "T": ("am_eric", 1.1, ("rs", 1000, 1100), "en-us"),       # Teddy
       "C": ("bm_lewis", 0.86, ("rs", 1040, 1000), "en-gb"),     # Coach Barlow (exhausted)
       "R": ("am_onyx", 1.0, ("rs", 1000, 1000), "en-us")}       # referee
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","every","In Glowmont, everybody goes out partying. Every. Single. Night.")],0.3),
 (2, 0, [(0.1,"N","grandma","Grandma parties. The mayor parties."),
         (0.25,"N","dog","Even the police dog parties.")],0.6),
 (3, 0, [(0.1,"N","except","Everybody… except Benny."),
         (0.3,"B","huss1","Huss. Huss. Huss.")],0.4),
 (4, 0, [(0.1,"B","meme","In this town, everybody goes out partying… except me."),
         (0.3,"B","huss2","Huss. Huss. Huss.")],0.5),
 (5, 0, [(0.1,"T","bro","Bro! Come out! It's foam night!","excited"),
         (0.3,"B","cant","No. I have practice. Huss, huss.")],0.5),
 (6, 0, [(0.1,"N","nights","Three hundred nights. Three hundred parties. Benny missed every single one.")],0.5),
 (7, 0, [(0.1,"N","game","Then came the big game."),
         (0.3,"C","ball","Where… is… the ball?","tired"),
         (0.4,"N","asleep","The whole team had partied till sunrise.")],0.6),
 (8, 0, [(0.1,"R","players","Glowmont! Where. Are. Your. Players?"),
         (0.3,"B","here","Right here. Huss.")],0.5),
 (9, 0, [(0.2,"N","five","Five against one."),
         (0.4,"B","huss3","HUSS! HUSS! HUSS!","shout")],1.6),
 (10, 0, [(0.2,"N","won","Benny won. Alone.")],1.2),
 (11, 0, [(0.2,"N","first","That night, for the first time ever, Benny went to the party."),
          (1.0,"B","seriously","…Seriously?")],1.0),
 (12, 0, [(0.2,"N","you","Would YOU party… or practise?")],2.4),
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
