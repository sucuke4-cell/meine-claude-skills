"""mog1 soundtrack v2 (2026-12-01): REAL phonk (Pixabay, sub_clair) for every mog battle and the comedy track (ikoliks_aj) for training + ending — the user said the earlier code-made phonk was not phonk.
a deep "boom" on every MOGGED, crowd gasps/cheers at the Mog-Off, record scratch + silence when Nana walks in, warm ending.
Rules: SFX on visible actions, variants for repeats, bed ~11 dB under the voice (mixdown), ambience low, silence after punchlines
(storytime-comedy: the cat line and "Okay. That's fair." get quiet room)."""
import json, sys, os
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
from music import render_music
from foley import *
from mixdown import finish_mix
TL = json.load(open("timeline.json")); VO = TL["vo"]
D = TL["duration"] + 0.3; n = int(D * SR)
vs = lambda k: VO[k]["start"]; ve = lambda k: VO[k]["start"] + VO[k]["dur"]
mix = np.zeros(n)
def add(sig, at, g=1.0):
    i = int(at * SR); j = min(n, i + len(sig))
    if 0 <= i < n and j > i: mix[i:j] += sig[: j - i] * g
def region(a, b): m = np.zeros(n); m[int(max(0, a) * SR):int(min(D, b) * SR)] = 1; return lp(m, 3)
def boom(at, g=0.16, seed=1):   # the "mogged" hit: deep sub drop + short crack (own design)
    t_ = np.arange(int(1.4 * SR)) / SR; sub = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t_ * 1.6) + 38) / SR) * np.exp(-t_ * 2.4)
    add(np.tanh(1.8 * sub), at, g); add(variant(impact(0.5, seed), seed), at, g * 0.5)
def scratch(at, g=0.08):         # record scratch (noise band, back-and-forth pitch)
    t_ = np.arange(int(0.55 * SR)) / SR; f = 900 + 1500 * np.abs(np.sin(2 * np.pi * 3.6 * t_)); x = np.random.default_rng(5).standard_normal(len(t_))
    y = np.zeros_like(x);
    for k in range(0, len(x), 480): y[k:k + 480] = bp(x[k:k + 480], max(200, f[k] * 0.7), min(9000, f[k] * 1.6)) if len(x[k:k + 480]) > 30 else 0
    add(y * np.exp(-t_ * 2.0), at, g)
# ---------- music ----------
# v2 (2026-12-01): the user said the code-made phonk "was definitely not phonk" → real tracks from music/ (Pixabay, see LIZENZEN.md):
#   real phonk (sub_clair) for every mog battle, the comedy track (ikoliks_aj) for Wes's training and the ending.
ph = music_track('pixabay_sub_clair_phonk_606923', D)              # track time = video time (it "keeps playing" under the cuts)
co = music_track('pixabay_ikoliks_aj_comedy_638517', D, offset=4.7)  # skip its quiet intro
mix += ph * np.clip(region(0, vs("wes") - 0.1), 0, 1) * 0.30
mix += co * np.clip(region(vs("wes") - 0.1, ve("cat")) + region(vs("looks") - 0.1, vs("height") - 0.1), 0, 1) * 0.42
mix += ph * np.clip(region(vs("mogoff") - 0.1, vs("looks") - 0.1) + region(vs("height") - 0.1, vs("finalround") - 0.1), 0, 1) * 0.26
louder = np.clip((np.arange(n) / SR - vs("stared")) / 2.2, 0, 1)                # "The music got louder."
mix += ph * np.clip(region(vs("finalround") - 0.1, vs("excuse") - 0.25), 0, 1) * (0.30 + 0.42 * louder)
mix += ph * np.clip(region(vs("nana") + 1.0, vs("laughed") - 0.1), 0, 1) * 0.30   # Nana gets her own entrance beat
mix += co * np.clip(region(vs("laughed") - 0.1, vs("biscuit") - 0.15) + region(vs("question") - 0.1, D), 0, 1) * 0.40
# ---------- beds ----------
outside = np.clip(region(0, vs("cat") - 0.12) + region(vs("mogoff") - 0.1, vs("looks") - 0.1) + region(vs("height") - 0.1, D), 0, 1)
mix += crowd(D, 'happy', seed=3)[:n] * outside * 0.022
mix += crowd(D, 'happy', seed=8)[:n] * np.clip(region(vs("mogoff") - 0.1, vs("thorne")) + region(vs("double"), vs("double") + 2.5) + region(vs("infinite"), vs("biscuit") - 0.15) + region(vs("question"), D), 0, 1) * 0.05
# ---------- 1 hook: whoosh at the whip, wing flaps, bird boom + plop ----------
for i, k in enumerate(np.arange(0.4, 1.15, 0.09)): add(variant(cloth(0.06), i), k, 0.04)
boom(1.2, 0.14, 2); add(whoosh(0.5, False, 3), 1.75, 0.05); add(variant(wood_thud(4), 1), 1.75 + 0.55, 0.08); boom(ve("hook") - 0.2, 0.15, 5)
for at in [1.4, vs("pizza") - 0.08, vs("pizza") + 1.55, vs("mayor") - 0.1, vs("lost") - 0.08, vs("lost") + 1.05, vs("hunter") - 0.08, vs("lifts") - 0.08, vs("neck") - 0.08, vs("frame") - 0.08, vs("jaw") - 0.08, vs("farming") - 0.08]:
    add(variant(whoosh(0.3, True, int(at * 10)), int(at)), at - 0.1, 0.05)
