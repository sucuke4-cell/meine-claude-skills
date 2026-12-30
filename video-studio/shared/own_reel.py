#!/usr/bin/env python3
"""own_reel.py <folder with the pieces> <folder with the finished wavs> <out.mp4>: vertical listening video: the user's own recordings first, then "same hit, dry / in your street", then every finished sound with its picture."""
import sys, os, glob, subprocess, numpy as np, soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import stft
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); W, H, FPS, R = 1080, 1920, 30, 48000
F = lambda s, b='Bold': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{b}.otf', s)
USE = dict(cannon_shot='big guns, tanks', thunder_near='lightning beside you', thunder_far='storm behind the hills', meteor_hit='falling star, final blow', bomb_buried='mine under the ground', fist_giant='boss punch', stomp_echo='giant foot', gate_burst='door kicked open', rock_split='breaking stone', shield_shatter='shield of light breaks', rail_shot='charged energy shot', spark_short='torn cable, stun', whip_wave='whip, fast cut', barrage='combo with a last hit', reverse_burst='time magic', firework='win, celebration')
def st2(y): return y if y.ndim == 2 else np.stack([y, y], 1)
def items(own, fin):
    L = []; rd = lambda p: st2(sf.read(p, always_2d=True)[0])
    for n, t in (('bang2', 'your bang'), ('snap5', 'your snap'), ('whip1', 'your whip')): y = rd(glob.glob(f'{own}/{n}.*')[0]); L.append(('YOUR RECORDINGS', t, 'recorded by you', y[:int(1.5 * R)] / np.abs(y).max() * .5, (120, 226, 245)))
    from sfx_lib.base import blast; from sfx_lib.own import place
    d = blast(1.1, 13000, 4000, 900, 220, .6, 14, 60); d = d / np.abs(d).max() * .42; L += [('WHAT I LEARNED', 'built hit', 'dry, from the computer', d, (150, 158, 190)), ('WHAT I LEARNED', 'same hit', 'now in your street', (lambda p: p[:int(2 * R)] / np.abs(p).max() * .45)(place(d, 0, -7, 2.2)), (255, 190, 96))]
    for n, u in USE.items(): y = rd(f'{fin}/{n}_1.wav'); L.append(('16 NEW SOUNDS', n.replace('_', ' '), u, y[:int(4.2 * R)], (196, 160, 255)))
    return L
def pic(y, col):       # spectrum as a picture, deep tones at the bottom
    f, t, Z = stft(y.mean(1), R, nperseg=1024, noverlap=768); D = 20 * np.log10(np.abs(Z) + 1e-7); D -= D.max(); w, h = 960, 700; g = np.geomspace(45, 16000, h)[::-1]; x = np.linspace(0, len(t) - 1, w); k = np.interp(g, f, np.arange(len(f))); a = k.astype(int); q = (k - a)[:, None]; E = D[a] * (1 - q) + D[np.minimum(a + 1, len(f) - 1)] * q
    E = E[:, x.astype(int)]; v = np.clip((E + 68) / 68, 0, 1)[..., None]; c = np.array(col); return ((np.array((13, 14, 28)) * (1 - v) + c * v) * (1 - v ** 4) + np.array((255, 250, 240)) * v ** 4).clip(0, 255).astype('uint8')
def draw(a):
    out, i0, n, k, total, (head, name, use, y, col), gap = a; P = pic(y, col); dim = (P * .28 + np.array((9, 10, 22)) * .72).astype('uint8'); L = len(y) / R; m = np.abs(y).max(1); e = np.array([m[int(j / 160 * len(m)):int((j + 1) / 160 * len(m))].max() for j in range(160)]); e = e / e.max()
    for j in range(n):
        t = j / FPS; q = min(t / L, 1); im = Image.new('RGB', (W, H), (9, 10, 22)); d = ImageDraw.Draw(im); d.text((60, 170), head, font=F(40), fill=col); d.text((W - 60, 170), f'{k + 1} / {total}', font=F(40, 'Medium'), fill=(140, 146, 172), anchor='ra'); d.text((56, 250), name.upper(), font=F(92 if len(name) < 15 else 80), fill=(255, 255, 255)); d.text((60, 372), use, font=F(46, 'Medium'), fill=(188, 194, 216))
        p = dim.copy(); c = int(q * 960); p[:, :c] = P[:, :c]; im.paste(Image.fromarray(p), (60, 520))
        if q < 1: d.line((60 + c, 505, 60 + c, 1235), fill=(255, 255, 255), width=4)
        for s in range(160): z = 6 + e[s] * 130; x = 60 + s * 6; d.rectangle((x, 1420 - z, x + 3, 1420 + z), fill=col if s / 160 <= q else (52, 57, 84))
        im.save(f'{out}/{i0 + j:05d}.jpg', quality=93)
def main(own, fin, mp4):
    os.environ.setdefault('SFX_OWN', own); L = items(own, fin); d = mp4 + '_frames'; os.makedirs(d, exist_ok=True); J = []; A = []; i = 0
    for k, it in enumerate(L):
        n = int(np.ceil((len(it[3]) / R + .35) * FPS)); J.append((d, i, n, k, len(L), it, 0)); y = np.zeros((int(n / FPS * R), 2)); y[:len(it[3])] = it[3]; c = min(len(it[3]), int(.25 * R)); y[len(it[3]) - c:len(it[3])] *= np.linspace(1, 0, c)[:, None]; A.append(y); i += n
    with Pool(os.cpu_count()) as P: P.map(draw, J, chunksize=1)
    y = np.concatenate(A); sf.write(mp4 + '.wav', y * min(1, .84 / np.abs(y).max()), R); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d + '/%05d.jpg', '-i', mp4 + '.wav', '-frames:v', str(i), '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', mp4], check=True); print(f'{i / FPS:.1f} s')
if __name__ == '__main__': main(*sys.argv[1:4])
