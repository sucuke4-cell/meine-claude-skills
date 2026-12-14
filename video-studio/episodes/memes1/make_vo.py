"""memes1 "In Lolbury, Everyone Is a Meme... Except Benny" (comedy, humor: strong — user's choice 2026-12-14).
New town Lolbury, new cast. NARRATOR ONLY (user: "the main character doesn't talk"); meme catchphrases are on-screen stickers.
Memes = well-known meme FORMATS played by our own characters (no real people, no other creators' characters).
The user's original "Viernes de papa frita" chorus is loaded from FRY_SONG (outside the repo, never committed).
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
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us")}   # narrator v2 = Benny telling his own story (user: the narrator is his voice)
# ORIGINAL meme sounds (user 2026-12-14: "die originalen Sounds") — kept outside the repo like the song (not ours): MEME_SOUNDS folder.
MS = os.environ.get("MEME_SOUNDS", "/home/user/meme-sounds-privat")
# key: (file, offset s, dur s, captions [(t, word)])
CLIPS = {"fine": ("this-is-fine-everythings-fine", 0.0, 3.2, [(0.0, "THIS"), (0.3, "IS"), (0.4, "FINE."), (1.4, "EVERYTHING"), (1.9, "IS"), (2.3, "FINE.")]),
         "stonks": ("stonks_jlBhTbJ", 0.0, 1.07, [(0.0, "STONKS")]),
         "icecream": ("pinkydoll-icecream", 0.55, 1.6, [(0.15, "ICE"), (0.75, "CREAM"), (1.05, "SO"), (1.15, "GOOD!")]),
         "sigma": ("sigma-walk_GMWAnXD", 0.0, 3.0, []),
         "sideeye": ("bombastic-side-eye", 0.0, 2.15, [(0.0, "BOMBASTIC"), (1.2, "SIDE"), (1.6, "EYE")]),
         "mewing": ("bye-bye-im-mewing", 3.7, 2.9, [(0.2, "BYE"), (1.6, "BYE!")]),
         "error": ("computer-error-windows", 0.1, 1.3, [])}
# (scene id, min length, lines, tail). Line = (gap, speaker, key, text[, emotion]); "SONG": text = seconds (None = whole chorus); "CLIP": text = CLIPS key
SCENES = [
 (1, 7.0, [(0.05, "N", "hook", "In Lolbury, EVERYONE is a meme.", "excited"),
           (0.7, "N", "hook2", "Everyone... except me."),
           (0.5, "N", "parade", "And on Friday, only memes can join the Meme Parade.")], 0.6),
 (2, 10.0, [(0.3, "N", "bday", "Your meme appears on your thirteenth birthday. I turned thirteen last week."),
            (0.6, "CLIP", "err2", "error"),
            (0.2, "N", "nothing", "Nothing."),
            (0.6, "N", "default", "Now everyone calls me... Default.")], 0.8),
 (3, 18.0, [(0.3, "N", "study", "So I studied the best memes in town."),
            (0.35, "N", "fred", "Fred's cafe has been on fire for six years."),
            (0.15, "CLIP", "c_fine", "fine"),
            (0.35, "N", "gains", "Mister Gains only goes one way."),
            (0.1, "CLIP", "c_stonks", "stonks"),
            (0.35, "N", "nina", "Nina streams all day."),
            (0.1, "CLIP", "c_ice", "icecream"),
            (0.35, "N", "rex", "Rex only walks in slow motion."),
            (0.1, "CLIP", "c_sigma", "sigma"),
            (0.2, "N", "mae", "Granny Mae judges everybody."),
            (0.1, "CLIP", "c_side", "sideeye"),
            (0.35, "N", "kai", "Kai hasn't opened his mouth since twenty twenty-four."),
            (0.1, "CLIP", "c_mew", "mewing"),
            (0.35, "N", "zed", "And when little Zed thinks... his brain GLOWS.")], 1.0),
 (4, 9.0, [(0.3, "N", "day1", "Day one. I tried... this is fine."),
           (3.0, "N", "notfine", "It was NOT fine.")], 0.9),
 (5, 8.0, [(0.3, "N", "day2", "Day two."),
           (0.15, "CLIP", "c_stonks2", "stonks"),
           (1.7, "N", "down", "My arrow went... down.")], 0.9),
 (6, 10.0, [(0.3, "N", "day3", "Day three. The sigma walk."),
            (0.1, "CLIP", "c_sigma2", "sigma"),
            (0.9, "CLIP", "c_side2", "sideeye"),
            (0.3, "N", "saw", "Granny Mae saw EVERYTHING.")], 0.9),
 (7, 12.0, [(0.4, "N", "friday", "On Friday, every meme in Lolbury marched in the parade."),
            (0.6, "N", "alone", "I sat alone at the fry truck. No meme. No costume.", "sad"),
            (1.6, "N", "lena", "Then Lena gave me free fries... and turned on her radio.")], 0.3),
 (8, 10.0, [(0.2, "SONG", "song8", None),
            (0.3, "N", "loaded", "And this time... MY meme finally loaded.", "excited")], 0.6),
 (9, 12.0, [(0.3, "N", "stop", "The whole town stopped being their meme... to be MINE.", "excited"),
            (0.2, "SONG", "song9", None),
            (0.3, "N", "still", "Even Fred danced. His cafe is still on fire.")], 0.9),
 (10, 6.0, [(0.3, "N", "q", "If YOU were a meme... which one would you be?")], 2.6),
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
        if spk == "CLIP":
            fn, off, d, words = CLIPS[text]
            vo[key] = {"file": None, "start": round(cur, 3), "dur": round(d, 3), "spk": "CLIP", "scene": sid, "text": text, "clip": [f"{MS}/{fn}.mp3", off]}
            for i, (lt, w) in enumerate(words):
                le = words[i + 1][0] if i + 1 < len(words) else d
                caps.append({"text": w, "start": round(cur + lt, 3), "end": round(cur + le, 3), "spk": "SONG"})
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
