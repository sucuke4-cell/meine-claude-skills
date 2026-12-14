"""memes1 soundtrack. ORIGINAL meme sounds (MEME_SOUNDS folder, outside the repo, not ours) at every meme slot (CLIP lines) + vine boom, sad violin, metal pipe. The user's ORIGINAL chorus (FRY_SONG, outside the repo) twice: from Lena's radio on the fry truck (scene 8,
first second through the little speaker, then full) and the whole-town dance (scene 9, full). Comedy bed (Pixabay) under the talk parts,
soft piano under the lonely fry-truck moment. SFX = earshot (gen_sfx.sh). Fire crackle only while the cafe fire is on screen.
All shot/story times → story_times.json (scene.js reads them)."""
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
ST["MONT1"] = 0.0
ST["CAKE2"] = vs("bday") + 2.0; ST["BLOW2"] = ve("bday") - 1.2; ST["ERR2"] = vs("err2"); ST["DEF2"] = vs("default") + 1.0
ST["TOAST4"] = ve("day1") + 0.2; ST["FIRE4"] = ve("day1") + 0.8; ST["PANIC4"] = ve("day1") + 1.6; ST["FOAM4"] = vs("notfine") - 0.6
ST["ARROW5"] = vs("c_stonks2") - 0.1; ST["FLOP5"] = ve("c_stonks2") + 0.35; ST["NOT5"] = ve("c_stonks2") + 0.6
ST["WALK6"] = vs("c_sigma2"); ST["BONK6"] = ve("c_sigma2") + 0.1; ST["EYE6"] = vs("c_side2")
ST["FRIES7"] = vs("lena") + 0.8; ST["RADIO7"] = ve("lena") + 0.05
ST["SONG8"] = vs("song8"); ST["DANCE8"] = vs("song8") + 1.3; ST["PHONES8"] = vs("song8") + 3.4; ST["TAG8"] = ve("song8") - 0.4
ST["JOIN9"] = vs("song9"); ST["TRES9"] = vs("song9") + 6.4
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
song, ssr = sf.read(os.environ.get("FRY_SONG", "/home/user/song-privat/papa_frita_hook.wav")); song = song.mean(axis=1) if song.ndim > 1 else song
if ssr != SR: song = np.interp(np.arange(0, len(song), ssr / SR), np.arange(len(song)), song)
song = song / (np.sqrt(np.mean(song ** 2)) + 1e-9) * 0.112
lp = lambda x, f: sosfilt(butter(4, f, 'low', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(3, [a, b], 'band', fs=SR, output='sos'), x)
# the radio: first 1.2 s through the little speaker, then the real thing
s8 = song.copy(); k = int(1.2 * SR); r = bp(s8, 300, 4500) * 1.6; xf = np.clip((np.arange(len(s8)) - k) / (0.3 * SR), 0, 1); s8 = r * (1 - xf) + s8 * xf
add(s8, vs("song8"), 1.0, fg)
add(song, vs("song9"), 1.0, fg)
# ---------------- beds (visible source only) ----------------
fire_g = region(vs("fred") - 0.1, ve("c_fine") + 0.1, 0.2) * 0.14 + region(ST["FIRE4"], ST["FOAM4"] + 0.4, 0.2) * 0.22 + region(vs("still") + 0.8, e(9), 0.2) * 0.12
mix += load("fire", D) * fire_g
ambience_check({"fire": fire_g}, SR)
talk = region(s(1) + 0.2, vs("alone") - 0.4, 0.4) * (1 - region(vs("c_sigma") - 0.1, ve("c_sigma"), 0.15)) * (1 - region(vs("c_sigma2") - 0.1, ve("c_sigma2") + 0.2, 0.15))
mix += music_track("pixabay_ikoliks_aj_comedy_638517", D, offset=6.0) * talk * 0.2
soft = region(vs("alone") - 0.3, vs("song8") - 0.1, 0.6)
mix += music_track("pixabay_leberch_dreaming_of_sun_piano_614717", D, offset=4.0) * soft * 0.16
# ---------------- foley ----------------
import subprocess, tempfile
def meme(k, g=1.0, extra=0.0):
    p, off = VO[k]["clip"]; d = VO[k]["dur"] + extra; tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(off), "-t", str(d), "-i", p, "-ar", str(SR), "-ac", "1", tmp], check=True)
    x, _ = sf.read(tmp); os.remove(tmp); f = int(0.04 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1; add(x, VO[k]["start"], g, fg)
def fx(name, at, g, off=0.0, d=None):
    p = f"{MS}/{name}.mp3"; tmp = tempfile.mktemp(suffix=".wav"); cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(off)] + (["-t", str(d)] if d else []) + ["-i", p, "-ar", str(SR), "-ac", "1", tmp]
    subprocess.run(cmd, check=True); x, _ = sf.read(tmp); os.remove(tmp); f = int(0.05 * SR); x[-f:] *= np.linspace(1, 0, f)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1; add(x, at, g, fg)
MS = os.environ.get("MEME_SOUNDS", "/home/user/meme-sounds-privat")
for k, v in VO.items():
    if v["spk"] == "CLIP": meme(k, 0.95 if v["text"] != "sigma" else 0.6)
fx("vine_boom", ve("hook2") + 0.05, 0.8)                                            # "except me." — vine boom
add(load("horn"), ST["CAKE2"], 0.3); add(load("whoosh"), ST["BLOW2"], 0.3); add(load("kidslaugh"), ST["DEF2"], 0.3)
add(load("chime"), vs("zed") + 1.4, 0.35)
add(load("toaster"), ST["TOAST4"], 0.4); add(load("extinguisher"), ST["FOAM4"], 0.45)
add(load("flop"), ST["FLOP5"], 0.4); fx("03-sad-violin", ST["NOT5"], 0.5, 0.15, 2.6)
fx("extremely-loud-metal-pipe-falling-sound", ST["BONK6"], 0.75, 0.0, 1.3)
add(load("click"), ST["RADIO7"], 0.35)
add(load("shutter"), ST["PHONES8"], 0.35); add(variant(load("shutter"), 2), ST["PHONES8"] + 1.4, 0.3); add(load("chime"), ST["TAG8"], 0.45); add(load("cheer"), ST["TAG8"] + 0.6, 0.35)
add(load("cheer"), ST["JOIN9"] + 1.0, 0.3); add(load("pop"), ST["TRES9"], 0.45); add(load("cheer"), ST["TRES9"] + 0.3, 0.45)
add(load("crowdlaugh"), ve("still") + 0.1, 0.25)
# ---------------- voice + song ----------------
voice = np.zeros(n)
for k, v in VO.items():
    if not v["file"]: continue
    x, sr = sf.read(v["file"]); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    add(x, v["start"], 1.0, voice)
finish_mix(mix, voice + fg, "audio/mix.wav", SR, bed_db=-13.0, last_word_end=ve("q") + 2.2)
open("music_credits.txt", "w").write("Comedy bed: Pixabay, ikoliks_aj 'comedy'; piano: Pixabay, leberch 'dreaming of sun' (Pixabay Content License).\nSong: original 'Viernes de papa frita' chorus from the TikTok sound the user supplied (not ours, not in the repo).\n")
