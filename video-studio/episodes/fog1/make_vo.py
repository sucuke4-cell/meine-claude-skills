"""fog1 "Every Night, The Fog Takes One House" - voices. make_vo.py <voices dir>   (whole film)
N = usual narrator, A = Nora (11), F = Teddy (6), M = Mom, B = postman. One voice per person, never changed."""
import json, sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from kokoro_onnx import Kokoro
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from voice_fx import level
V = sys.argv[1]; os.makedirs('audio', exist_ok=True); k = Kokoro(f"{V}/kokoro.onnx", f"{V}/voices.bin")
SPK = {"N": ("am_adam", .82, 1.414), "A": ("af_heart", .95, 1.10), "F": ("af_sky", .90, 1.24), "M": ("af_sarah", .92, 1.0), "B": ("am_michael", .94, 1.12)}   # voice, speed, pitch
# (scene, min length, lines (gap, speaker, key, text[, speed factor]), tail)
FILM = [
 ("hook", 7.0, [(.9, "N", "hook", "Every night, the fog takes one house.", .92), (.45, "N", "morning", "And by morning, nobody remembers who lived there.", .92)], .7),
 ("post", 8.0, [(3.2, "B", "mistake", "Huh. Must be a mistake."), (.6, "N", "noname", "No name. No house.", .92)], 1.0),
 ("cans", 8.6, [(1.5, "F", "gn1", "Goodnight, Nora!"), (.45, "A", "gn2", "Goodnight, Teddy."), (.5, "F", "bear", "Me or the bear?"), (.55, "A", "both", "Both Teddys.")], 1.5),
 ("take", 5.6, [], 0),
 ("beds", 7.0, [(2.0, "A", "why", "Mom? Why do I have two beds?"), (.8, "M", "always", "You always had two.")], 1.4),
 ("ladder", 3.4, [], 0),
 ("voice", 8.4, [(2.5, "F", "far", "Goodnight... Nora?", .86), (.9, "A", "whoa", "Who's there?")], 3.7),
 ("street", 8.4, [(2.3, "N", "never", "They were never gone.", .92), (.5, "N", "forgot", "They were only... forgotten.", .88)], 1.0),
 ("name", 10.0, [(1.0, "F", "came", "You came!"), (.7, "A", "who", "I'm sorry... who are you?", .94), (1.2, "F", "say", "Say my name. Then I can go home.", .92)], .7),
 ("dawn", 4.6, [(.5, "N", "sun", "But when the sun comes up, the forgotten are gone for good.", .96)], .5),
 ("wrong", 14.0, [(.35, "A", "ben", "Ben?"), (.75, "A", "max", "Max?"), (.75, "A", "leo", "Leo?"), (1.4, "A", "old", "All I have... is this old teddy.", .92), (1.5, "F", "orbear", "Me... or the bear?", .88), (2.3, "A", "teddy", "Teddy.", .85), (.55, "A", "teddy2", "Teddy!")], 2.4),
 ("book", 15.0, [(2.1, "F", "wrote", "I wrote them all down. So nobody gets lost."), (.7, "F", "abel", "Mrs. Abel!"), (1.0, "F", "rossi", "The Rossi twins!"), (1.0, "F", "finch", "Old Mr. Finch!")], 3.6),
 ("mom", 3.6, [(.7, "M", "mteddy", "Teddy!")], 1.9),
 ("end", 11.0, [(3.0, "F", "gn3", "Goodnight, Nora."), (.4, "A", "gn4", "Goodnight, Teddy. Both of you."), (1.4, "N", "ask", "Whose name would you never forget?", .92)], 1.5)]
def polish(s, sr):
    s = sosfilt(butter(2, 90, 'high', fs=sr, output='sos'), s); s = s + .5 * sosfilt(butter(2, [2500, 6000], 'band', fs=sr, output='sos'), s); e = np.abs(s); return s * np.where(e > .25, .25 / np.maximum(e, 1e-6), 1.) ** .4
def say(text, spk, f=1.):
    v, sp, p = SPK[spk]; s, sr = k.create(text, voice=v, speed=sp * f, lang='en-us'); a = np.where(np.abs(s) > .004)[0]; s = s[max(0, a[0] - 1400): a[-1] + 2000]; return level(polish(resample_poly(s, 1000, int(1000 * p)), sr), -19.), sr
t = 0.; scenes, vo, caps = [], {}, []
for sid, ml, segs, tail in FILM:
    st = cur = t
    for gap, spk, key, text, *f in segs:
        cur += gap; s, sr = say(text, spk, *f); sf.write(f'audio/{key}.wav', s, sr); d = len(s) / sr; vo[key] = dict(file=f'audio/{key}.wav', start=round(cur, 3), dur=round(d, 3), spk=spk, scene=sid, text=text); W = text.split(); tot = sum(len(w) + 2 for w in W); c = cur
        for w in W: e = c + d * (len(w) + 2) / tot; caps.append(dict(text=w, start=round(c, 3), end=round(e, 3), spk=spk)); c = e
        cur += d
    t = max(cur + tail, st + ml); scenes.append(dict(id=sid, start=round(st, 3), end=round(t, 3)))
json.dump(dict(scenes=scenes, vo=vo, captions=caps, duration=round(t, 3)), open('timeline.json', 'w'), indent=1); print(round(t, 2), {k: (v['start'], v['dur']) for k, v in vo.items()}, [(s['id'], s['start'], s['end']) for s in scenes])
