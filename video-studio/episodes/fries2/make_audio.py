"""fries2 soundtrack. The user's ORIGINAL chorus (FRY_SONG, outside the repo) plays at every dance beat as a foreground layer, each time
through a different "source": the phone ringtone, the ice-cream truck, the baker's hum, a kid humming in the test, the dentist's drill,
the wedding (full), far away at night, Grandma's old radio in the fridge, and the finale (full). Comedy bed (Pixabay) only in talk parts.
SFX = earshot (gen_sfx.sh). Beds only with a visible source. All shot/story times → story_times.json (scene.js reads them)."""
import json, sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from foley import SR, variant, music_track
from mixdown import finish_mix, ambience_check
TL = json.load(open("timeline.json")); VO = TL["vo"]; SC = {s["id"]: s for s in TL["scenes"]}
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]; s = lambda i: SC[i]["start"]; e = lambda i: SC[i]["end"]
# ---------------- story + shot times ----------------
ST = {}
ST["JUMP1"] = vs("song1") + 0.1
ST["RING2"] = vs("s2a") - 0.3; ST["TRUCK2"] = vs("s2b"); ST["HUM2"] = vs("s2c"); ST["WOBBLE2"] = vs("s2c") + 0.7
ST["HUM3"] = vs("song3"); ST["PAPERS3"] = vs("song3") + 0.8
ST["DRILL4"] = vs("song4") - 0.3; ST["ESC4"] = vs("song4") + 1.3; ST["CHASE4"] = vs("song4") + 2.7
ST["RINGS5"] = vs("song5") + 2.6; ST["PLOP5"] = vs("song5") + 3.9
ST["SIGN6"] = vs("ban") + 0.2; ST["NIGHT6"] = vs("song6") - 0.35
ST["HUMR7"] = s(7) + 0.1; ST["FHUM7"] = vs("fridge") - 1.7
ST["OPEN8"] = vs("song8") - 0.2
ST["PLAY9"] = ve("more") + 0.7
ST["TRES10"] = vs("song10") + 6.4
json.dump(ST, open("story_times.json", "w"), indent=1)

def load(name, d=None):
    x, sr = sf.read(f"sfx/{name}.wav"); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1
    if d: x = np.tile(x, int(np.ceil(d * SR / len(x))))[:int(d * SR)]
    return x
mix = np.zeros(n); fg = np.zeros(n)
def add(sig, at, g=1.0, buf=None):
    buf = mix if buf is None else buf; i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: buf[i:j] += sig[: j - i] * g
def region(a, b, fade=0.05):
    m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1
    k = max(1, int(fade * SR)); return np.convolve(m, np.ones(k) / k, 'same')
def pitch(x, k): return np.interp(np.arange(0, len(x), k), np.arange(len(x)), x)
# ---------------- the song (foreground, through different sources) ----------------
song, ssr = sf.read(os.environ.get("FRY_SONG", "/home/user/song-privat/papa_frita_hook.wav")); song = song.mean(axis=1) if song.ndim > 1 else song
if ssr != SR: song = np.interp(np.arange(0, len(song), ssr / SR), np.arange(len(song)), song)
song = song / (np.sqrt(np.mean(song ** 2)) + 1e-9) * 0.112
lp = lambda x, f: sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(3, [a, b], 'band', fs=SR, output='sos'), x)
def piece(k, extra=0.35):
    d = VO[k]["dur"] + extra; x = song[: int(d * SR)].copy(); f = int(min(0.35, extra) * SR)
    if f: x[-f:] *= np.linspace(1, 0, f)
    return x
