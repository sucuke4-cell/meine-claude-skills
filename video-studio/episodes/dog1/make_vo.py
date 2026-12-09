"""dog1 "Biscuit Waited at the Gate" — heart / sad, town Willowmere. Humor: none (Claude's choice).
Plan: STORY.json (story-architect + heart-story, passes story_plan_check) + TREATMENT.md (film-director).
Cast (new): Mira (16), Grandpa Hal, her friend (no name). Biscuit never speaks. VOICE LOCK: one voice per character,
emotion = tempo, loudness, pauses. Narrator am_adam 0.82 +6 st (unchanged). Clarity: the narrator names each day."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "M": ("af_heart", 0.95, 1.0, "en-us"),                 # Mira, 16
       "H": ("bm_george", 0.84, ("rs", 1060, 1000), "en-gb"),  # Grandpa Hal (slow, low)
       "F": ("af_jessica", 1.05, ("rs", 1000, 1060), "en-us")} # her best friend
# (scene id = STORY.json beat + 1, min length = beat duration, lines, tail)
SCENES = [
 (1, 6.0, [(0.9, "N", "every", "Every school day at four... for nine years..."),
           (0.3, "N", "waited", "Biscuit waited at this gate.")], 0.9),
 (2, 11.0, [(1.6, "M", "hey", "Hey, old man.", "happy"),
            (0.6, "N", "taps", "Two taps. One paw. Then the long way home.")], 4.0),
 (3, 10.0, [(0.6, "H", "vet", "The vet says the city's too much for him. He stays with me."),
            (0.5, "N", "saturday", "Mira was moving on Saturday. Five more walks."),
            (0.4, "M", "change", "Then we don't change anything.")], 1.0),
 (4, 9.0, [(0.3, "N", "monday", "Monday, he had to rest on the bridge."),
           (1.8, "N", "tuesday", "Tuesday, he was late."),
           (0.4, "M", "slowpoke", "You're late, slowpoke.", "sad")], 1.2),
 (5, 9.0, [(0.3, "N", "wednesday", "Wednesday."),
           (0.3, "F", "party", "Mira! Your goodbye party! Friday at four!", "excited"),
           (0.5, "M", "atfour", "At four?"),
           (0.3, "F", "haveto", "You HAVE to come!", "excited")], 2.0),
 (6, 10.0, [(0.3, "N", "thursday", "Thursday."),
            (2.4, "M", "biscuit", "Biscuit?", "scared"),
            (2.0, "H", "tried", "He tried, kiddo. Waiting is his job.", "sad")], 1.4),
 (7, 7.0, [(2.0, "M", "notready", "I'm not ready.", "whisper")], 2.6),
 (8, 9.0, [(0.3, "N", "friday", "Friday. Three fifty-five."),
           (2.6, "M", "comeyou", "You don't have to wait today. I'll come to you.", "sad")], 1.0),
 (9, 10.0, [(5.0, "N", "longway", "The long way. One last time.")], 2.5),
 (10, 6.0, [(1.6, "M", "yourturn", "Wait for Grandpa now, okay?", "sad")], 1.4),
 (11, 7.0, [(2.8, "N", "who", "Who waited for YOU?")], 2.4),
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
        gap, spk, key, text = seg[:4]; emo = seg[4] if len(seg) > 4 else None
        voice, speed, pitch, lang = SPK[spk]; cur += gap
        s, sr = k.create(text, voice=voice, speed=speed * ((narrator_emo(emo) if spk == 'N' else EMO[emo]['speed']) if emo else 1), lang=lang)
        a = np.where(np.abs(s) > 0.004)[0]; s = s[max(0, a[0] - 2400): a[-1] + 2400] if len(a) else s
        if isinstance(pitch, tuple): s = resample_poly(s, pitch[1], pitch[2])
        elif pitch != 1.0: s = np.interp(np.arange(0, len(s), pitch), np.arange(len(s)), s)
        if emo and spk != 'N': s = perform(s, sr, emo)          # same_voice=True (VOICE LOCK)
        if spk == "N": s = polish(s, sr)
        s = level(s, -19.0)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = chunks(text, 1); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
print("duration", round(t, 2), [(s["id"], round(s["end"] - s["start"], 1)) for s in scenes])
