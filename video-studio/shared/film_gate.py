#!/usr/bin/env python3
"""film_gate.py <video.mp4> — "does it feel like a slideshow?" gate for a finished short (skill: storytime-comedy, 2026-12-01).
Idea and thresholds adapted from huashu-art-motion scripts/film_gate.py (MIT, © alchaincyf); rewritten with numpy + ffmpeg only.

Three checks (12 fps, 320 px wide greyscale, caption band at the bottom masked):
 1. FAST-MOTION SHARE — share of frame pairs INSIDE shots whose mean grey difference is >= 9 (cuts excluded).
    < 0.035 RED (reads like a slideshow / PowerPoint), < 0.06 YELLOW. (Their calibration: liked films >= 0.068, rejected <= 0.021.)
    Note: storytime comedy is "snap → hold" — long holds are FINE; this only catches films that almost never move fast.
 2. EMPTY MIDDLE — frames with almost no edges (< 0.2 % of pixels with gradient > 24), first/last 0.5 s and cuts excluded;
    a run >= 0.3 s is RED (an empty, flat frame in the middle of the video). Edge-based, so dark night shots with detail pass.
 3. BLUE/PURPLE SHARE — frames where >= 30 % of pixels are blue-violet (hue 225–300°, sat >= 0.30): the "AI slop gradient" look.
    >= 0.30 RED, >= 0.12 YELLOW. Use --allow-blue "reason" for stories that really need it (night sky, magic).
Exit code 2 on RED, else 0."""
import json, subprocess, sys
import numpy as np
args = [a for a in sys.argv[1:] if not a.startswith('--')]; path = args[0]; allow_blue = '--allow-blue' in sys.argv
FPS, W = 12, 320
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', path], capture_output=True, text=True).stdout)['streams'][0]
H = int(round(W * pr['height'] / pr['width'] / 2)) * 2; vert = pr['height'] > pr['width']
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
rgb = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); N = len(rgb)
band = int(H * (0.18 if vert else 0.15)); g = rgb[:, :H - band].mean(-1)            # mask the caption band
d = np.abs(np.diff(g, axis=0)).mean((1, 2))                                          # mean grey difference per frame pair
med = np.median(d) if len(d) else 0
cut = (d >= max(8.0, 3 * med + 2))                                                    # cut-like jumps (excluded from both checks)
near_cut = np.zeros(N, bool)
for i in np.nonzero(cut)[0]: near_cut[max(0, i - 1):i + 3] = True
inside = ~cut
fast = float(((d >= 9) & inside).sum() / max(1, inside.sum()))
gx = np.abs(np.diff(g, axis=2))[:, :-1, :]; gy = np.abs(np.diff(g, axis=1))[:, :, :-1]; edge = ((np.maximum(gx, gy) > 24).mean((1, 2)))
blank = (edge < 0.002) & ~near_cut; edge_s = int(0.5 * FPS); blank[:edge_s] = False; blank[-edge_s:] = False
runs, s = [], None
for i, b in enumerate(list(blank) + [False]):
    if b and s is None: s = i
    if not b and s is not None:
        if (i - s) / FPS >= 0.3: runs.append((round(s / FPS, 2), round(i / FPS, 2)))
        s = None
mx = rgb.max(-1) / 255; mn = rgb.min(-1) / 255; dl = mx - mn + 1e-6; r, gg, b = rgb[..., 0] / 255, rgb[..., 1] / 255, rgb[..., 2] / 255
hue = np.where(mx == r, (gg - b) / dl % 6, np.where(mx == gg, (b - r) / dl + 2, (r - gg) / dl + 4)) * 60; sat = dl / (mx + 1e-6)
bp = ((hue >= 225) & (hue <= 300) & (sat >= 0.30) & (mx >= 0.06) & (mx <= 0.9)).mean((1, 2)) >= 0.30; blue = float(bp.mean())
red, yellow = [], []
(red if fast < 0.035 else yellow if fast < 0.06 else []).append(f'fast-motion share {fast:.3f} (red < 0.035, yellow < 0.06) — almost nothing moves fast: add snappy pose changes, whips, hits')
if runs: red.append(f'empty flat frames in the middle: ' + ', '.join(f'{a}–{b}s' for a, b in runs) + ' — fill the frame (background, character, sticker)')
if blue >= 0.12: (yellow if (blue < 0.30 or allow_blue) else red).append(f'blue/purple frames {blue:.2f} (yellow >= 0.12, red >= 0.30) — the "AI gradient" look; change the sky/grade' + (' [allowed]' if allow_blue else ''))
print(f'FILM GATE {path}: {N / FPS:.1f}s · fast-motion {fast:.3f} · empty runs {len(runs)} · blue/purple {blue:.2f}')
for m in red: print('  ✗ RED   ', m)
for m in yellow: print('  ! YELLOW', m)
print('  RESULT:', 'RED — fix before upload' if red else 'YELLOW — look at it' if yellow else 'GREEN'); sys.exit(2 if red else 0)
