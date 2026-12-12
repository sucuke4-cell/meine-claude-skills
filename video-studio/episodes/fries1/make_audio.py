"""fries1 soundtrack. The ORIGINAL chorus the user supplied (FRY_SONG, outside the repo) plays at every dance beat as a foreground
layer (mixed like a voice, never under the narrator). Fridge scene: the song muffled through the fridge door. Topper: the song
restarts loud for 2.25 s, then keeps going quietly under the lines. Comedy bed (Pixabay, music/LIZENZEN.md) only in talk parts.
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
SONG_END = lambda k: VO[k]["start"] + VO[k]["full"]
# ---------------- story + shot times ----------------
ST = {}
ST["DANCE1"] = vs("song1") + 0.05; ST["MILO1"] = vs("except") - 0.1
ST["CAKE2"] = [ve("dont") - 0.2, ve("cake") + 0.4]; ST["SPLAT2"] = ve("dont") + 0.15
ST["KITCHEN3"] = vs("friday") + 1.0; ST["DIVE3"] = vs("song2") - 0.45; ST["SHUT3"] = vs("song2") - 0.05; ST["EYES3"] = ve("safe") + 0.6
ST["PIGEON4"] = vs("song3") + 1.4; ST["LAND4"] = vs("song3") + 2.3
ST["ROLL5"] = vs("carpet"); ST["UNROLL5"] = vs("song4") + 0.4; ST["OUT5"] = vs("song4") + 1.8
ST["MONTAGE6"] = [vs("kept") + 1.6, ve("kept") + 0.2]; ST["TURN6"] = ve("stops") + 0.25
ST["FRY7"] = s(7) + 0.3; ST["BITE7"] = ve("once") + 0.4
ST["WOBBLE8"] = vs("song5") + 4.6; ST["END8"] = ve("song5"); ST["CHEER8"] = ve("song5") + 0.9
ST["FREEZE9"] = vs("song6") + 0.1; ST["FRIDGE9"] = vs("coming") - 0.7; ST["GRANDMA9"] = vs("grandma")
ST["TRES10"] = vs("song7") + 6.4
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
# ---------------- the song (foreground) ----------------
song, ssr = sf.read(os.environ.get("FRY_SONG", "/home/user/song-privat/papa_frita_hook.wav")); song = song.mean(axis=1) if song.ndim > 1 else song
if ssr != SR: song = np.interp(np.arange(0, len(song), ssr / SR), np.arange(len(song)), song)
song = song / (np.sqrt(np.mean(song ** 2)) + 1e-9) * 0.112           # about the voice level (-19 dB RMS)
lp = lambda x, f: sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
for k in ("song1", "song3", "song5", "song7"): add(song, vs(k), 1.0, fg)
add(lp(song[: int(VO["song2"]["dur"] * SR)], 520) * 1.5 * np.linspace(1, 0.6, int(VO["song2"]["dur"] * SR)), vs("song2"), 0.8, fg)   # muffled by the fridge door
s4 = song[: int((VO["song4"]["dur"] + 0.6) * SR)].copy(); s4[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR)); add(s4, vs("song4"), 1.0, fg)
s6 = song.copy(); env = np.ones(len(s6)); a = int(2.25 * SR); env[a:a + int(0.25 * SR)] = np.linspace(1, 0.16, int(0.25 * SR)); env[a + int(0.25 * SR):] = 0.16
add(lp(s6 * env, 6000), vs("song6"), 1.0, fg)
# ---------------- beds (visible source only) ----------------
hum_g = (region(ST["KITCHEN3"], e(3), 0.3) + region(ST["FRIDGE9"] - 0.4, ST["GRANDMA9"], 0.3)) * 0.12
birds_g = region(s(4), e(4), 0.4) * 0.16
mix += load("fridgehum", D) * hum_g + load("birds", D) * birds_g
ambience_check({"fridgehum": hum_g, "birds": birds_g}, SR)
# comedy bed: talk parts only, never under the song
talk = region(s(2), vs("song2") - 0.3, 0.4) + region(ve("song3") + 0.2, vs("song4") - 0.2, 0.3) + region(ve("song4") + 0.4, ST["TURN6"], 0.4)
mus = music_track("pixabay_ikoliks_aj_comedy_638517", D, offset=4.0) * talk * 0.22
mix += mus
# ---------------- foley ----------------
add(load("scratch"), ST["MILO1"] - 0.25, 0.18)                       # the needle-stop on "Except Milo"
add(load("splat"), ST["SPLAT2"], 0.6); add(pitch(load("thud"), 1.3), ST["SPLAT2"] + 0.02, 0.4); add(load("crowdlaugh"), ST["SPLAT2"] + 0.25, 0.22)
add(load("steps"), ST["KITCHEN3"] - 0.6, 0.2); add(load("fridgeopen"), ST["DIVE3"] - 0.5, 0.5); add(load("whoosh"), ST["DIVE3"], 0.35)
add(load("thud"), ST["DIVE3"] + 0.25, 0.4); add(load("fridgeclose"), ST["SHUT3"] - 0.7, 0.55)
add(load("cloth"), ST["EYES3"] - 0.1, 0.12)
add(load("flap"), ST["PIGEON4"], 0.4); add(load("coo"), ST["LAND4"], 0.3)
for i in range(5): add(variant(load("coo"), i), ST["LAND4"] + 0.8 + i * 0.9, 0.18)
add(load("cloth"), ST["ROLL5"] + 0.3, 0.3); add(load("boing"), ve("floor") - 0.1, 0.25)
add(load("unroll"), ST["UNROLL5"], 0.45); add(load("spin"), ST["OUT5"], 0.4); add(load("thud"), ST["OUT5"] + 1.0, 0.35)
add(load("snore"), ST["MONTAGE6"][0], 0.2); add(load("sigh"), ST["MONTAGE6"][0] + 1.0, 0.15)
add(load("swish"), ST["TURN6"], 0.25) if os.path.exists("sfx/swish.wav") else add(load("spin"), ST["TURN6"], 0.22)
add(load("crunch"), ST["BITE7"], 0.45)
add(load("drumroll")[: int(1.2 * SR)], s(8) - 0.1, 0.18)
add(load("whoosh"), ST["WOBBLE8"], 0.3); add(load("boing"), ST["WOBBLE8"] + 0.5, 0.25)
add(load("cheer"), ST["CHEER8"], 0.55); add(variant(load("cheer"), 2), ST["CHEER8"] + 2.0, 0.3)
add(load("gasp"), ST["FREEZE9"] + 0.3, 0.4); add(load("fridgeopen"), ST["FRIDGE9"], 0.55); add(load("frost"), ST["FRIDGE9"] + 0.2, 0.4)
add(load("pop"), ST["TRES10"], 0.5); add(variant(load("pop"), 3), ST["TRES10"] + 0.12, 0.35); add(load("cheer"), ST["TRES10"] + 0.3, 0.55); add(load("bark"), ST["TRES10"] + 0.6, 0.2)
# ---------------- voice + song ----------------
voice = np.zeros(n)
for k, v in VO.items():
    if not v["file"]: continue
    x, sr = sf.read(v["file"]); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    add(x, v["start"], 1.0, voice)
finish_mix(mix, voice + fg, "audio/mix.wav", SR, bed_db=-13.0, last_word_end=ve("q") + 2.2)
open("music_credits.txt", "w").write("Comedy bed: Pixabay, ikoliks_aj 'comedy' (Pixabay Content License).\nSong: original 'Viernes de papa frita' chorus from the TikTok sound the user supplied (not ours, not in the repo).\n")
