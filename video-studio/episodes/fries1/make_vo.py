"""fries1 "In This Town, When the Fry Song Plays... EVERYONE Has to Dance" — comedy (humor: strong, the user's choice).
Own story on the "Viernes de papa frita" trend. The user supplied the original sound: only the 7.2 s chorus (no narrator) is used,
loaded from FRY_SONG (outside the repo — the song is not ours and must never be committed). SONG lines take no TTS: they reserve
their time on the timeline and get lyric captions; make_audio.py places the audio. Plan: STORY.json (comedy-story, passes the check).
Cast (new): Milo (11), Grandma Rosa, Mayor Bea. VOICE LOCK: one voice per character. Narrator am_adam 0.82 +6 st."""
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
       "M": ("am_puck", 1.0, ("rs", 1000, 1180), "en-us"),       # Milo, 11 (stubborn, deadpan)
       "R": ("bf_lily", 0.9, ("rs", 1060, 1000), "en-gb"),       # Grandma Rosa (warm, sly)
       "B": ("af_nicole", 1.05, 1.0, "en-us")}                   # Mayor Bea (big announcer energy)
# (scene id = STORY beat + 1, min length, lines, tail). Line = (gap, speaker, key, text[, emotion]); speaker "SONG": text = seconds to reserve (None = whole chorus)
SCENES = [
 (1, 10.0, [(0.05, "N", "hook", "In Saltwick, whenever THIS song plays...", "excited"),
            (0.1, "SONG", "song1", None),
            (0.2, "N", "everyone", "...everyone has to dance.", "excited"),
            (0.25, "N", "everyone2", "Everyone."),
            (0.35, "N", "except", "Except Milo.")], 0.9),
 (2, 7.0, [(0.2, "N", "rule", "The rule is simple. You dance until the very last word."),
           (0.3, "M", "dont", "I don't dance. Not since... the cake."),
           (0.9, "N", "cake", "We don't talk about the cake.")], 0.6),
 (3, 9.0, [(0.2, "N", "friday", "Friday. Three o'clock. Grandma's kitchen."),
           (0.5, "SONG", "song2", 4.6),
           (0.3, "M", "safe", "Safe.", "whisper")], 2.2),
 (4, 9.0, [(0.2, "N", "statue", "Next Friday, Milo became a statue."),
           (0.2, "SONG", "song3", None),
           (0.2, "M", "dare", "Don't. You. Dare.", "angry"),
           (0.4, "N", "pigeon", "Technically... the pigeon danced.")], 0.9),
 (5, 9.0, [(0.2, "N", "carpet", "Then he rolled himself into a carpet."),
           (0.3, "B", "floor", "Ooh! A dance floor!", "excited"),
           (0.2, "SONG", "song4", 5.2)], 0.6),
 (6, 9.0, [(0.2, "N", "kept", "But the song kept coming back. Every Friday. Then every day. Then every HOUR."),
           (0.4, "B", "stops", "The song only stops when EVERYONE in Saltwick has danced. Once."),
           (1.9, "M", "hi", "...Hi.")], 1.0),
 (7, 6.0, [(1.0, "R", "once", "Just once, kid. For me.", "hushed"),
           (0.9, "M", "onedance", "...One dance.")], 0.8),
 (8, 10.0, [(0.3, "SONG", "song5", None),
            (1.5, "N", "stopped", "And the song... stopped.")], 1.4),
 (9, 7.0, [(0.2, "SONG", "song6", 2.25),
           (0.3, "N", "who", "Wait. Who ELSE never danced?"),
           (1.5, "R", "coming", "Okay, okay! I'm coming!", "excited"),
           (0.2, "M", "grandma", "GRANDMA?!", "scared")], 0.4),
 (10, 9.0, [(0.3, "SONG", "song7", None),
            (0.6, "N", "q", "Would you dance... or hide in the fridge?")], 2.4),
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
