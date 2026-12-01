#!/usr/bin/env python3
"""breakdown.py <video.mp4> <out_dir> [--thresh 5] [--debounce 12] — turn a REFERENCE video (a screen recording the user sends,
or one of our own finished videos) into a map you can build from (skill: video-reference-analyst / storytime-comedy, 2026-12-01).
Idea adapted from huashu-art-motion scripts/analyze/breakdown.py (MIT, © alchaincyf); rewritten (numpy + PIL + ffmpeg).

Writes into out_dir:
  sheet_XX.jpg   contact sheets at 4 fps (30 frames each, labelled with seconds)
  cuts.json      cut times + shot lengths + average shot length (ASL) + a beat-grid fit (are cuts on a musical grid? → BPM)
  keyframes.jpg  the last frame of every shot (3 frames before the next cut) = the "reference frame" of each shot
  motion.json    per shot: share of the shot where the picture is still (< 2 grey levels) — storytime = mostly still, snap, still
Thresholds: still shot diff < 2, cuts 10–40; default threshold 5, debounce 12 frames — adjust per video.
Use: measure what a successful channel does (cut rhythm, holds, joke pauses) instead of guessing; NEVER copy its characters or shots."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
args = [a for a in sys.argv[1:] if not a.startswith('--')]; video, out = args[0], Path(args[1]); out.mkdir(parents=True, exist_ok=True)
opt = lambda k, dflt: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else dflt
TH, DEB = opt('--thresh', 5), int(opt('--debounce', 12))
s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', video], capture_output=True, text=True).stdout)['streams'][0]
n_, d_ = s['r_frame_rate'].split('/'); FPS = float(n_) / float(d_); W, H = s['width'], s['height']
def frames(w, h, fmt):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', fmt, '-'], capture_output=True).stdout
    c = 3 if fmt == 'rgb24' else 1; a = np.frombuffer(raw, np.uint8); return a.reshape(-1, h, w, c) if c == 3 else a.reshape(-1, h, w)
sw, sh = (108, 192) if H > W else (192, 108)
g = frames(sw, sh, 'gray').astype(np.float32); d = np.abs(np.diff(g, axis=0)).mean((1, 2))
cuts = []
for i in range(1, len(d)):
    if d[i] > TH and d[i - 1] <= TH and (not cuts or i - cuts[-1] > DEB): cuts.append(i)
bounds = [0] + cuts + [len(g)]; shots = [(bounds[k], bounds[k + 1]) for k in range(len(bounds) - 1)]
lens = [(b - a) / FPS for a, b in shots]
grid = None
if len(cuts) >= 4:   # biggest step where >= 80 % of cuts sit on t0 + k·step (±1.5 frames)
    S = np.array(cuts, float); best = None
    for step in np.arange(max(8.0, 0.3 * FPS), np.diff(S).max() + 0.01, 0.05):   # a 'grid' finer than 0.3 s fits any cut list = noise
        for t0 in S[:3]:
            k = np.round((S - t0) / step); res = S - (t0 + k * step); inl = np.abs(res) <= 1.5
            if inl.mean() >= 0.8 and (best is None or step > best[0]): best = (step, t0)
    if best: grid = {'step_frames': round(float(best[0]), 2), 'bpm_if_eighth': round(float(60 * FPS / best[0] / 2), 1), 'bpm_if_quarter': round(float(60 * FPS / best[0]), 1)}
motion = [{'shot': k, 'start_s': round(a / FPS, 2), 'len_s': round((b - a) / FPS, 2), 'still_share': round(float((d[a:max(a + 1, b - 1)] < 2).mean()), 2)} for k, (a, b) in enumerate(shots)]
json.dump({'fps': FPS, 'size': [W, H], 'cuts_s': [round(c / FPS, 3) for c in cuts], 'shot_lengths_s': [round(x, 2) for x in lens],
           'ASL_s': round(float(np.mean(lens)), 2), 'median_shot_s': round(float(np.median(lens)), 2), 'still_share_total': round(float((d < 2).mean()), 2), 'beat_grid': grid},
          open(out / 'cuts.json', 'w'), indent=1)
json.dump(motion, open(out / 'motion.json', 'w'), indent=1)
tw, th = (135, 240) if H > W else (240, 135); rgb = frames(tw, th, 'rgb24'); step = max(1, int(round(FPS / 4)))
idx = list(range(0, len(rgb), step))
for p in range(0, len(idx), 30):
    chunk = idx[p:p + 30]; cols = 10 if H > W else 6; rows = (len(chunk) + cols - 1) // cols; im = Image.new('RGB', (cols * tw, rows * th)); dr = ImageDraw.Draw(im)
    for j, fi in enumerate(chunk): x, y = (j % cols) * tw, (j // cols) * th; im.paste(Image.fromarray(rgb[fi]), (x, y)); dr.text((x + 3, y + 3), f'{fi / FPS:.2f}s', fill=(255, 230, 0))
    im.save(out / f'sheet_{p // 30:02d}.jpg', quality=85)
keys = [max(a, b - 3) for a, b in shots]; cols = min(8, len(keys)); rows = (len(keys) + cols - 1) // cols
im = Image.new('RGB', (cols * tw, rows * th)); dr = ImageDraw.Draw(im)
for j, fi in enumerate(keys): x, y = (j % cols) * tw, (j // cols) * th; im.paste(Image.fromarray(rgb[min(fi, len(rgb) - 1)]), (x, y)); dr.text((x + 3, y + 3), f'#{j} {lens[j]:.1f}s', fill=(255, 230, 0))
im.save(out / 'keyframes.jpg', quality=85)
print(f'BREAKDOWN {video}: {len(shots)} shots · ASL {np.mean(lens):.2f}s (median {np.median(lens):.2f}s) · still {float((d < 2).mean()):.0%} of frames · grid {grid} → {out}')
