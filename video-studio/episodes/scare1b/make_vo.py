"""scare1b "Never Count the Scarecrows" — REDO of scare1 (user 2026-12-06: no tension, no real story, too much at once, voice noises).
Plan: STORY.json (story-architect + horror-dread, passes story_plan_check) + TREATMENT.md (film-director). 11 beats, ~90 s, voice < 60 %.
Same town Wickerby (redo of the same story). Cast: Jonah (12, red beanie), Grandpa (yellow scarf, pocket watch), Mom.
Clean voices only (voice_fx without noise); Jonah = kid pitch rs 1000/1150 (voice-emotion). Grandpa's last line is muffled behind glass.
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
       "J": ("am_puck", 1.0, ("rs", 1000, 1150), "en-us"),       # Jonah, 12 (kid pitch, voice-emotion)
       "R": ("af_nicole", 0.98, ("rs", 1000, 1060), "en-us"),    # Mom
       "A": ("am_michael", 0.88, 1.0, "en-us")}                  # Grandpa
TWIN = None
MUFFLE = {"dont", "countme", "me"}   # behind the window glass
# scene = STORY.json beat (min length = beat duration)
SCENES = [
 (1, 5.0, [(0.15,"N","rule","In Wickerby... you never count the scarecrows.")],0.5),
 (2, 10.0, [(0.9,"J","why","Grandpa? Why can't we count them?"),
           (1.9,"A","because","Because every one of them...","mysterious"),
           (0.45,"A","was","was somebody who counted.","mysterious")],0.6),
 (3, 10.0, [(0.9,"A","hey","Hey. Here. Take my watch.","happy"),
           (0.5,"A","ticks","It ticks louder when you're scared."),
           (0.25,"A","brave","That's how you know you're being brave.")],0.6),
 (4, 11.0, [(5.2,"J","grandpa","Grandpa?","hushed")],0.6),
 (5, 8.0, [(0.5,"R","turnup","He'll turn up, honey. He always does.","sad"),
          (1.1,"J","then","Then I have to count them.","hushed")],0.6),
 (6, 8.0, [(0.9,"J","n1","One.","hushed"),(0.55,"J","n2","Two.","hushed"),(0.55,"J","n3","Three.","hushed"),
          (0.6,"J","n4","Four.","hushed"),(0.5,"J","n5","Five.","hushed"),(0.5,"J","n6","Six.","hushed")],0.6),
 (7, 5.0, [(1.0,"J","just","Six. Just six.","tired")],0.6),
 (8, 9.0, [(4.6,"J","seven","That's... seven.","scared")],0.6),
 (9, 10.0, [(5.6,"A","dont","Don't...","hushed"),(0.45,"A","countme","count...","hushed"),(0.4,"A","me","me.","hushed")],0.6),
 (10, 8.0, [(3.4,"J","already","I already did.","hushed")],0.6),
 (11, 6.0, [(0.4,"R","eight","Seven... Eight?","mysterious"),
           (0.9,"N","you","How many did YOU count?")],2.4),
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
        if key in MUFFLE: s = sosfilt(butter(4, 1400, 'low', fs=sr, output='sos'), s); s = s + 0.25 * np.concatenate([np.zeros(int(sr * 0.03)), s[:-int(sr * 0.03)]])
        s = level(s, -19.0)   # every line equally loud (whispers too)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
