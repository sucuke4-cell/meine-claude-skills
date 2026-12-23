#!/usr/bin/env python3
"""action_check.py <video.mp4> - measures an action film without words (skill wordless-action-film): cuts, longest shot, impact frames,
movement per 10 s, quiet/loud contrast, light worlds. Targets come from three measured reference films (84-90 s, 2026-12-23).
Prints the numbers and warns; it does not judge the story."""
import subprocess, sys, json, numpy as np
v = sys.argv[1]; W, H = 160, 90
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', v], capture_output=True, text=True, check=True).stdout)['streams'][0]
if pr['height'] > pr['width']: W, H = H, W
a, b = pr['r_frame_rate'].split('/'); fps = float(a) / float(b)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
f = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); N = len(f); g = f.astype(np.float32).mean(3); d = np.r_[0, np.abs(np.diff(g, axis=0)).mean((1, 2))]; dur = N / fps; k = max(1, round(fps / 30))
# impact frames: flat colours only (few distinct tones), a very short island between two hard jumps
tones = np.array([len(np.unique((x // 24).reshape(-1, 3), axis=0)) for x in f]); flat = tones < np.median(tones) * .45; hits = []; i = 1
while i < N - 1:
    if flat[i] and d[i] > 35:
        j = i
        while j < N and j - i < .25 * fps and flat[j]: j += 1
        if j - i <= .2 * fps: hits.append((i / fps, j - i))
        i = j
    i += 1
near = lambda i: any(-2 * k <= i - h * fps <= n + 2 * k for h, n in hits); cuts = []
for i in range(4, N - 5):
    loc = np.median(np.r_[d[max(1, i - 8):i - 1], d[i + 2:i + 9]])
    if d[i] > 9 and d[i] > 3.2 * loc + 4 and np.abs(g[i - 2] - g[min(N - 1, i + 2)]).mean() > 10 and not near(i) and (not cuts or i - cuts[-1] > .11 * fps): cuts.append(i)
L = np.diff([0] + cuts + [N]) / fps; m = d * fps / 60
print(f'{v}: {dur:.1f} s, {fps:.0f} fps | {len(cuts)} cuts, average shot {L.mean():.2f} s, median {np.median(L):.2f}, longest {L.max():.1f}')
print('impact frames at', [f'{t:.2f}s ({n} pictures)' for t, n in hits] or 'none')
sec = [m[int(s * fps):int((s + 5) * fps)].mean() for s in range(0, max(1, int(dur) - 2), 5)]; print('movement per 5 s:', ' '.join(f'{x:.1f}' for x in sec))
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout; y = np.frombuffer(r, np.float32); warn = []
if len(y) > 16000: q = [20 * np.log10(np.sqrt((y[i:i + 16000] ** 2).mean()) + 1e-6) for i in range(0, len(y) - 8000, 16000)]; print('loudness per second:', ' '.join(f'{x:.0f}' for x in q)); warn += ['sound has no contrast: loud and quiet seconds differ by less than 12 dB'] if max(q) - min(q) < 12 else []
else: warn.append('no sound')
if dur >= 40:
    rgb = np.array([f[int(s * fps):int((s + 5) * fps)].mean((0, 1, 2)) for s in range(0, int(dur) - 4, 5)]); wb = rgb[:, 0] - rgb[:, 2]; print('warm(+)/cold(-) per 5 s:', ' '.join(f'{x:.0f}' for x in wb))
    if not 1.0 <= L.mean() <= 2.6: warn.append(f'average shot {L.mean():.2f} s, references 1.4-2.2')
    if not 2 <= len(hits) <= 9: warn.append(f'{len(hits)} impact frames, references 2-6')
    if max(sec) < 2.2 * min(sec): warn.append('no quiet-loud wave: fastest part should move at least 2.2x as much as the calmest')
    if wb.max() - wb.min() < 25: warn.append('the light hardly changes: the references turn warm -> cold -> warm')
    if sec[0] > 1.6 * np.mean(sec): warn.append('starts at full speed: the references begin calm')
if (d[int(.5 * fps):int((dur - .7) * fps)] < .02).mean() > .03: warn.append('frozen pictures')
print('\n'.join('WARN ' + w for w in warn) or 'all targets met')
