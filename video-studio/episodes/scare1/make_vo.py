"""scare1 "In this town, you never count the scarecrows." — HORROR (no humor, user 2026-12-06), no blood, no violence on screen.
Town Wickerby (new): cornfields in fog, full moon, one farmhouse with a porch, a dirt path, scarecrows everywhere (shared/scarecrow_kit.js).
Cast (new): Jonah (12, red beanie), his mom Ruth, Grandpa Amos (yellow raincoat), neighbour Mrs. Pell (knows the rule).
Twist: whoever counts becomes the next scarecrow — #8 wears Grandpa's coat, #9 is an empty post with Jonah's beanie; next morning Ruth counts.
No music (user 2026-12-06: no horror track in video-studio/music → silence + sound design). Whispers levelled like every line (voice-emotion).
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
       "J": ("am_puck", 1.0, ("rs", 1000, 1250), "en-us"),       # Jonah, 12
       "R": ("af_nicole", 0.98, ("rs", 1000, 1060), "en-us"),    # Ruth, his mom
       "A": ("am_michael", 0.9, 1.0, "en-us"),                   # Grandpa Amos
       "P": ("bf_isabella", 0.88, 1.0, "en-gb")}                 # Mrs. Pell, old neighbour
TWIN = None
SCENES = [
 (1, 2.4, [(0.35,"N","rule","In this town, you never count the scarecrows.")],0.5),
 (2, 0, [(0.1,"N","nobody","Nobody in Wickerby knows how many there are."),
         (0.25,"N","asks","And nobody asks.")],0.6),
 (3, 0, [(0.2,"P","eyes","Eyes on the road, Jonah. Never on the field.","mysterious"),
         (0.35,"A","straw","Ha. It's just straw, kid.","happy")],0.6),
 (4, 0, [(0.2,"N","walk","Then Grandpa went for a walk in the fog."),
         (0.35,"R","honey","He's just out walking, honey.","sad"),
         (0.4,"N","never","He never came back.")],0.9),
 (5, 0, [(0.2,"N","broke","That night, Jonah broke the rule."),
         (0.5,"J","six","Four. Five. Six.","whisper")],1.0),
 (6, 0, [(0.2,"N","next","The next night."),
         (0.6,"J","seven","Six. Seven?","scared")],1.0),
 (7, 0, [(0.2,"N","after","The night after that."),
         (0.5,"J","eight","That makes eight.","scared"),
         (1.3,"J","coat","That's Grandpa's coat.","scared")],0.9),
 (8, 4.2, [(0.2,"N","field","So Jonah went into the field.")],0.4),
 (9, 4.6, [(1.2,"J","grandpa","Grandpa?","whisper")],1.6),
 (10, 0, [(0.4,"J","count","Seven. Eight.","mysterious"),
          (1.0,"J","nine","Nine.","scared")],2.4),
 (11, 0, [(0.3,"N","morning","The next morning, his mom stood on the porch."),
          (0.5,"R","ten","Eight. Nine. Ten.","mysterious"),
          (0.9,"N","you","How many did YOU count?")],2.6),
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
