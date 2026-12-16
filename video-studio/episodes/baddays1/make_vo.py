"""baddays1 "In This Town, You Can SELL Your Bad Days" — heart, humor: light (user's choice 2026-12-16).
New town Fernhollow, new cast: Mia (12), Grandpa Ollie, Mr. Grimsby (Bad Day Buyer). NARRATOR ONLY (user: one narrator voice is enough);
Grimsby's and Mia's words are quoted by the narrator. Narrator v2 = am_adam 0.82 +6 st (unchanged).
Plan: STORY.json (passes story_plan_check)."""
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
 (1, 6.5, [(1.3, "N", "hook", "In this town, EVERY bad day follows you around..."),
           (0.2, "N", "cloud", "as a little rain cloud.")], 0.8),
 (2, 11.5, [(0.3, "N", "shop", "But there's ONE shop in town that buys them.", "excited"),
            (0.5, "N", "sniff", "Mr. Grimsby sniffed Mia's cloud like fine wine."),
            (0.5, "N", "vintage", "Fell in a fountain. In front of your crush. Vintage."),
            (0.3, "N", "five", "Five coins.")], 1.4),
 (3, 9.5, [(0.4, "N", "grandpa", "On bad days, Grandpa always made burnt pancakes."),
           (0.3, "N", "taste", "Bad days make the good ones taste better."),
           (0.6, "N", "sold", "Today, Mia had already sold hers.")], 1.3),
 (4, 10.5, [(0.3, "N", "lego", "So she sold them all. Stepped on a Lego? One coin."),
            (0.3, "N", "homework", "Forgot her homework? Weak. Half a coin."),
            (0.4, "N", "tuesdays", "The man next to her sold every Tuesday he had.")], 1.0),
 (5, 10.5, [(0.5, "N", "never", "Mia never had a bad day again."),
            (1.2, "N", "quiet", "Slowly... the good days got quieter.", "sad"),
            (0.8, "N", "bday", "Her birthday felt like a Tuesday. And she had sold all of those.")], 1.4),
 (6, 9.5, [(0.4, "N", "letter", "Then Grandpa had a REALLY bad day."),
            (1.4, "N", "forgot", "Mia wanted to help. But she had forgotten how sad feels.", "sad")], 3.2),
 (7, 7.5, [(0.4, "N", "coins", "So she ran back with every coin she had."),
           (0.3, "N", "back", "I want them back. All of them.", "excited")], 0.8),
 (8, 10.0, [(0.5, "N", "jar", "Mr. Grimsby took down one dusty jar. His own."),
            (0.3, "N", "twelve", "He sold every bad day he had when he was twelve."),
            (0.3, "N", "smile", "That's why he can't smile anymore.", "sad"),
            (0.6, "N", "free", "Take them. Free.")], 1.0),
 (9, 12.0, [(1.6, "N", "burnt", "The pancakes tasted burnt..."),
            (0.3, "N", "perfect", "and perfect."),
            (0.4, "N", "felt", "She cried. Then laughed. She felt EVERYTHING again, and it felt like love."),
           (0.8, "N", "q", "Be honest... which bad day would YOU sell first?")], 2.6),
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
