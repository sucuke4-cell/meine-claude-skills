"""fries2 "Now Milo Can't STOP Dancing" — Part 2 of fries1 (comedy, humor: strong — the user's choice; fries1 went viral).
Same town, same cast, same voices (VOICE LOCK). The user's original chorus is loaded from FRY_SONG (outside the repo — the song is
not ours and must never be committed). SONG lines take no TTS: they reserve time and get lyric captions; make_audio.py places the
audio (some muffled: hummed in class, buzzed by the drill, from an old radio). Plan: STORY.json (passes story_plan_check)."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SONG = os.environ.get("FRY_SONG", "/home/user/song-privat/papa_frita_hook.wav"); SONG_D = sf.info(SONG).duration
# lyric captions (word starts measured with faster-whisper on the chorus)
LYR = [(0.0, "VIERNES"), (0.38, "DE PAPA"), (0.78, "FRITA"), (1.4, "PAPAS"), (1.64, "FRITAS"), (2.12, "BIEN"), (2.22, "SALADITAS"),
       (3.84, "PAPAS"), (4.28, "FRITAS"), (4.84, "PAPAS"), (5.3, "FRITAS"), (5.72, "UNA"), (6.16, "DOS"), (6.4, "TRES!"), (6.66, "PAPAS FRITAS")]
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "M": ("am_puck", 1.0, ("rs", 1000, 1180), "en-us"),       # Milo, 11
       "R": ("bf_lily", 0.9, ("rs", 1060, 1000), "en-gb"),       # Grandma Rosa
       "B": ("af_nicole", 1.05, 1.0, "en-us"),                   # Mayor Bea
       "T": ("bf_emma", 0.92, 1.0, "en-gb"),                     # Ms. Pratt, the math teacher (deadpan)
       "D": ("am_michael", 1.0, 1.0, "en-us"),                   # Dr. Molar, the dentist
       "P": ("am_eric", 0.9, 1.0, "en-us")}                      # the wedding officiant
# (scene id, min length, lines, tail). Line = (gap, speaker, key, text[, emotion]); "SONG": text = seconds to reserve (None = whole chorus)
SCENES = [
 (1, 9.0, [(0.05, "N", "hook", "Ever since Milo danced ONCE... every time THIS song plays,", "excited"),
           (0.2, "N", "hook2", "...he can't STOP."),
           (0.15, "SONG", "song1", 4.6)], 0.5),
 (2, 8.0, [(0.2, "N", "ring", "A ringtone."), (0.1, "SONG", "s2a", 1.4),
           (0.15, "N", "truck", "An ice-cream truck."), (0.1, "SONG", "s2b", 1.4),
           (0.15, "N", "humming", "The baker, humming."), (0.1, "SONG", "s2c", 2.1),
           (0.3, "M", "why", "Why ME?!", "angry")], 0.6),
 (3, 9.0, [(0.2, "N", "test", "Math test. Total silence."),
           (1.3, "SONG", "song3", 4.2),
           (1.0, "T", "aplus", "...A plus for effort.")], 1.2),
 (4, 9.0, [(0.2, "N", "dentist", "Then it got WORSE. The dentist."),
           (0.2, "D", "wide", "Open wide!", "happy"),
           (0.3, "SONG", "song4", 4.6),
           (0.2, "M", "cantstop", "I CAN'T STOP!", "scared")], 0.8),
 (5, 12.0, [(0.2, "N", "wedding", "And then... the WORST place of all. The mayor's wedding."),
            (0.2, "N", "onejob", "Milo had ONE job."),
            (0.5, "P", "doyou", "Do you, Bea..."),
            (0.1, "SONG", "song5", None),
            (0.5, "B", "ido", "I DO... want those rings BACK!", "angry")], 0.9),
 (6, 9.0, [(0.2, "B", "ban", "The song is BANNED! No papas. No fritas. NOTHING!", "angry"),
           (0.4, "SONG", "song6", 2.3),
           (0.3, "N", "purpose", "But someone in Saltwick was playing it... on PURPOSE.")], 0.8),
 (7, 9.0, [(1.4, "R", "notbad", "Maybe it's not so bad, kid.", "hushed"),
           (1.8, "M", "fridge", "Grandma... why is your fridge humming?")], 1.0),
 (8, 10.0, [(0.5, "SONG", "song8", 2.4),
            (0.6, "M", "caught", "GRANDMA!", "angry"),
            (0.9, "R", "happy", "You just looked... SO happy. I loved it.", "hushed")], 1.0),
 (9, 5.0, [(1.6, "M", "more", "...One more time?")], 1.3),
 (10, 9.0, [(0.2, "SONG", "song10", None),
            (0.6, "N", "q", "Math test, dentist, or wedding... where would YOU dance?")], 2.4),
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
        if spk == "SONG":
            d = text or SONG_D
            vo[key] = {"file": None, "start": round(cur, 3), "dur": round(d, 3), "spk": "SONG", "scene": sid, "text": "♪", "full": SONG_D}
            for i, (lt, w) in enumerate(LYR):
                if lt >= d - 0.05: break
                le = LYR[i + 1][0] if i + 1 < len(LYR) else SONG_D - 0.05
                caps.append({"text": w, "start": round(cur + lt, 3), "end": round(cur + min(le, d), 3), "spk": "SONG"})
            cur += d; continue
        voice, speed, pitch, lang = SPK[spk]
        s, sr = k.create(text, voice=voice, speed=speed * ((narrator_emo(emo) if spk == 'N' else EMO[emo]['speed']) if emo else 1), lang=lang)
        a = np.where(np.abs(s) > 0.004)[0]; s = s[max(0, a[0] - 2400): a[-1] + 2400] if len(a) else s
        if isinstance(pitch, tuple): s = resample_poly(s, pitch[1], pitch[2])
        elif pitch != 1.0: s = np.interp(np.arange(0, len(s), pitch), np.arange(len(s)), s)
        if emo and spk != 'N': s = perform(s, sr, emo)
        if spk == "N": s = polish(s, sr)
        s = level(s, -19.0)
        f = f"audio/{key}.wav"; sf.write(f, s, sr); d = len(s) / sr
        vo[key] = {"file": f, "start": round(cur, 3), "dur": round(d, 3), "spk": spk, "scene": sid, "text": text}
        parts = text.replace("...", "… ").split(); tot = sum(len(p) + 2 for p in parts); c = cur
        for p in parts:
            pd = d * (len(p) + 2) / tot; caps.append({"text": p, "start": round(c, 3), "end": round(c + pd, 3), "spk": spk}); c += pd
        cur += d
    end = max(cur + tail, start + ml); scenes.append({"id": sid, "start": round(start, 3), "end": round(end, 3)}); t = end
json.dump({"scenes": scenes, "captions": caps, "vo": vo, "duration": round(t, 3)}, open("timeline.json", "w"), indent=1)
print("duration", round(t, 2), [(s["id"], round(s["end"] - s["start"], 1)) for s in scenes])
