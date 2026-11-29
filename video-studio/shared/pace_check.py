#!/usr/bin/env python3
"""PACE CHECK (pace-and-polish skill): measures a finished story video against the numbers of 58 viral story Shorts.
Usage: python3 shared/pace_check.py episodes/<name> [out/<name>.mp4]
  - voice: first word time, words per minute over the WHOLE video and while speaking, silent gaps > 1.2 s
  - camera (needs the mp4): cuts (scene changes), median shot length, % of frames where the picture is still
Targets: first word <= 0.3 s | >= 200 wpm overall (viral median 261) | no gap > 1.2 s except 1-2 planned beats
         shot length 1.5-2.5 s | still frames < 10 % (viral: 4 %)
"""
import json, subprocess, sys, os
import numpy as np

ep = sys.argv[1].rstrip('/')
name = os.path.basename(ep)
mp4 = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(ep))), 'out', name + '.mp4')
TL = json.load(open(os.path.join(ep, 'timeline.json')))
dur = TL['duration']
vo = sorted(TL['vo'].values(), key=lambda v: v['start'])
words = sum(len(v['text'].split()) for v in vo)
speech = sum(v['dur'] for v in vo)
gaps = []
end = 0.0
for v in vo:
    if v['start'] - end > 1.2: gaps.append((round(end, 1), round(v['start'] - end, 1)))
    end = max(end, v['start'] + v['dur'])
if dur - end > 1.2: gaps.append((round(end, 1), round(dur - end, 1)))
ok = lambda b: 'OK ' if b else 'FIX'
wpm_all = words / dur * 60
print(f'== PACE CHECK {name}  ({dur:.1f} s)')
print(f'[{ok(vo[0]["start"] <= 0.3)}] first word at {vo[0]["start"]:.2f} s (target <= 0.3)')
print(f'[{ok(wpm_all >= 200)}] {wpm_all:.0f} words/min over the whole video (target >= 200, viral median 261)')
print(f'[info] {words / speech * 60:.0f} words/min while speaking, {dur - speech:.1f} s without voice ({(dur - speech) / dur * 100:.0f} %)')
print(f'[{ok(len(gaps) <= 2)}] {len(gaps)} silent gaps > 1.2 s' + (': ' + ', '.join(f'{a}s (+{b}s)' for a, b in gaps) if gaps else ''))

if os.path.exists(mp4):
    w, h, fps = 54, 96, 30
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'fps={fps},scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    cut = d > max(18.0, np.percentile(d, 99) * 0.6)  # big jump = new shot
    cuts = np.where(cut)[0]
    still = (d < 0.35) & ~cut
    bounds = np.concatenate([[0], cuts + 1, [len(f)]])
    shots = np.diff(bounds) / fps
    shots = shots[shots > 0.2]
    print(f'[{ok(np.median(shots) <= 2.5)}] {len(shots)} shots, median {np.median(shots):.1f} s, longest {shots.max():.1f} s (target 1.5-2.5 s)')
    print(f'[{ok(still.mean() < 0.10)}] {still.mean() * 100:.0f} % still frames (target < 10 %, viral 4 %)')
    long = [(round(bounds[i] / fps, 1), round(s, 1)) for i, s in enumerate(np.diff(bounds) / fps) if s > 4]
    if long: print('       shots longer than 4 s (split them): ' + ', '.join(f'{a}s ({b}s)' for a, b in long))
else:
    print('[info] no mp4 found - camera check skipped')
