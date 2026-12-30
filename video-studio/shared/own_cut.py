#!/usr/bin/env python3
"""own_cut.py <folder with the three videos> <out folder>: cuts the user's own phone recordings (2026-12-29, New Year bangers and snaps, free to use and to change) into clean pieces for sfx_lib/own.py.
The recordings and the pieces never go into this public repo; the cleaned pieces lie in the private vault (Assets/Eigene Toene/bausteine, FLAC). Without them the library still builds: own() then takes a recipe of the library instead.
Places with voices are left out on purpose. Every piece starts exactly at its hit, rumble of the phone is taken away, steady street noise is taken off, the blow at the start (flattened by the phone) is lifted again."""
import sys, os, glob, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, stft, istft
R = 48000
# name: (end of the video name, near second of the hit, length, fade out, lift of the first 9 ms in dB, second where only street noise is or None)
P = dict(
    bang1=('15630', 5.27, 1.62, .5, 9, None), bang2=('15630', 7.05, 1.15, .4, 9, None), bang3=('15630', 11.70, .88, .3, 8, None), bang4=('15630', 13.90, 1.50, .5, 8, None), bang5=('15630', 15.52, 1.45, .5, 9, None), bang6=('15630', 20.48, 2.30, .9, 9, None), bang7=('15630', 23.05, 1.08, .35, 8, None), bang8=('15630', 24.22, 1.10, .5, 9, None),
    snap1=('15625', .77, .34, .16, 5, 1.30), snap2=('15625', 2.72, .34, .16, 5, 1.30), snap3=('15625', 5.39, .085, .03, 5, 1.30), snap4=('15625', 5.69, .30, .14, 5, 1.30), snap5=('15625', 7.87, .34, .16, 5, 1.30), snap6=('15625', 9.86, .32, .15, 5, 1.30),
    tail1=('15627', .03, .82, .45, 0, None), whip1=('15627', 2.215, .62, .3, 5, None))
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2).astype(float)
def clean(x, noise):  # takes the steady part of the street away, band by band
    o = np.zeros_like(x)
    for c in range(2):
        N = np.abs(stft(noise[:, c], R, nperseg=1024, noverlap=768)[2]).mean(1)[:, None]; Z = stft(x[:, c], R, nperseg=1024, noverlap=768)[2]; g = np.clip(1 - 1.6 * N / (np.abs(Z) + 1e-9), .06, 1); y = istft(Z * g, R, nperseg=1024, noverlap=768)[1]; o[:, c] = np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
    return o
def main(src, out):
    os.makedirs(out, exist_ok=True); V = {}; hp = butter(4, 42, 'hp', fs=R, output='sos')
    for n, (v, t, sec, fade, lift, quiet) in P.items():
        if v not in V: V[v] = load(glob.glob(os.path.join(src, f'*{v}.mp4'))[0])
        x = V[v]; a, b = int((t - .06) * R), int((t + .07) * R); m = np.abs(sosfiltfilt(butter(2, 900, 'hp', fs=R, output='sos'), x[max(0, a):b].mean(1))); i = max(0, a) + int(np.argmax(m > .35 * m.max())); i = max(0, i - int(.0012 * R)); y = x[i:i + int((sec + .1) * R)].copy(); y = np.pad(y, ((2048, 0), (0, 0)))
        if quiet: y = clean(y, x[int(quiet * R):int((quiet + .45) * R)])
        y = sosfiltfilt(hp, y, axis=0)[2048:2048 + int(sec * R)]; k = np.arange(len(y)) / R; y *= (10 ** (lift / 20 * np.exp(-(k / .009) ** 2)) * np.clip(k / .0008, 0, 1) * np.clip((sec - k) / fade, 0, 1) ** 1.6)[:, None]; y *= .89 / np.abs(y).max(); sf.write(f'{out}/{n}.wav', y, R, subtype='PCM_24')
        d = 20 * np.log10(np.sqrt((y.reshape(-1, 2) ** 2).mean()) + 1e-9); q = 20 * np.log10(np.sqrt((y[-int(.05 * R) - int(.02 * R):-int(.02 * R)] ** 2).mean()) + 1e-9); print(f'{n}: from {i / R:.3f} s, {sec} s, rms {d:.1f} dB, end {q:.0f} dB, L/R {np.corrcoef(y.T)[0, 1]:.2f}')
def find(p):       # own_cut.py find new.mp4: lists every single hit of a new video, so that good ones get a line in P (listen for voices first: a piece with a voice is never used)
    x = load(p); m = np.abs(sosfiltfilt(butter(2, 300, 'hp', fs=R, output='sos'), x.mean(1))); k = 240; e = m[:len(m) // k * k].reshape(-1, k).max(1); e = 20 * np.log10(e / e.max() + 1e-6); last = -99
    for i in range(8, len(e)):
        t = i * k / R
        if e[i] > -26 and e[i] - np.median(e[i - 8:i]) > 12 and t - last > .12:
            end = next((j for j in range(i + 4, len(e)) if e[j:j + 10].max() < e[i:i + 4].max() - 26), len(e)); nxt = next((j for j in range(i + 24, end) if e[j] - np.median(e[j - 8:j]) > 12), None); clip = (np.abs(x[int(t * R):int((t + .05) * R)]) > .985).mean()
            print(f"{t:7.2f} s  {e[i:i + 4].max():4.0f} dB  dies away in {(end - i) * k / R:4.2f} s" + (f"  next hit after {(nxt - i) * k / R:.2f} s" if nxt else '  alone') + ('  flattened by the phone' if clip > .01 else '')); last = t
if __name__ == '__main__': find(sys.argv[2]) if sys.argv[1:2] == ['find'] else main(*sys.argv[1:3])