add(piece("song1"), vs("song1"), 1.0, fg)
add(bp(piece("s2a", 0.15), 700, 4200) * 2.2, vs("s2a"), 1.0, fg)                  # phone ringtone
add(bp(pitch(piece("s2b", 0.15), 1.06), 500, 5000) * 1.8, vs("s2b"), 0.9, fg)      # ice-cream truck speaker
add(lp(piece("s2c", 0.2), 900) * 2.0, vs("s2c"), 0.8, fg)                          # the baker hums
add(lp(piece("song3", 0.3), 750) * 2.2, vs("song3"), 0.75, fg)                    # a kid hums in the silent test
add(bp(piece("song4", 0.3), 900, 4000) * 2.0, vs("song4"), 0.9, fg)               # the drill "plays" it
add(song, vs("song5"), 1.0, fg)                                                    # the wedding — full and loud
add(lp(piece("song6", 0.4), 1500) * 1.6, vs("song6"), 0.5, fg)                    # far away, at night
add(bp(piece("song8", 0.0), 450, 3200) * 2.0, vs("song8"), 0.9, fg)               # the old radio in the fridge…
tail8 = bp(song[int(VO["song8"]["dur"] * SR): int((VO["song8"]["dur"] + 6.0) * SR)], 450, 3200) * 2.0 * 0.22   # …keeps playing quietly under the lines
tail8[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR)); add(tail8, ve("song8"), 1.0, fg)
add(song, vs("song10"), 1.0, fg)
add(lp(song[: int(1.4 * SR)], 600) * 1.5 * np.linspace(0.6, 1, int(1.4 * SR)), ST["HUMR7"], 0.35, fg)   # Grandma hums it on the porch (plant)
add(bp(song[int(2.0 * SR): int(3.6 * SR)], 450, 3000) * 1.5, ST["FHUM7"], 0.3, fg)                      # …and the fridge "hums" it too
# ---------------- beds (visible source only) ----------------
crk_g = region(ST["NIGHT6"] - 0.2, e(6), 0.3) * 0.14 + region(s(7), e(7), 0.4) * 0.12
hum_g = region(s(8), e(9), 0.3) * 0.1
mix += load("crickets", D) * crk_g + load("fridgehum", D) * hum_g
ambience_check({"crickets": crk_g, "fridgehum": hum_g}, SR)
talk = region(s(3), vs("song3") - 1.0, 0.3) + region(ve("song3") + 0.2, vs("song4") - 0.3, 0.3) + region(ve("song5") + 0.3, vs("song6") - 0.3, 0.3)
mix += music_track("pixabay_ikoliks_aj_comedy_638517", D, offset=12.0) * talk * 0.2
# ---------------- foley ----------------
add(load("pencil"), s(1) + 0.2, 0.15); add(load("chair"), ST["JUMP1"] - 0.1, 0.25); add(load("thud"), ST["JUMP1"] + 0.3, 0.35); add(load("crowdgasp"), ST["JUMP1"] + 0.6, 0.3)
add(load("buzz"), ST["RING2"], 0.35); add(load("boing"), ST["TRUCK2"] + 0.2, 0.2)
add(load("sizzle"), ST["HUM2"] - 0.3, 0.25); add(load("whoosh"), ST["WOBBLE2"], 0.3)
add(load("scratch"), vs("why") - 0.25, 0.15)
add(load("pencil"), vs("test") + 0.3, 0.2); add(variant(load("pencil"), 2), vs("test") + 1.7, 0.18)
add(load("papers"), ST["PAPERS3"], 0.5); add(load("chair"), ST["PAPERS3"] - 0.3, 0.2)
add(load("drill"), ST["DRILL4"], 0.28); add(variant(load("drill"), 1), ST["CHASE4"], 0.3); add(load("whoosh"), ST["ESC4"], 0.3); add(load("steps"), ST["CHASE4"] + 0.2, 0.2)
add(load("bell"), s(5) + 0.1, 0.25)
add(load("clink"), ST["RINGS5"], 0.4); add(load("whoosh"), ST["RINGS5"] + 0.05, 0.3); add(load("plop"), ST["PLOP5"], 0.5); add(load("sizzle"), ST["PLOP5"] + 0.05, 0.45)
add(load("crowdgasp"), ST["PLOP5"] + 0.25, 0.45); add(load("gasp"), ST["PLOP5"] + 0.35, 0.35)
add(load("hammer"), ST["SIGN6"], 0.4); add(variant(load("hammer"), 2), ST["SIGN6"] + 0.9, 0.35)
add(load("crunch"), vs("notbad") - 0.9, 0.35)
add(load("fridgeopen"), ST["OPEN8"], 0.55); add(load("static"), ST["OPEN8"] + 0.15, 0.3); add(load("frost"), ST["OPEN8"] + 0.2, 0.25)
add(load("click"), ST["PLAY9"], 0.5); add(load("static"), ST["PLAY9"] + 0.05, 0.2)
add(load("pop"), ST["TRES10"], 0.5); add(variant(load("pop"), 3), ST["TRES10"] + 0.12, 0.35); add(load("cheer"), ST["TRES10"] + 0.3, 0.55); add(load("bark"), ST["TRES10"] + 0.6, 0.2)
add(load("cheer"), vs("song10") + 0.2, 0.25)
# ---------------- voice + song ----------------
voice = np.zeros(n)
for k, v in VO.items():
    if not v["file"]: continue
    x, sr = sf.read(v["file"]); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    add(x, v["start"], 1.0, voice)
finish_mix(mix, voice + fg, "audio/mix.wav", SR, bed_db=-13.0, last_word_end=ve("q") + 2.2)
open("music_credits.txt", "w").write("Comedy bed: Pixabay, ikoliks_aj 'comedy' (Pixabay Content License).\nSong: original 'Viernes de papa frita' chorus from the TikTok sound the user supplied (not ours, not in the repo).\n")
