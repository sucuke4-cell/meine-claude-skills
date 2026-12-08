"""lights1 "The Porch Lights Go Out One House at a Time" — horror, town Larkmoor (Larkin Street 7 → 9 → 11 → 13 → 15).
Plan: STORY.json (story-architect + horror-dread, passes story_plan_check incl. retell/questions/acts) + TREATMENT.md (film-director).
Cast (new): Nell (11), Dad, Mrs. Ober (no. 7). VOICE LOCK (user 2026-12-08, scare1b): every character keeps ONE voice —
perform() runs with same_voice=True (pitch ±0.3 st max); emotion = tempo, loudness, pauses. The changed people talk calm and slow.
Narrator am_adam 0.82 +6 st (unchanged). Clarity (user: "had to watch several times"): the narrator states the countdown facts
("Three houses left. Three nights.", "Night one.", "That night, Dad didn't whistle.") so the logic is clear on the first watch."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "L": ("af_sky", 1.0, ("rs", 1000, 1120), "en-us"),      # Nell, 11 (kid pitch, fixed for every line)
       "D": ("am_michael", 0.92, 1.0, "en-us"),               # Dad (warm, the same voice before AND after he changes)
       "O": ("bf_emma", 0.9, ("rs", 1080, 1000), "en-gb")}    # Mrs. Ober, no. 7 (changed: calm, slow)
# (scene id = STORY.json beat + 1, min length = beat duration, lines, tail)
SCENES = [
 (1, 5.0, [(0.25, "N", "rule", "In Larkmoor, the porch lights go out... one house at a time.")], 0.4),
 (2, 10.0, [(0.8, "N", "whoever", "And whoever's light goes out..."),
            (0.6, "N", "wakes", "wakes up different."),
            (1.4, "O", "lovely", "Lovely morning, Nell.", "happy")], 0.8),
 (3, 11.0, [(0.5, "L", "count", "Nine... eleven... then us.", "scared"),
            (0.4, "N", "three", "Three houses left. Three nights."),
            (0.8, "D", "lighton", "Light's on, bug.", "happy"),
            (0.25, "L", "nothing", "Nothing's wrong.")], 2.6),          # the tail = Dad's whistle going upstairs (make_audio)
 (4, 9.0, [(0.3, "N", "night1", "Night one."),
           (2.2, "L", "someone", "Someone's on their porch...", "hushed")], 3.0),
 (5, 9.0, [(1.6, "L", "notburned", "It's not burned out.", "scared"),
           (0.4, "L", "unscrewed", "Somebody unscrewed it.", "scared")], 1.4),
 (6, 10.0, [(0.3, "N", "night2", "Night two."),
            (1.2, "L", "them", "It's them. The changed ones.", "hushed"),
            (0.5, "D", "alone", "The old man at eleven lives alone. I'll check on him."),
            (0.3, "L", "dont", "Dad, don't!", "scared")], 0.6),
 (7, 9.0, [(2.2, "D", "loose", "Just a loose bulb, bug.", "happy"),
           (2.4, "N", "didnt", "That night... Dad didn't whistle.")], 1.4),
 (8, 8.0, [(0.4, "N", "day3", "Day three. One house left."),
           (0.4, "L", "tape", "Tape. Spare bulbs. Flashlight."),
           (0.5, "D", "together", "We'll keep it on. Together.", "happy")], 0.8),
 (9, 10.0, [(0.4, "N", "midnight", "Midnight."),
            (4.8, "L", "waiting", "Why are they just... waiting?", "hushed")], 1.6),
 (10, 8.0, [(1.6, "D", "lightoff", "Light's off, bug.", "hushed"),
            (0.6, "D", "nothingwrong", "Nothing's wrong.", "hushed")], 3.0),   # click, black, the wrong whistle (make_audio)
 (11, 7.0, [(1.0, "L", "lovely2", "Lovely morning."),
            (1.2, "N", "yours", "Is YOUR porch light still on?")], 2.2),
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
