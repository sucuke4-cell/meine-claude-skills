"""tome1 "The Book That Chose Nobody" — original fantasy comedy INSPIRED by the anime Black Clover (spellbooks, being chosen, the underdog) —
no clovers, no names, no anti-magic sword, no squads from it. humor: strong (user 2026-12-02), human-speak allowed.
World Ashvale: the Tower of Pages, the town square under it, the tower stairs at night, the guild hall. Cast: Kit (15, lamp-maker's orphan),
Rowan (best friend + rival, golden book with seven seals), Archivist Vell, a thief, Captain Brask of the Lantern Guild, the hungry book.
Narrator am_adam 0.82 +6 st (fixed)."""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "K": ("am_echo", 1.04, ("rs", 1000, 1120), "en-us"),      # Kit, 15
       "R": ("am_liam", 1.0, ("rs", 1000, 1060), "en-us"),       # Rowan, 15
       "V": ("bm_fable", 0.95, ("rs", 1080, 1000), "en-gb"),     # Archivist Vell (old)
       "T": ("am_onyx", 0.95, ("rs", 1060, 1000), "en-us"),      # the thief
       "B": ("am_fenrir", 0.94, ("rs", 1080, 1000), "en-us")}    # Captain Brask
TWIN = None
SCENES = [
 (1, 0, [(0.05,"N","hook","In Ashvale, on your fifteenth birthday, a spellbook flies down from the tower and chooses you.")],0.3),
 (2, 0, [(0.1,"N","books","Fire. Storm. Thorns. Two hundred kids. Two hundred books."),
         (0.3,"N","nothing","Kit got… nothing."),
         (0.4,"K","traffic","Maybe it's stuck in traffic.")],0.6),
 (3, 0, [(0.1,"N","golden","His best friend Rowan got a golden book with seven seals. The first in three hundred years."),
         (0.3,"R","sorry","Kit… I'm sorry."),
         (0.2,"K","late","Don't be. Mine is just… fashionably late.")],0.8),
 (4, 0, [(0.1,"N","night","That night, a thief came for Rowan's golden book."),
         (0.2,"T","handover","Hand it over, kid.")],0.3),
 (5, 0, [(0.1,"K","broom","Hey! Put that down! I have… a broom!","shout"),
         (0.4,"T","broomq","…A broom?")],0.6),
 (6, 0, [(0.1,"N","shelf","Then something crawled out of the lowest shelf. A book with no title. And it bit him."),
         (0.3,"K","bite","Ow! Did a book just bite me?!")],0.6),
 (7, 0, [(0.1,"N","fire","The thief threw fire. It hit Kit's book. And the book… ate it."),
         (0.9,"T","notwork","That's not how books work!","angry"),
         (0.2,"K","isnow","Apparently it is now.")],0.8),
 (8, 0, [(0.1,"N","ran","The book ate two more spells. Then it burped. The thief ran."),
         (0.3,"R","eats","Kit… your book eats magic."),
         (0.2,"K","appetite","My book has an appetite.")],0.8),
 (9, 0, [(0.1,"N","exam","Exam day. Every guild said no."),
         (0.2,"V","no","No."),
         (0.15,"V","no2","No."),
         (0.15,"V","notever","Absolutely not. It bit the judges.")],0.6),
 (10, 0, [(0.1,"B","brask","A book that eats spells? We could use a book with an appetite."),
          (0.2,"B","welcome","Welcome to the Lantern Guild, kid.")],0.6),
 (11, 0, [(0.1,"R","archmage","First one to become Archmage?"),
          (0.2,"K","deal","Deal.")],0.6),
 (12, 0, [(0.1,"N","word","That night, Kit's book wrote its very first word. His name."),
          (0.6,"N","hungry","And then a second word. Hungry.")],1.0),
 (13, 0, [(0.3,"N","question","What would YOUR spellbook be?")],1.8),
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
