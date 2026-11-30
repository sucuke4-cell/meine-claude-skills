#!/usr/bin/env python3
"""contrast_check.py <episode> [mp4] — contrast per SCENE (same measure as qa.py: median 10–90 % luma spread, target ≥ 110).
Run on the --preview video BEFORE the full render (lesson dragonegg1: flat 101 found only after the final encode, and eq/curves
in the encode made it worse). Fix flat scenes in the LIGHT: lightRig(scene, {punch: 0.5}) or rig.punch(k) (light_kit.js),
darker ground/walls near the camera, one dark foreground shape — not in the grade.
Diagnosis per scene (tested on dragonegg1 stills): shadows were already dark (10 % luma ≈ 10–16) — the HIGHLIGHTS were missing
(90 % luma 75–100) because the deep-blue sky fills ~40 % of a 9:16 frame. So: 'no highlights' → lighter sky top colour
(day ≥ #6aa6ee, not #3a7ad8), lit windows / lanterns / moon in frame, rig.punch (key up); 'shadows lifted' → rig.punch, darker ground."""
import json, os, re, subprocess, sys
ep = sys.argv[1].rstrip('/'); name = os.path.basename(ep)
mp4 = sys.argv[2] if len(sys.argv) > 2 else os.path.join('out', name + '_preview.mp4')
if not os.path.exists(mp4): sys.exit(f'no video at {mp4}')
TL = json.load(open(os.path.join(ep, 'timeline.json'))); scenes = TL.get('scenes', [])
out = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', 'fps=4,scale=270:480,signalstats,metadata=print:file=-', '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
lo = [float(x) for x in re.findall(r'YLOW=([\d.]+)', out)]; hi = [float(x) for x in re.findall(r'YHIGH=([\d.]+)', out)]
sp = [h - l for h, l in zip(hi, lo)]; med = lambda a: sorted(a)[len(a) // 2] if a else 0
total = med(sp); bad = 0
print(f'CONTRAST CHECK {mp4} — whole video {total:.0f} (target ≥ 110)')
for s in scenes:
    a, b = int(s['start'] * 4), max(int(s['start'] * 4) + 1, int(s['end'] * 4)); m = med(sp[a:b]); l, h = med(lo[a:b]), med(hi[a:b])
    why = 'no highlights → lighter sky, lit windows/moon, stronger key' if h < 150 else 'shadows lifted → rig.punch, darker ground' if l > 30 else 'low mid contrast → rig.punch'
    flag = f'FLAT ({why})' if m < 110 else 'ok'; bad += m < 110
    print(f"  scene {s['id']:>2} {s['start']:6.1f}–{s['end']:5.1f} s  spread {m:5.0f} (dark {l:3.0f} / bright {h:3.0f})  {flag}")
print('  RESULT:', 'OK' if total >= 110 else f'FLAT — fix {bad} scene(s) in the light before the full render'); sys.exit(0 if total >= 110 else 1)
