"""level0 "In This Town, Everyone Gets a Level at 16… Mine Said ZERO" — power-rise / wonder + heart, humor: none (user's choice 2026-12-17).
Town Graymarsh, cast: Rowan (16, level 0, first-person narrator), Lia (little sister), Darius (S-rank). NARRATOR ONLY = Rowan; quotes are spoken by him.
Narrator v2 = am_adam 0.82 +6 st. Plan: STORY.json (passes story_plan_check)."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us")}
# (scene id = STORY beat + 1, min length, lines (gap, spk, key, text[, emo]), tail)
SCENES = [
 (1, 7.0, [(0.15, "N", "hook", "In Graymarsh, everyone gets a level at sixteen."),
           (0.3, "N", "strong", "The strong ones become hunters."),
           (0.5, "N", "zero", "Mine said... zero.", "sad")], 1.6),
 (2, 9.0, [(0.3, "N", "nogates", "Level zero. No gates. No hunting."),
           (0.3, "N", "mop", "So I mop the floor of the Hunter Hall."),
           (0.4, "N", "darius", "And Darius, the only S-rank in town, made sure I never forgot it.")], 0.8),
 (3, 11.0, [(0.4, "N", "night", "At night, I work at the laundromat."),
            (0.3, "N", "lia", "My little sister Lia keeps me company. Every night, she draws me."),
            (0.6, "N", "drawing", "In armour. My brother. The strongest.", "sad")], 1.2),
 (4, 9.0, [(0.4, "N", "spin", "At three-oh-seven, machine nine started spinning. It was empty."),
           (1.4, "N", "took", "It opened... and it took Lia.")], 1.0),
 (5, 8.0, [(0.5, "N", "access", "Access. Level below one only."),
           (0.4, "N", "toostrong", "Every hunter in Graymarsh was too strong to follow her."),
           (0.3, "N", "exceptme", "Except me.")], 0.8),
 (6, 10.0, [(0.5, "N", "inside", "Inside, something was waiting."),
            (0.3, "N", "knight", "The Red Knight. Level sixty-one."),
            (1.6, "N", "onehit", "One hit... and I couldn't stand up.", "sad")], 1.0),
 (7, 8.0, [(0.4, "N", "window", "Then a window opened. Only for me."),
           (0.4, "N", "first", "Level zero is not the weakest. It is the first."),
           (0.6, "N", "yes", "I said yes.")], 1.2),
 (8, 7.0, [], 7.0),
 (9, 13.0, [(15.0, "N", "kneel", "Kneel.")], 8.8),   # v6 fight (13.4 s) + kneel + SYSTEM recruit + shadow absorb
 (10, 15.0, [(0.8, "N", "walkout", "When I walked out, the whole town was watching. Even Darius."),
             (0.5, "N", "liasays", "Lia looked up at me. You look like my drawing."),
             (1.0, "N", "laughed", "Everyone laughed at zero. Nobody asked what comes before one."),
             (0.8, "N", "q", "What level would YOU be?")], 2.6),
]
def polish(s, sr):
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s)
    s = s + 0.5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s)
    env = np.abs(s); g = np.where(env > 0.25, 0.25 / np.maximum(env, 1e-6), 1.0) ** 0.4
    return s * g
t, scenes, caps, vo = 0.0, [], [], {}
for sid, ml, segs, tail in SCENES:
    start, cur = t, t
    for seg in segs:
        gap, spk, key, text = seg[:4]; emo = seg[4] if len(seg) > 4 else None; cur += gap
        voice, speed, pitch, lang = SPK[spk]
        s, sr = k.create(text, voice=voice, speed=speed * (narrator_emo(emo) if emo else 1), lang=lang)
        a = np.where(np.abs(s) > 0.004)[0]; s = s[max(0, a[0] - 2400): a[-1] + 2400] if len(a) else s
        s = resample_poly(s, pitch[1], pitch[2]); s = polish(s, sr); s = level(s, -19.0)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = text.replace("...", "… ").split(); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
print("duration", round(t, 2), [(s["id"], round(s["end"] - s["start"], 1)) for s in scenes])
