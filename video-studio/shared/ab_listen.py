#!/usr/bin/env python3
"""A video for the phone in which the user compares sounds by ear: python3 ab_listen.py <out.mp4> "Name=first.wav,second.wav[,third.wav]" ["Name 2=..."] [--labels=ALT,NEU]
Every sound is equally loud (so the louder one does not simply win), at most 8 s, with its number and letter big in the picture. Labels: neutral A, B, C unless given; a blind test is more honest. The user answers "1B, 2A"."""
import os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; L = next((a[9:].split(',') for a in sys.argv if a.startswith('--labels=')), list('ABCDEF')); R = 48000; C = ['#ffbe3c', '#5adcff', '#8cf08c', '#ff8cc8', '#d0a0ff', '#ffffff']
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; font = lambda z: ImageFont.truetype(F, z)
with tempfile.TemporaryDirectory() as t:
    lst = []
    for n, g in enumerate([a for a in sys.argv[2:] if not a.startswith('--')], 1):
        name, files = g.rsplit('=', 1)
        for i, f in enumerate(files.split(',')):
            a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-t', '8', '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); w = R // 10
            e = (a[:max(1, len(a) // w) * w] ** 2).mean(1); e = e[:len(e) // w * w].reshape(-1, w).mean(1) if len(e) >= w else np.array([e.mean()]); a = a * (.12 / np.sqrt(e[e >= e.max() * .05].mean() + 1e-12)); a = a * min(1, .89 / np.abs(a).max())   # loudness of the parts that sound
            k = f'{t}/{len(lst)}'; sf.write(k + '.wav', np.concatenate([np.zeros((R * 4 // 10, 2)), a, np.zeros((R * 7 // 10, 2))]), R); im = Image.new('RGB', (1080, 1080), '#0e101c'); D = ImageDraw.Draw(im); lab = L[i]
            z = 64
            while D.textlength(f'{n}. {name}', font=font(z)) > 1000 and z > 20: z -= 4
            D.text((540, 260), f'{n}. {name}', font=font(z), fill='white', anchor='mm'); D.text((540, 560), lab, font=font(320 if len(lab) < 3 else 150), fill=C[i], anchor='mm'); im.save(k + '.png')
            subprocess.run(['ffmpeg', '-v', 'error', '-loop', '1', '-i', k + '.png', '-i', k + '.wav', '-c:v', 'libx264', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-shortest', k + '.mp4'], check=True); lst.append(f"file '{k}.mp4'\n")
    open(t + '/l.txt', 'w').writelines(lst); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', t + '/l.txt', '-c', 'copy', '-movflags', '+faststart', out], check=True)
print(out, len(lst), 'sounds')
