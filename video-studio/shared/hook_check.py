#!/usr/bin/env python3
"""hook_check.py <episode> [mp4] — scores the first 3 seconds, where 40 % of viewers swiped away (YouTube 2026-11-29: 59 % watched / 41 % swiped).
Checks (skill: hook-lab): voice starts ≤ 0.3 s · hook line ≤ 4 s · text on screen from frame 0 (caption or kinetic title at t ≤ 0.2 s)
· motion in the first 0.5 s (frame difference) · a cut or strong camera move by 2.0 s · first frame not darker/duller than the video median
· the hook line names a strange rule / number / threat. Prints a score /10 and concrete fixes."""
import json, os, re, subprocess, sys
import numpy as np
ep = sys.argv[1].rstrip('/'); name = os.path.basename(ep); mp4 = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(ep)) if ep.count('/') > 1 else '.', 'out', name + '.mp4')
TL = json.load(open(os.path.join(ep, 'timeline.json'))); vo = sorted(TL['vo'].values(), key=lambda v: v['start']); hook = vo[0]; score = 10.0; notes = []
def fix(p, m): global score; score -= p; notes.append(f'[-{p}] {m}')
def ok(m): notes.append(f'[ok] {m}')
(fix(1.5, f"voice starts at {hook['start']:.2f} s — start talking at 0.0–0.3 s") if hook['start'] > 0.3 else ok('voice starts immediately'))
(fix(1, f"hook line is {hook['dur']:.1f} s — cut it to ≤ 4 s") if hook['dur'] > 4.1 else ok(f"hook line {hook['dur']:.1f} s"))
caps = TL.get('captions', []); (ok('text on screen from the start') if caps and caps[0]['start'] <= 0.2 else fix(1, 'no text in the first 0.2 s — put the rule as big text on frame 0'))
if not re.search(r"\d|every|never|only|except|nobody|whoever|if you|\?|can't|doesn't|won't", hook['text'], re.I): fix(1, 'hook has no rule / number / threat word')
else: ok('hook names a rule / number / threat')
if os.path.exists(mp4):
    def frames(t0, n, fps=10):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', mp4, '-vf', f'fps={fps},scale=108:192,format=rgb24', '-frames:v', str(n), '-f', 'rawvideo', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(-1, 192, 108, 3).astype(np.float32)
    a = frames(0, 6); mot = float(np.mean(np.abs(np.diff(a, axis=0)))) if len(a) > 1 else 0
    (fix(1.5, f'almost no motion in the first 0.5 s (diff {mot:.1f}) — start ON an action, not on a still establishing shot') if mot < 1.2 else ok(f'motion in the first 0.5 s ({mot:.1f})'))
    b = frames(0, 20); jumps = np.mean(np.abs(np.diff(b, axis=0)), axis=(1, 2, 3)) if len(b) > 1 else np.array([0]); (ok('cut / big move by 2 s') if jumps.max() > 12 else fix(1, 'no cut or big camera move in the first 2 s'))
    allf = frames(0, 400, 2); hsv = lambda f: (f.max(-1) - f.min(-1)).mean(); f0, med = hsv(a[0]), np.median([hsv(f) for f in allf]); l0, lmed = a[0].mean(), np.median([f.mean() for f in allf])
    (fix(1, f'first frame is duller/darker than the rest (sat {f0:.0f} vs {med:.0f}, light {l0:.0f} vs {lmed:.0f}) — open on the most colourful image') if f0 < med * 0.85 or l0 < lmed * 0.8 else ok('first frame is as bright and colourful as the video'))
else: notes.append(f'[--] no video at {mp4}: frame checks skipped (run after the encode)')
print(f'HOOK CHECK {ep} — score {max(0, score):.1f}/10'); [print('  ' + n) for n in notes]; print('  RESULT:', 'OK' if score >= 7 else 'FIX THE FIRST 2 SECONDS')
