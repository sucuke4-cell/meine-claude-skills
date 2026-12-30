#!/usr/bin/env python3
"""Shows an effect once at normal speed and then its best moments in slow motion, the sound slowed with it.
  python3 film_slow.py <film.mp4> <out.mp4> <from-to> [<from-to> ...] [--speed .5] [--text "SLOW MOTION"]      e.g. 1.1-2.6 4.0-4.8
A film with 60 pictures a second stays smooth at .5; with 30 use nothing slower."""
import json, subprocess, sys
a = sys.argv[1:]
def opt(k, v):
    if k not in a: return v
    i = a.index(k); x = a[i + 1]; del a[i:i + 2]; return x
sp = float(opt('--speed', '.5')); text = opt('--text', 'SLOW MOTION').replace("'", '').replace(':', ' '); src, out, *P = a
st = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', src], capture_output=True, text=True, check=True).stdout)['streams']; v = next(s for s in st if s['codec_type'] == 'video'); snd = any(s['codec_type'] == 'audio' for s in st); n, d = map(int, v['r_frame_rate'].split('/')); fps = min(60, n / d)
F = [f'[0:v]fps={fps},setpts=PTS-STARTPTS[v0]'] + ([f'[0:a]aresample=48000,asetpts=PTS-STARTPTS[a0]'] if snd else [])
for i, p in enumerate(P, 1):
    s, e = map(float, p.split('-')); L = (e - s) / sp
    F.append(f"[0:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp},fps={fps},drawtext=text='{text}':fontcolor=white:borderw=4:bordercolor=black@.7:fontsize=h/22:x=(w-tw)/2:y=h*.06[v{i}]")
    if snd: F.append(f'[0:a]aresample=48000,atrim={s}:{e},asetpts=PTS-STARTPTS,asetrate={int(48000 * sp)},aresample=48000,volume=.6,afade=t=in:d=0.05,afade=t=out:st={max(0, L - .15)}:d=0.15[a{i}]')
N = len(P) + 1; F.append(''.join(f'[v{i}]' + (f'[a{i}]' if snd else '') for i in range(N)) + f'concat=n={N}:v=1:a={int(snd)}[v]' + ('[a]' if snd else ''))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', ';'.join(F), '-map', '[v]'] + (['-map', '[a]', '-c:a', 'aac', '-b:a', '192k'] if snd else []) + ['-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
print(out, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip(), 's')