# ---------- 2 pizza / parking / mayor ----------
boom(vs("pizza") + 1.05, 0.12, 6); boom(vs("mayor") - 0.6, 0.12, 7); add(chime(3, 1047), vs("mayor") + 1.2, 0.04); add(variant(whoosh(0.25, True, 8), 1), vs("mayor") + 0.85, 0.04)
# ---------- 3 Wes: record pop, door, toddler, cat → silence ----------
add(pop(), vs("wes") + 1.1, 0.05); boom(vs("lost") + 0.6, 0.13, 9); boom(vs("lost") + 1.55, 0.13, 10); boom(vs("cat") + 0.8, 0.12, 11)
add(tone(220, 0.8, 4, (1, 0.5)) * 0.4, vs("cat") + 1.0, 0.03)   # small sad "bwomp"
# ---------- 4 Mog-Off: fanfare, airhorn-ish stab, Thorne reveal riser + boom ----------
add(chime(5, 1047), vs("mogoff") + 0.2, 0.05); add(riser(1.2), vs("thorne") - 1.2, 0.04); boom(vs("thorne"), 0.12, 12); boom(vs("next") + 0.2, 0.1, 13)
# ---------- 5–8 bedroom training ----------
add(chime(2, 1568), vs("looks") + 1.4, 0.04); add(boing(), vs("mew") + 1.5, 0.04); add(chime(1, 2093), vs("hunter") + 0.3, 0.03); add(knock(1, 3), vs("glasses") - 0.5, 0.05)
for i in range(7): add(variant(wood_thud(20 + i), i), vs("lifts") + 0.9 + i * 0.12, 0.05)
add(variant(boing(), 2), vs("neck") + 0.9, 0.04); add(variant(knock(1, 9), 1), vs("neck") + 1.6, 0.06)
add(tone(196, 1.0, 3, (1, 0.5)) * 0.4, vs("over") + 0.2, 0.03); add(chime(3, 1319), vs("wrong") + 1.3, 0.04)
# ---------- 9 height: wobble creaks, CRASH (7 lifts scatter) ----------
fallT = vs("fell") + 1.6
for i, k in enumerate(np.arange(vs("fell"), fallT, 0.3)): add(variant(door_creak(0.25, 30 + i), i), k, 0.03)
add(impact(0.7, 40), fallT + 0.05, 0.14)
for i in range(7): add(variant(wood_thud(41 + i), i), fallT + 0.05 + i * 0.06, 0.07)
crowd_gasp = lambda at, g=0.05: add(bp(np.random.default_rng(int(at * 7)).standard_normal(int(0.8 * SR)), 300, 2500) * env(0.8, 0.08, 4), at, g)
crowd_gasp(fallT + 0.2)
# ---------- 10 frame: inflate squeaks, POOF ----------
add(magic_rise(0.6), vs("pillows") + 0.1, 0.025); pop_t = vs("pillows") + 2.05; add(pop(), pop_t, 0.1); add(cloth(0.6), pop_t, 0.08); add(whoosh(0.5, True, 50), pop_t, 0.05); crowd_gasp(pop_t + 0.2)
# ---------- 11 jaw: neck turn whoosh, SNIP (metal), crowd gasp ----------
add(whoosh(0.25, True, 60), vs("ribbon") + 0.95, 0.05); snip = vs("ribbon") + 1.25
add(bp(np.random.default_rng(61).standard_normal(int(0.07 * SR)), 3000, 9000) * env(0.07, 0.001, 50), snip, 0.12); add(glass_clink(62) * 0.4, snip, 0.04); crowd_gasp(snip + 0.25, 0.06)
# ---------- 12 final: heartbeat under the stare, faint thud ----------
add(heartbeat(3, 80), vs("stared") + 0.2, 0.06); faintT = vs("stared") + 2.0; add(wood_thud(70), faintT + 0.45, 0.1); add(variant(boing(), 3), faintT + 0.4, 0.03)
# ---------- 13 Nana: record scratch + silence, steps, DOUBLE MOG (the biggest boom) ----------
scratch(vs("excuse") - 0.45, 0.07)
for i, k in enumerate(np.arange(vs("excuse") - 0.6, vs("excuse") + 1.2, 0.36)): add(variant(step('wood', 0.5, i), i), k, 0.06)
add(chime(4, 880), vs("nana") + 2.0, 0.03)   # 1974 sepia flash
boom(vs("double"), 0.2, 80); add(impact(1.0, 81), vs("double") + 0.02, 0.1); add(chime(3, 1319), ve("invented") + 0.2, 0.04)
# ---------- 14 aura farming: sparkle rise, confetti pop ----------
add(magic_rise(1.6), vs("farming") + 0.6, 0.03); add(chime(5, 1568), vs("infinite") + 0.2, 0.05); add(pop(), vs("infinite") + 0.2, 0.06)
# ---------- 16 Biscuit: soft paw steps, a long beat, the boom on Nana ----------
for i, k in enumerate(np.arange(vs("biscuit"), vs("biscuit") + 1.6, 0.22)): add(variant(step('wood', 0.25, 90 + i), i), k, 0.04)
boom(vs("fair") - 0.6, 0.14, 95)
add(chime(3, 1319), vs("question") + 0.4, 0.04)
voice = np.zeros(n)
for k, v in VO.items():
    s, sr = sf.read(v["file"])
    if sr != SR: s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    i = int(v["start"] * SR); j = min(n, i + len(s)); voice[i:j] += s[: j - i]
finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve("question"))
