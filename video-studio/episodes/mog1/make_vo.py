"""mog1 "In Chiselton, Every Argument Is Settled With a Mog Battle…" — original comedy story from the viral TikTok mogging /
mog-battle trend (Dec 2026). humor: strong (user 2026-12-01: "richtig lustig"; human-speak allowed). Everything about mogging:
mog battles, height mog, frame mog, jawline / side profile, hunter eyes, mewing, shoe lifts, looksmaxxing, aura points,
aura farming, "mirin", "it's over / we're so back", cat mogs owner. No real people, no harmful looksmaxxing tips.
Town Chiselton (new), cast: Wes (14), Thorne (16, champion), Nana Dot (78), announcer Greg, Wes's cat Biscuit.
Narrator am_adam 0.82 +6 st (fixed, no effects)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "W": ("am_liam", 1.02, ("rs", 1000, 1160), "en-us"),       # Wes, 14 (eager, a bit squeaky)
       "T": ("am_michael", 0.88, ("rs", 1100, 1000), "en-us"),    # Thorne (deep, slow, way too calm)
       "D": ("bf_emma", 0.92, ("rs", 1060, 1000), "en-gb"),       # Nana Dot, 78 (dry, unbothered)
       "G": ("am_eric", 1.1, ("rs", 1000, 1040), "en-us")}        # announcer Greg (hyped)
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In Chiselton, every argument is settled with a mog battle.")],0.9),
 (2, 0, [(0.1,"N","pizza","Last slice of pizza? Mog battle. Parking spot? Mog battle."),
         (0.25,"N","mayor","The mayor won the election with his side profile.")],0.5),
 (3, 0, [(0.15,"N","wes","Then there's Wes. Wes has never won a mog battle."),
         (0.2,"N","lost","He lost to a door. He lost to a toddler."),
         (0.3,"N","cat","He lost to his own cat.")],1.2),
 (4, 0, [(0.1,"G","mogoff","The annual Mog-Off is back! Winner gets one million aura points!","excited"),
         (0.2,"N","thorne","The champion: Thorne. His jawline has its own zip code."),
         (0.2,"T","next","Who's next?")],0.6),
 (5, 0, [(0.1,"N","looks","So Wes started looksmaxxing. Step one: mewing."),
         (0.2,"W","mew","Tongue on the roof of the mouth. Mm-hmm. Mm-mm-hmm.")],0.9),
 (6, 0, [(0.1,"N","hunter","Step two: hunter eyes."),
         (0.3,"D","glasses","Sweetie, do you need glasses?"),
         (0.15,"W","have","I HAVE glasses!","shout")],0.6),
 (7, 0, [(0.1,"N","lifts","Step three: shoe lifts. Seven of them. Stacked."),
         (0.2,"N","neck","He practiced his side profile until his neck got stuck.")],0.4),
 (8, 0, [(0.1,"W","over","It's over. I'm cooked."),
         (0.3,"D","wrong","It's not over. You're just doing it wrong.")],0.7),
 (9, 0, [(0.1,"G","height","Round one: height mog!","excited"),
         (0.2,"N","fell","Wes stood on all seven lifts. Then he fell off all seven lifts.")],0.8),
 (10, 0, [(0.1,"G","frame","Round two: frame mog!","excited"),
          (0.2,"N","pillows","Wes stuffed four pillows in his hoodie. The pillows did not survive.")],0.7),
 (11, 0, [(0.1,"G","jaw","Round three: jawline!","excited"),
          (0.2,"N","ribbon","Thorne turned his head. His jaw cut the ribbon.")],0.9),
 (12, 0, [(0.1,"G","finalround","Final round! Wes versus Thorne!","excited"),
          (0.2,"N","stared","They stared. The music got louder. Somebody in the back fainted.")],0.8),
 (13, 0, [(0.1,"D","excuse","Excuse me, boys."),
          (0.3,"N","nana","Nana Dot. Seventy-eight years old. Sunglasses from nineteen seventy-four."),
          (0.2,"G","double","Double mog!","shout"),
          (0.3,"D","invented","I invented this, sweetie.")],1.0),
 (14, 0, [(0.1,"N","laughed","And Wes laughed. Not a pose. A real laugh."),
          (0.3,"T","farming","Wait. Is he… aura farming?"),
          (0.25,"G","infinite","Aura level: infinite!","shout")],0.6),
 (15, 0, [(0.1,"N","fun","Turns out you can't mog someone who's having more fun than you.")],0.6),
 (16, 0, [(0.1,"N","biscuit","Then Biscuit walked in."),
          (1.2,"D","fair","Okay. That's fair.")],1.0),
 (17, 0, [(0.3,"N","question","Who mogs everyone in YOUR family?")],1.8),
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
        a = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, a[0] - 600): a[-1] + 2400] if len(a) else s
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
