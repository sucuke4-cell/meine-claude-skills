"""fries3 "The Mayor Who Banned the Song... Secretly Dances to It" (comedy, humor: strong — the user's choice; fries1+2 went viral).
Same town Saltwick, same cast and voices (VOICE LOCK). The user's original chorus is loaded from FRY_SONG (outside the repo — the song is
not ours and must never be committed). SONG lines take no TTS: they reserve time and get lyric captions; make_audio.py places the audio.
Plan: STORY.json (passes story_plan_check)."""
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
       "C": ("am_michael", 1.0, 1.0, "en-us")}                   # the baker, in the crowd
# (scene id, min length, lines, tail). Line = (gap, speaker, key, text[, emotion]); "SONG": text = seconds to reserve (None = whole chorus)
SCENES = [
 (1, 8.0, [(0.05, "N", "hook", "In Saltwick, you can NEVER dance to this song.", "excited"),
           (0.15, "SONG", "song1", 3.8),
           (0.2, "N", "hook2", "So who is dancing to it... at 3 AM?")], 0.6),
 (2, 8.0, [(0.2, "B", "ban", "Dancing is NOT allowed. Not even a little.", "angry"),
           (0.3, "SONG", "s2", 1.6),
           (0.3, "B", "fine", "That's a FINE.", "angry"),
           (0.3, "N", "hates", "Mayor Bea HATES this song.")], 0.5),
 (3, 9.0, [(0.2, "N", "trash", "But that night, Milo took out the trash."),
           (0.2, "SONG", "song3", 4.0),
           (0.5, "M", "mayor", "...Mayor Bea?", "scared"),
           (0.7, "B", "nothing", "...You saw NOTHING.", "hushed")], 1.0),
 (4, 7.0, [(0.2, "N", "next", "The next day..."),
           (0.2, "B", "free", "Free fries. FOREVER.", "happy"),
           (0.8, "M", "think", "...I'll think about it.")], 1.0),
 (5, 8.0, [(0.2, "N", "everywhere", "Then it got WORSE. The song was EVERYWHERE."),
           (0.2, "SONG", "s5", 3.4),
           (0.5, "M", "stand", "...Is the fry stand dancing?")], 0.9),
 (6, 10.0, [(0.2, "N", "worst", "And then... the WORST place of all. Her big speech."),
            (0.2, "B", "speech", "Citizens of Saltwick! Rules are RULES!", "angry"),
            (0.2, "SONG", "song6", 3.6),
            (0.3, "C", "isthat", "...Mayor Bea?"),
            (0.4, "B", "who", "Who? Never heard of her.")], 1.1),
 (7, 12.0, [(1.2, "B", "when", "When I was your age, I danced at the school fair.", "hushed"),
            (1.6, "B", "laughed", "Everyone laughed. So I made sure... nobody would ever laugh again.", "sad")], 1.2),
 (8, 9.0, [(0.6, "M", "good", "They didn't laugh at you. You were just... too GOOD for them.", "hushed"),
           (0.6, "R", "radio", "And I still have THIS.", "happy")], 0.8),
 (9, 11.0, [(0.2, "N", "battle", "Fry Friday. One dance battle."),
            (0.2, "SONG", "song9", None),
            (0.2, "N", "lost", "Milo LOST. Badly.")], 1.0),
 (10, 8.0, [(0.8, "B", "back", "Fry Friday is BACK!", "excited"),
            (0.1, "SONG", "song10", None),
            (0.4, "N", "q", "Who is the secret dancer in YOUR family?")], 2.4),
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
