"""lies1 "In This Town, Every Lie Leaves a Glowing Footprint" — mystery, humor: none (user's choice 2026-12-17).
New town Ashbrook, new cast: Nico (12, detective), Grandpa Abel (bell-ringer), Mayor Pell. NARRATOR ONLY; quotes are spoken by the narrator.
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
 (1, 7.0, [(0.15, "N", "hook", "In this town, EVERY lie leaves a glowing footprint."),
           (0.3, "N", "teeth", "I brushed my teeth."),
           (1.0, "N", "nobody", "So nobody lies. Until the morning the town bell was GONE.")], 0.6),
 (2, 11.0, [(0.4, "N", "ritual", "Every sunset, Nico rang that bell with Grandpa Abel."),
            (0.4, "N", "promise", "Now the mayor made a promise. Find the thief by sunset, and win the golden badge."),
            (0.4, "N", "electric", "If not, a new electric bell. And no more Abel.", "sad")], 0.8),
 (3, 12.0, [(0.4, "N", "asked", "Nico asked everyone the same question. Did you take the bell?"),
            (0.3, "N", "no", "No. No. No."),
            (0.6, "N", "notone", "Not one footprint."),
            (1.0, "N", "shrug", "Grandpa Abel just shrugged. I didn't steal anything.")], 1.2),
 (4, 10.0, [(0.5, "N", "tower", "Then, at the tower, Nico saw them."),
            (0.6, "N", "trail", "Glowing footprints. All the way up the stairs."),
            (1.4, "N", "mayor", "And they fit only ONE pair of shoes.")], 1.2),
 (5, 11.0, [(0.3, "N", "didyou", "Did you steal the bell?"),
            (0.4, "N", "mayorno", "No."),
            (1.0, "N", "noglow", "No glow. The truth."),
            (0.5, "N", "other", "His footprints came from another lie. He told Abel nothing would change. The new bell was already here.")], 0.9),
 (6, 10.0, [(0.4, "N", "sun", "The sun was going down."),
            (0.8, "N", "stop", "Nico stopped looking for footprints... and looked for what nobody else did."),
            (1.0, "N", "rust", "Rust. A tiny trail of rust.")], 1.6),
 (7, 12.0, [(0.6, "N", "shed", "It ended at Grandpa Abel's shed."),
            (0.8, "N", "made", "I made this bell fifty years ago."),
            (0.3, "N", "yours", "You can't steal what's yours."),
            (0.5, "N", "never", "He never said no. He never lied. So there was nothing to see.")], 1.6),
 (8, 9.0, [(0.5, "N", "badge", "At sunset, the mayor held out the golden badge. Did you find the bell?"),
           (2.4, "N", "nicono", "No."),
           (0.9, "N", "first", "His very first lie. And he didn't regret it.", "sad")], 1.4),
 (9, 8.0, [(1.4, "N", "q", "Be honest... would YOU have lied for Grandpa Abel?")], 2.8),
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
