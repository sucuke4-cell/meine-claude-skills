"""fries3 soundtrack. The user's ORIGINAL chorus (FRY_SONG, outside the repo) at every dance beat through a different "source":
Bea's little speaker at 3 AM, a kid humming, the speaker again, the ice-cream truck, someone humming during the speech, the battle and the
finale (full). Comedy bed (Pixabay) in talk parts, soft piano (Pixabay) under the fountain talk. SFX = earshot (gen_sfx.sh).
Beds only with a visible source. All shot/story times → story_times.json (scene.js reads them)."""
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
ST["DANCE1"] = vs("song1"); ST["HUM2"] = vs("s2"); ST["TAP2"] = vs("s2") + 0.3; ST["FINE2"] = vs("fine") - 0.15
ST["LID3"] = vs("trash") + 1.2; ST["SONG3"] = vs("song3"); ST["FREEZE3"] = ve("song3")
ST["PILE4"] = vs("free") - 0.45
ST["VAN5"] = vs("s5"); ST["HIDE5"] = vs("s5") + 0.8; ST["STAND5"] = vs("s5") + 1.5
ST["HUM6"] = vs("song6"); ST["DISG6"] = vs("song6") + 0.9
ST["FLASH7"] = ve("when") + 0.15; ST["FLASHEND7"] = vs("laughed") + 1.5
ST["RADIO8"] = vs("radio") - 0.5
ST["MILO9"] = vs("song9"); ST["BEA9"] = vs("song9") + 2.9; ST["WIN9"] = ve("song9") - 0.2
ST["RIP10"] = s(10) + 0.1; ST["TRES10"] = vs("song10") + 6.4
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
def piece(k, extra=0.35):
    d = VO[k]["dur"] + extra; x = song[: int(d * SR)].copy(); f = int(min(0.35, extra) * SR)
    if f: x[-f:] *= np.linspace(1, 0, f)
    return x
add(bp(piece("song1", 0.3), 160, 7000) * 1.4, vs("song1"), 0.8, fg)                # Bea's little speaker, 3 AM
add(lp(piece("s2", 0.2), 750) * 2.2, vs("s2"), 0.75, fg)                            # a kid hums
add(bp(piece("song3", 0.0), 160, 7000) * 1.4, vs("song3"), 0.85, fg)                # the speaker again — stops dead at the freeze
add(bp(pitch(piece("s5", 0.2), 1.06), 500, 5000) * 1.8, vs("s5"), 0.9, fg)          # ice-cream truck speaker
add(lp(piece("song6", 0.3), 900) * 2.0, vs("song6"), 0.75, fg)                     # someone hums in the crowd
add(song, vs("song9"), 1.0, fg)                                                     # the battle — full
add(song, vs("song10"), 1.0, fg)                                                    # finale — full
# ---------------- beds (visible source only) ----------------
crk_g = region(s(1), e(1), 0.3) * 0.12 + region(s(3), e(3), 0.3) * 0.12
mix += load("crickets", D) * crk_g
ambience_check({"crickets": crk_g}, SR)
talk = region(ve("s2") + 0.2, e(2), 0.3) + region(s(4), e(4), 0.3) + region(s(6), vs("song6") - 0.2, 0.3)
mix += music_track("pixabay_ikoliks_aj_comedy_638517", D, offset=12.0) * talk * 0.2
soft = region(s(7) + 0.3, e(8) - 0.2, 0.8)
mix += music_track("pixabay_leberch_dreaming_of_sun_piano_614717", D, offset=4.0) * soft * 0.16
# ---------------- foley ----------------
add(load("squeak"), ST["DANCE1"] + 1.2, 0.2); add(variant(load("squeak"), 2), ST["DANCE1"] + 2.6, 0.2)
add(load("ding"), ST["FINE2"], 0.4); add(load("whistle"), ST["FINE2"] - 0.5, 0.35)
add(load("trashlid"), ST["LID3"], 0.4); add(load("squeak"), ST["SONG3"] + 1.5, 0.25); add(load("scratch"), ST["FREEZE3"], 0.35)
add(load("thud"), ST["PILE4"], 0.45); add(load("crunch"), vs("think") - 0.5, 0.3)
add(load("whoosh"), ST["HIDE5"], 0.35); add(load("thud"), ST["HIDE5"] + 0.3, 0.3); add(load("boing"), ST["STAND5"], 0.2)
add(load("crowdgasp"), vs("isthat") - 0.3, 0.35); add(load("whoosh"), ST["DISG6"], 0.3); add(load("crowdlaugh"), ve("who") + 0.2, 0.3)
add(load("kidslaugh"), ST["FLASH7"] + 0.5, 0.35); add(load("crowdlaugh"), ST["FLASH7"] + 0.6, 0.25)
add(load("pop"), ST["RADIO8"], 0.3)
add(load("cheer"), ST["BEA9"] + 0.2, 0.4); add(load("applause"), ST["WIN9"], 0.45); add(load("bark"), ST["WIN9"] + 0.5, 0.2)
add(load("rip"), ST["RIP10"], 0.5); add(load("thud"), ST["RIP10"] + 0.5, 0.3); add(load("cheer"), ve("back"), 0.4)
add(load("pop"), ST["TRES10"], 0.5); add(variant(load("pop"), 3), ST["TRES10"] + 0.12, 0.35); add(load("cheer"), ST["TRES10"] + 0.3, 0.5)
# ---------------- voice + song ----------------
voice = np.zeros(n)
for k, v in VO.items():
    if not v["file"]: continue
    x, sr = sf.read(v["file"]); x = x.mean(axis=1) if x.ndim > 1 else x
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    add(x, v["start"], 1.0, voice)
finish_mix(mix, voice + fg, "audio/mix.wav", SR, bed_db=-13.0, last_word_end=ve("q") + 2.2)
open("music_credits.txt", "w").write("Comedy bed: Pixabay, ikoliks_aj 'comedy'; piano: Pixabay, leberch 'dreaming of sun' (Pixabay Content License).\nSong: original 'Viernes de papa frita' chorus from the TikTok sound the user supplied (not ours, not in the repo).\n")
