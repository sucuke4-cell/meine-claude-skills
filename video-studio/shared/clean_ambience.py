#!/usr/bin/env python3
"""clean_ambience.py — get a usable rain / fire bed out of a recording that has MUSIC in it (skill sleep-loop-studio, 2026-12-02).
NO spectral masking (HPSS / peak clipping made a "phone with water inside" sound — user feedback 2026-12-02).
Instead: 1) measure in which bands the music lives (band_tonal: max/median of the spectrum; ~1–3 = pure noise),
2) keep the REAL recording only above the cut where it is pure noise (zero-phase high-pass, untouched),
3) add a soft low "body" of filtered noise that follows the loudness curve of the real band (so gusts/crackles stay natural).
Usage: python3 shared/clean_ambience.py in.mp3 out.wav --kind rain|fire [--cut 2800] [--check]
  --check prints the music content per band and exits (pick --cut where values drop to ~1–3).
Then: ambience.py loop.wav --len 0 --real out.wav:1.0  (loop-safe) and mix it under the music with sleep_assemble.sh.
"""
import argparse, numpy as np, soundfile as sf, librosa
from scipy.signal import butter, sosfiltfilt

SR = 44100
PRESET = {'rain': dict(cut=2800, lo=300, hi=2800, gain=1.3, tilt=1800, ms=80), 'fire': dict(cut=2600, lo=60, hi=1500, gain=1.6, tilt=500, ms=80)}
hp = lambda x, f: sosfiltfilt(butter(8, f, 'highpass', fs=SR, output='sos'), x)
lp = lambda x, f, o=4: sosfiltfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfiltfilt(butter(4, [a, b], 'bandpass', fs=SR, output='sos'), x)

def band_tonal(x, lo, hi):
    c = np.abs(librosa.stft(x[:SR * 50], n_fft=8192)).mean(1); a, b = int(lo / SR * 8192), int(hi / SR * 8192); s = c[a:b]; return float(np.max(s) / np.median(s))

def main():
    a = argparse.ArgumentParser(); a.add_argument('inp'); a.add_argument('out'); a.add_argument('--kind', default='rain', choices=list(PRESET)); a.add_argument('--cut', type=float); a.add_argument('--check', action='store_true')
    o = a.parse_args(); P = dict(PRESET[o.kind]); P['cut'] = o.cut or P['cut']
    y, _ = librosa.load(o.inp, sr=SR, mono=True)
    if o.check:
        print('music content per band (1–3 = noise only):', ' '.join(f'{lo}-{hi}:{band_tonal(y, lo, hi):.1f}' for lo, hi in ((100, 1000), (1000, 2500), (2500, 4000), (4000, 8000), (8000, 14000)))); return
    hi = hp(y, P['cut'])
    k = int(SR * P['ms'] / 1000); e = np.sqrt(np.convolve(hi ** 2, np.ones(k) / k, mode='same')); e = (e / (e.mean() + 1e-9)) ** 0.6
    body = lp(bp(np.random.default_rng(5).standard_normal(len(y)), P['lo'], P['hi']), P['tilt'], 1)
    body = body / np.sqrt(np.mean(body ** 2)) * np.sqrt(np.mean(hi ** 2)) * P['gain'] * e
    out = hi + body; sf.write(o.out, out / np.max(np.abs(out)) * 0.8, SR); print('wrote', o.out, f'{len(out) / SR:.0f} s', f"(real above {P['cut']:.0f} Hz)")

if __name__ == '__main__': main()
