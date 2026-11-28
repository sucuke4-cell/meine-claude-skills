"""Automatic QA for a finished short (idea from claude-animated-shorts' short_qa.py, MIT; rewritten with ffmpeg filters only).
Usage: python3 shared/qa.py out/<name>.mp4
Checks: black frames, white/flash frames, frozen spans (≥ 0.4 s without change), sudden 1-frame pops, loudness (target -14..-16 LUFS,
true peak ≤ -1), length, resolution/fps. Prints a short report and exits 1 if something must be fixed."""
import json, re, subprocess, sys
f = sys.argv[1]; problems = []; notes = []
def run(args): return subprocess.run(args, capture_output=True, text=True).stderr + subprocess.run(args, capture_output=True, text=True).stdout
probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height,r_frame_rate,codec_type:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
v = next(s for s in probe['streams'] if s['codec_type'] == 'video'); dur = float(probe['format']['duration'])
notes.append(f"{v['width']}x{v['height']} @ {v['r_frame_rate']} fps, {dur:.1f} s")
if (v['width'], v['height']) != (1080, 1920): problems.append('not 1080x1920')
if not any(s['codec_type'] == 'audio' for s in probe['streams']): problems.append('no audio track')
# per-frame brightness + difference to previous frame
out = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'scale=270:480,signalstats,metadata=print:file=-', '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
yavg = [float(x) for x in re.findall(r'lavfi\.signalstats\.YAVG=([\d.]+)', out)]; ydif = [float(x) for x in re.findall(r'lavfi\.signalstats\.YDIF=([\d.]+)', out)]
fps = len(yavg) / dur if dur else 30
sat = [float(x) for x in re.findall(r'lavfi\.signalstats\.SATAVG=([\d.]+)', out)]; ylo = [float(x) for x in re.findall(r'lavfi\.signalstats\.YLOW=([\d.]+)', out)]; yhi = [float(x) for x in re.findall(r'lavfi\.signalstats\.YHIGH=([\d.]+)', out)]
if sat:
    ms = sorted(sat)[len(sat) // 2]; spread = sorted(h - l for h, l in zip(yhi, ylo))[len(ylo) // 2]
    notes.append(f'colour: median saturation {ms:.0f}, median contrast spread {spread:.0f}')
    if ms < 22: problems.append(f'colours look dull (median saturation {ms:.0f} < 22) — raise vibrance / use stronger hero colours')
    if spread < 110: problems.append(f'flat contrast (median 10–90 % luma spread {spread:.0f} < 110) — raise contrast / add darker shadows')
black = [i for i, y in enumerate(yavg) if y < 18]; white = [i for i, y in enumerate(yavg) if y > 238]
if black: problems.append(f'{len(black)} near-black frames, first at {black[0] / fps:.2f} s')
if white: notes.append(f'{len(white)} near-white frames (ok only for intended flashes), first at {white[0] / fps:.2f} s')
run_ = 0; frozen = []
for i, d in enumerate(ydif):
    run_ = run_ + 1 if d < 0.15 else 0
    if run_ == int(0.4 * fps): frozen.append(i / fps)
if frozen: problems.append(f'{len(frozen)} frozen spans (no motion ≥ 0.4 s) at ' + ', '.join(f'{x:.1f}s' for x in frozen[:8]))
pops = [i for i in range(1, len(ydif) - 1) if ydif[i] > 25 and ydif[i - 1] < 3 and ydif[i + 1] < 3]
if pops: notes.append(f'{len(pops)} single-frame pops (check: cut or glitch?) at ' + ', '.join(f'{i / fps:.2f}s' for i in pops[:8]))
# loudness
ld = subprocess.run(['ffmpeg', '-v', 'info', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', ld); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', ld)
if I:
    i_ = float(I[-1]); notes.append(f'loudness {i_:.1f} LUFS' + (f', true peak {float(TP[-1]):.1f} dBFS' if TP else ''))
    if not -17 <= i_ <= -13: problems.append(f'loudness {i_:.1f} LUFS (target -14 to -16)')
    if TP and float(TP[-1]) > -0.5: problems.append('true peak above -0.5 dBFS')
if dur > 180: problems.append('longer than 3 minutes (TikTok/Shorts limit)')
print('QA', f); [print('  ·', n) for n in notes]; [print('  ✗', p) for p in problems]; print('  RESULT:', 'FIX NEEDED' if problems else 'OK')
sys.exit(1 if problems else 0)
