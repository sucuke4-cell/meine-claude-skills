"""scam1 "This Scammer Called the Wrong Grandma…" — original comedy about tech-support scam calls (Dec 2026). humor: strong, human-speak allowed.
Office "Steve's Tech Support Pvt. Ltd." in Kolkata + Grandma Mabel's cottage in England. Cast: Raju ("Steve number fourteen"), boss Mr. Bhalla,
Raju's mum, a chai seller, Mabel (81), Captain the parrot. Jokes hit the SCAM (fake Microsoft, gift cards, "do not hang up", refund trick),
the scammer loses, real tip at the end (FTC: no real company asks for gift cards).
VOICE "Stark 1" (user choice 2026-12-01): Kokoro Hindi voices speak English en-gb phonemes with Indian sound swaps (indian() below), is_phonemes.
Narrator am_adam 0.82 +6 st (fixed, no effects)."""
import json, sys, re
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import EMO, perform, level, narrator_emo
V = sys.argv[1]
k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
def indian(p):   # "Stark 1": en-gb phonemes → Indian-English sounds (retroflex t/d, tapped r, v/w → ʋ, monophthong o/e, dental th)
    for a, b in [('əʊ', 'oː'), ('eɪ', 'eː'), ('ɒ', 'ɔ'), ('ʌ', 'a'), ('ɐ', 'eː'), ('ð', 'd'), ('θ', 'tʰ'), ('ɹ', 'ɾ'), ('w', 'ʋ'), ('v', 'ʋ'), ('æ', 'ɛ')]: p = p.replace(a, b)
    return re.sub(r'd(?!ʰ)', 'ɖ', re.sub(r't(?!ʰ)', 'ʈ', p))
IND = {"R", "B", "U", "C"}
SPK = {"N": ("am_adam", 0.82, ("rs", 1000, 1414), "en-us"),
       "R": ("hm_omega", 1.05, 1.0, "en-gb"),                   # Raju "Steve" (Stark 1)
       "B": ("hm_psi", 0.95, ("rs", 1080, 1000), "en-gb"),      # boss Mr. Bhalla (deeper, slower)
       "U": ("hf_alpha", 1.08, 1.0, "en-gb"),                   # Raju's mum
       "C": ("hm_psi", 1.1, ("rs", 1000, 1060), "en-gb"),       # chai seller
       "M": ("bf_lily", 0.92, ("rs", 1060, 1000), "en-gb"),     # Grandma Mabel, 81 (British, sweet, unbothered)
       "P": ("af_sky", 1.15, ("rs", 1000, 1300), "en-us")}      # Captain the parrot
TWIN = None
SCENES = [
 (1, 0, [(0.05,"R","hello","Hello madam, this is Steve from Microsoft."),
         (0.2,"M","finally","Steve! Finally! Nobody calls me anymore.")],0.4),
 (2, 0, [(0.1,"N","office","In this office, everybody is called Steve. Raju is Steve number fourteen.")],0.4),
 (3, 0, [(0.1,"R","virus","Madam, your computer is having very big virus."),
         (0.25,"M","toaster","I don't have a computer, dear. I have a toaster.")],1.0),
 (4, 0, [(0.1,"R","sir","Sir. She has a toaster."),
         (0.2,"B","hack","Then hack the toaster!","angry")],0.6),
 (5, 0, [(0.1,"R","viewer","Open the black box and type: event viewer. You see all the red errors?"),
         (0.3,"M","recipe","It says: scones. Two eggs. A pinch of salt."),
         (0.5,"R","isrecipe","Madam. That is a recipe.")],0.6),
 (6, 0, [(0.1,"R","cards","Go to the shop. Buy five hundred dollars Google Play cards. And do not hang up the phone."),
         (0.2,"M","back","Of course, dear. Let me just read the back first."),
         (0.2,"N","read","She read the back. All of it. Forty-seven minutes.")],0.5),
 (7, 0, [(0.1,"R","code","Now read me the code."),
         (0.2,"P","cracker","Seven! Three! Cracker! Seven!"),
         (0.3,"R","whycracker","Madam, why is the code saying cracker?")],0.6),
 (8, 0, [(0.1,"M","photo","I'll send you a photo, dear."),
         (0.4,"N","bday","It was her birthday card.")],1.0),
 (9, 0, [(0.1,"R","refund","Okay. New plan. We sent you two hundred dollars refund."),
         (0.4,"R","twenty","Twenty thousand?!","shout"),
         (0.3,"M","refundyou","Oh no, dear. Now I must refund YOU.")],0.8),
 (10, 0, [(0.1,"N","hour2","Hour two."),
          (0.1,"C","chai","Chai! Chai!"),
          (0.3,"M","cheers","Cheers, Steve."),
          (0.5,"R","cheers2","…Cheers.")],0.6),
 (11, 0, [(0.1,"N","hour3","Hour three. His mum called."),
          (0.15,"U","beta","Beta, three hours on the phone with an old lady? Is she paying you?"),
          (0.15,"R","nomummy","No, Mummy."),
          (0.15,"U","marry","Then marry her! And are you eating?")],0.6),
 (12, 0, [(0.1,"N","hour4","Hour four."),
          (0.1,"B","givephone","Give me that phone!","angry"),
          (0.3,"M","manager","Is this your manager? Young man. Sit. Down."),
          (0.5,"N","satdown","He sat down. Somebody even paused the cricket.")],0.8),
 (13, 0, [(0.1,"N","end","At the end of the call, Raju bought HER a gift card. For her grandson's birthday."),
          (0.3,"M","goodboy","You're a good boy, Steve."),
          (0.3,"R","raju","My name is Raju.")],1.0),
 (14, 0, [(0.1,"N","quit","Raju quit the next day. Now he runs a real help line. For grandmas.")],2.2),
 (15, 0, [(0.2,"N","tip","Real companies never ask for gift cards. Just hang up."),
          (0.4,"N","question","What would YOU say to Steve?")],1.8),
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
        sp = speed * ((narrator_emo(emo) if spk == 'N' else EMO[emo]['speed']) if emo else 1)
        if spk in IND: s, sr = k.create(indian(k.tokenizer.phonemize(text.replace("…", "..."), lang)), voice=voice, speed=sp, is_phonemes=True)
        else: s, sr = k.create(text, voice=voice, speed=sp, lang=lang)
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
