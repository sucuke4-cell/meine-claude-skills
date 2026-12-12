"""character_voice_check.py — does every character keep ONE voice across all lines? (skill: voice-emotion)
Usage: python3 shared/character_voice_check.py episodes/EP   (reads EP/timeline.json "vo": file, spk)
Lesson scare1b (2026-12-08): Grandpa's lines were pitch-shifted per emotion (−1.5 / 0 / +1 st, thin filter) → the user
heard a different person every time. Rule: per speaker the median pitch of each line may differ by at most 3 semitones (natural intonation spreads about ±2.3 st, measured 2026-12-01)
from that speaker's overall median, the brightness (spectral centroid) only WARNS beyond 25 % (short lines made of soft sounds are darker by nature). Exit 1 on a pitch failure."""
import json, os, sys
import numpy as np, soundfile as sf

def f0_median(x, sr):
    x = x.mean(1) if x.ndim > 1 else x; hop, win = int(sr * 0.01), int(sr * 0.04); f = []
    lo, hi = int(sr / 400), int(sr / 70)
    for i in range(0, len(x) - win, hop):
        w = x[i:i + win] * np.hanning(win)
        if np.sqrt(np.mean(w ** 2)) < 0.01: continue
        ac = np.correlate(w, w, 'full')[win - 1:]
        if ac[0] <= 0: continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] / ac[0] > 0.45: f.append(sr / lag)
    return float(np.median(f)) if len(f) >= 5 else None

def centroid(x, sr):
    x = x.mean(1) if x.ndim > 1 else x; X = np.abs(np.fft.rfft(x)); fr = np.fft.rfftfreq(len(x), 1 / sr)
    return float((X * fr).sum() / (X.sum() + 1e-9))

def check(ep, max_st=3.0, max_c=0.25):
    T = json.load(open(os.path.join(ep, 'timeline.json'))); by = {}
    for k, v in T.get('vo', {}).items():
        if v.get('spk') == 'N': continue                      # the narrator is fixed anyway
        if not v.get('file'): continue                      # song / music slots (fries1) have no voice file
        p = os.path.join(ep, v['file'])
        if not os.path.exists(p): continue
        x, sr = sf.read(p); by.setdefault(v['spk'], []).append((k, f0_median(x, sr), centroid(x, sr)))
    bad = 0
    for spk, L in by.items():
        F = [f for _, f, _ in L if f]; C = [c for _, _, c in L]
        if len(F) < 2: continue
        mf, mc = np.median(F), np.median(C)
        for k, f, c in L:
            st = 12 * np.log2(f / mf) if f else 0; dc = c / mc - 1
            if abs(st) > max_st:
                bad += 1; print(f'  ✗ {spk} "{k}": pitch {st:+.1f} st vs. the speaker\'s usual voice')
            elif abs(dc) > max_c:   # lights1 lesson: "Lovely morning." (only l/m/n sounds) is 28 % darker by its WORDS, not a new voice
                print(f'  ! {spk} "{k}": brightness {dc:+.0%} — listen once: word sounds (l/m/n vs s/t) or an effect?')
    print('VOICE CHECK:', 'OK — every character keeps one voice' if not bad else f'{bad} line(s) sound like a different person')
    return bad

if __name__ == '__main__':
    sys.exit(1 if check(sys.argv[1]) else 0)
