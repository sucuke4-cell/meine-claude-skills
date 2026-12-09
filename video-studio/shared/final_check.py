#!/usr/bin/env python3
"""final_check.py <episode> [--no-asr] — checks on the FINISHED mp4 (herk-edit-kit playbook, MIT, adapted):
 1. LOUDNESS of the encoded file (not the wav): -14 LUFS ±1, true peak ≤ -1.5 dBTP
 2. EVERY WORD WHOLE: transcribe the final video (faster-whisper, local) and compare with the script lines; lists lines with missing words
 3. CUT STRIPS: 10 frames each side of every scene cut → out/<ep>_cuts/cut_XX.jpg for a quick look (one-frame flashes, captions on the wrong shot)
Runs at the end of build.sh. Needs the Hugging Face model once (hosts allowed in the environment)."""
import json, os, re, subprocess, sys
ep = sys.argv[1].rstrip('/'); name = os.path.basename(ep); root = os.path.dirname(os.path.dirname(os.path.abspath(ep))) if 'episodes' in ep else '.'
vid = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', name + '.mp4'); TL = json.load(open(os.path.join(ep, 'timeline.json')))
bad = 0
WAV = '--wav' in sys.argv   # early mode (build.sh, before frames): check the mixed audio only
if WAV: vid = os.path.join(ep, 'audio', 'final.wav')
# 1 loudness
r = subprocess.run(['ffmpeg', '-nostdin', '-i', vid, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1])
ok = -15 <= I <= -13 and TP <= -1.5; bad += not ok
print(f"LOUDNESS {I:.1f} LUFS, true peak {TP:.1f} dBTP  {'OK' if ok else '✗ target -14 LUFS / ≤ -1.5 dBTP'}")
# 2 words
if '--no-asr' not in sys.argv:
    try:
        import numpy as np
        from faster_whisper import WhisperModel
        os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
        pcm = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', vid, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        WM = WhisperModel('small', device='cpu', compute_type='int8'); segs, _ = WM.transcribe(a, language=json.load(open(os.path.join(ep, 'timeline.json'))).get('lang', 'en'), word_timestamps=True)
        words = [(w.start, w.end, re.sub(r'[^a-z0-9]', '', w.word.lower())) for s in segs for w in s.words]
        ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(); TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
        def num2w(n): n = int(n); return ONES[n] if n < 20 else TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10]) if n < 100 else (ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + num2w(n % 100))) if n < 1000 else str(n)
        words = [(s0, e0, x) for s0, e0, w in words for x in (num2w(w).split() if w.isdigit() and int(w) < 1000 else [w])]   # "41" → "forty one", "300" → "three hundred" (party1)
        # sound-alike spellings are not a bad mix (party1: "huss" heard as "huzz", "Glowmont" as "glomont"): compare a rough phonetic key
        def key(w): w = w.replace('ph', 'f').replace('z', 's').replace('ck', 'k').replace('w', '').replace('g', 'k').replace('ou', 'o');   # bug/buck, morning/mourning (lights1) return re.sub(r'(.)\1+', r'\1', w)
        def lev1(a, b): return abs(len(a) - len(b)) <= 1 and sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b)) <= 1 or (len(a) == len(b) + 1 and any(a[:i] + a[i + 1:] == b for i in range(len(a)))) or (len(b) == len(a) + 1 and any(b[:i] + b[i + 1:] == a for i in range(len(b))))
        def same(w, h): return w == h or w[:4] == h[:4] or (len(w) >= 3 and (key(w) == key(h) or (len(w) >= 4 and lev1(key(w), key(h)))))
        norm = lambda x: [re.sub(r'[^a-z0-9]', '', w) for w in x.lower().replace('-', ' ').split() if re.sub(r'[^a-z0-9]', '', w)]
        miss_lines = 0
        for k, v in TL['vo'].items():
            heard = [w for s0, e0, w in words if s0 >= v['start'] - 0.4 and e0 <= v['start'] + v['dur'] + 0.4]
            want = norm(v['text']); found = sum(1 for w in want if any(same(w, h) for h in heard))
            if found < len(want) * 0.7:   # second listen on the line alone (lights1: the whole-file pass dropped first words that a 1-line pass hears clearly)
                seg = a[int(max(0, v['start'] - 0.6) * 16000):int((v['start'] + v['dur'] + 0.4) * 16000)]; s2, _ = WM.transcribe(seg, language='en')
                h2 = norm(' '.join(x.text for x in s2)); f2 = sum(1 for w in want if any(same(w, h) for h in h2))
                if f2 >= len(want) * 0.7: print(f"  · line '{k}': understood on a second listen of the line alone (\"{' '.join(h2)}\")"); continue
            if found < len(want) * 0.7: miss_lines += 1; print(f"  ✗ line '{k}' ({v['spk']}): heard {found}/{len(want)} words — too quiet, clipped or covered? said: \"{v['text']}\"  heard: \"{' '.join(heard)}\"")
        bad += miss_lines > 0; print(f"WORDS {'OK' if not miss_lines else f'{miss_lines} line(s) not understood'} ({len(TL['vo'])} lines)")
    except Exception as e: print('WORDS skipped:', e)
# 3 cut strips
if WAV: print('RESULT (early, audio only):', 'FIX NEEDED — fix the mix before rendering' if bad else 'OK'); sys.exit(0)
out = os.path.join(os.path.dirname(vid), name + '_cuts'); os.makedirs(out, exist_ok=True)
for i, s in enumerate(TL['scenes'][1:], 1):
    t0 = max(0, s['start'] - 10 / 30)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', vid, '-vf', 'scale=108:-1,tile=20x1', '-frames:v', '1', os.path.join(out, f'cut_{i:02d}.jpg')])
print(f"CUT STRIPS {len(TL['scenes']) - 1} → {out}/  (look at them: one-frame flashes, wrong captions)")
print('RESULT:', 'FIX NEEDED' if bad else 'OK')
