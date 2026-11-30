"""41 Aboard — the WHOLE story in one video (~2:20). Original story + cast.
Narrator am_adam +6 st. Tamsin (15) af_sky up; Uncle Odell bm_george."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "T": ("af_sky", 1.0, ("rs", 1000, 1120), "en-us"),        # Tamsin, 15
       "O": ("bm_george", 0.9, ("rs", 1100, 1000), "en-gb"),     # Uncle Odell, the captain
       "X": ("am_onyx", 0.85, ("rs", 1000, 920), "en-us")}       # the Yellow Coats, two voices at once (see TWIN below)
TWIN = ("bm_lewis", 0.85, ("rs", 1000, 960), "en-gb")
SCENES = [
 (1, 0, [(0.05,"N","hook","Forty seats. But tonight... forty-one passengers.","mysterious")],0.15),
 (2, 3.2, [(0.1,"N","count","Tamsin counted every one of them aboard. Forty.")],0.1),
 (3, 0, [(0.1,"N","ramp","The ramp went up... and her counter clicked. By itself.","mysterious"),
         (0.25,"T","what","Forty-one?","scared")],0.25),
 (4, 0, [(0.2,"O","radio","Tamsin. Did you say the number out loud?","whisper"),
         (0.2,"T","yes","Yes... why?","scared"),
         (0.2,"O","knows","Then it knows you counted. Find it before we dock.","whisper")],0.2),
 (5, 0, [(0.15,"N","cabin","She checked the cabin, seat by seat."),
         (0.2,"N","glass","But in the dark window... seat twenty-two was empty.","mysterious"),
         (0.25,"T","where","Where is she?","whisper")],0.2),
 (6, 0, [(0.15,"N","gone","When she turned around, the mother was gone. Only her scarf was left.","sad"),
         (0.2,"T","forty","Forty... but she's gone.","scared")],0.25),
 (7, 0, [(0.15,"N","coats","On the back deck stood two men in yellow coats."),
         (0.15,"N","same","Same coat. Same face. Same smile.","mysterious")],0.2),
 (8, 0, [(0.15,"N","dog","Biscuit, the ship's dog, growled at one of them... then at the other."),
         (0.25,"T","which","Which one of you is it?","angry"),
         (0.3,"X","again","Count again.","whisper")],0.3),
 (9, 0, [(0.15,"N","wave","Suddenly, a wave crashed over the rail."),
         (0.15,"N","step","One man stepped back from the water. The other didn't even blink.","mysterious"),
         (0.25,"T","sea","It can't touch the sea.","whisper")],0.2),
 (10, 0, [(0.15,"N","bucket","Tamsin grabbed the bucket of sea water."),
          (0.15,"T","sorry","Sorry if I'm wrong!","shout")],0.6),
 (11, 0, [(0.2,"N","fog","The man turned to fog. The counter clicked down... then up again. Forty.")],0.2),
 (12, 0, [(0.15,"N","back","In seat twenty-two, the mother was back, holding her sleeping girl."),
          (0.25,"O","found","You found it, kid.","happy"),
          (0.2,"T","home","Forty. Everyone's home.","happy")],0.3),
 (13, 0, [(0.15,"N","dock","But as they docked, Tamsin passed the dark window..."),
          (0.2,"N","reflect","and her reflection wasn't there.","mysterious")],0.3),
 (14, 0, [(0.4,"N","question","So who do YOU think came home?")],1.8),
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
        if spk == "X":   # two identical men speak together: second voice, slightly offset, summed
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
