"""Readability check against too-dark videos/stills (skill: creature-craft / glitch-guard).
usage: python3 shared/bright_check.py <video.mp4 | stills_dir>
Per second: mean luma of the frame and of its centre (where the subject is). Night may look dark overall,
but the CENTRE (faces, creatures) must stay readable. A second is flagged when its centre mean < 55 (0-255) or the whole frame < 40.
FAIL when the average frame luma < 60 or more than 30 % of the seconds are flagged
(calibrated: rider1 46 / yaga1 29 = too dark, fish1 86 / garden1 82 = fine). Prints the seconds to fix (brighten: moon key light, warm practicals, rim, fill near camera)."""
import sys, os, subprocess, json
import numpy as np
def frames(src):
    if os.path.isdir(src):
        for f in sorted(os.listdir(src)):
            if f.endswith('.jpg'): yield f, os.path.join(src, f)
    else:
        tmp = '/tmp/_bright'; os.makedirs(tmp, exist_ok=True); [os.remove(os.path.join(tmp, f)) for f in os.listdir(tmp)]
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', 'fps=1,scale=270:480', os.path.join(tmp, '%04d.jpg')], check=True)
        for f in sorted(os.listdir(tmp)): yield f"{int(f[:4]) - 1}s", os.path.join(tmp, f)
from PIL import Image
bad = []; rows = []
for name, path in frames(sys.argv[1]):
    a = np.asarray(Image.open(path).convert('L'), dtype=np.float32); h, w = a.shape
    full = a.mean(); centre = a[int(h * 0.25):int(h * 0.75), int(w * 0.2):int(w * 0.8)].mean(); rows.append((name, full, centre))
    if centre < 55 or full < 40: bad.append(name)
for n, f, c in rows: print(f"  {n:>8}  frame {f:5.1f}  centre {c:5.1f}{'   <-- too dark' if n in bad else ''}")
avg = sum(r[1] for r in rows) / max(1, len(rows)); share = len(bad) / max(1, len(rows))
print(f"average frame luma {avg:.0f} (min 60), dark seconds {len(bad)}/{len(rows)} ({share:.0%}, max 30 %)")
print('RESULT: ' + ('OK' if avg >= 60 and share <= 0.3 else 'TOO DARK — brighten (dark seconds: ' + ', '.join(bad[:20]) + ')'))
