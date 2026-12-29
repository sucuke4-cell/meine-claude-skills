#!/usr/bin/env python3
"""Measures finished sounds for a layered player: when does it land, how loud is it, how long does it ring.

    takes.py hit.wav more/*.ogg            table          takes.py --luau *.ogg      lines for a Luau table (put the asset id in after the upload)
    takes.py --test

hit  = seconds from the start of the file to the moment it lands: the first time the level (5 ms) comes within 3 dB of the loudest moment of its first blow.
loud = loudest 50 ms as RMS, 0 to 1. A player divides by it, so "-12 dB" means the same for every file.
second = a second blow in the same file (cut before it). late = silence in front: cut it off or the sound comes late.
Why: layers of one sound must land in the same moment. 20 ms apart one hears two sounds. Needs numpy and ffmpeg."""
import sys, os, subprocess, argparse
import numpy as np
SR = 48000


def load(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: raise SystemExit(f'{f}: {r.stderr.decode()[:200]}')
    return np.frombuffer(r.stdout, np.float32)


def rms(a, sec):
    n = max(1, int(SR * sec)); c = np.concatenate([[0.], np.cumsum(a.astype(np.float64) ** 2)]); return np.sqrt(np.maximum(c[n:] - c[:-n], 0) / n) if len(a) >= n else np.array([np.sqrt((a ** 2).mean())])


def measure(a):
    fast, slow = rms(a, .005), rms(a, .05); top = fast.max()
    if top < 1e-5: return None
    first = int(np.argmax(fast > top * 10 ** (-9 / 20))); blow = fast[first:first + int(.12 * SR)]; hit = first + int(np.argmax(blow > blow.max() * 10 ** (-3 / 20))) + int(.0025 * SR)
    ring = np.nonzero(slow > slow.max() * 10 ** (-40 / 20))[0]; end = (ring[-1] if len(ring) else len(a)) / SR + .05
    # a second blow: the level falls 10 dB under the first and climbs back to within 6 dB
    s = slow[max(0, hit - int(.025 * SR)):]; under = np.nonzero(s < s[:int(.1 * SR)].max() * 10 ** (-10 / 20))[0]; again = None
    if len(under): t = s[under[0]:]; up = np.nonzero(t > s[:int(.1 * SR)].max() * .5)[0]; again = (hit + under[0] + up[0]) / SR if len(up) else None
    return {'hit': round(hit / SR, 3), 'loud': round(float(slow.max()), 3), 'end': round(end, 2), 'second': None if again is None else round(again, 2), 'late': round(int(np.argmax(fast > top * .01)) / SR, 3)}


def test():
    t = np.arange(SR * 2) / SR; rng = np.random.default_rng(1); noise = rng.normal(size=len(t)).astype(np.float32); bang = lambda at, g=.3: g * noise * np.where(t >= at, np.exp(-(t - at) * 25), 0); ok = True
    for name, a, want in (('bang at once', bang(0.), (0., None)), ('bang after 0.2 s', bang(.2), (.2, None)), ('wind before it', bang(.6) + .02 * noise * np.clip(t / .6, 0, 1) * (t < .6), (.6, None)), ('two bangs', bang(.1) + bang(.9), (.1, .9)), ('quiet bang', bang(.3, .01), (.3, None)), ('slow swell', .2 * noise * np.minimum(t / .5, 1) * (t < 1), (None, None))):
        m = measure(a.astype(np.float32)); good = (want[0] is None or abs(m['hit'] - want[0]) < .012) and (m['second'] is None) == (want[1] is None) and (want[1] is None or abs(m['second'] - want[1]) < .06); ok &= good; print('ok  ' if good else 'BAD ', name, m)
    a, b = measure(bang(.1, .3).astype(np.float32))['loud'], measure(bang(.1, .15).astype(np.float32))['loud']; ok &= abs(a / b - 2) < .05; print('ALL GOOD' if ok else 'BROKEN'); return not ok


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('files', nargs='*'); p.add_argument('--luau', action='store_true'); p.add_argument('--test', action='store_true'); a = p.parse_args()
    if a.test: sys.exit(test())
    for f in a.files:
        m = measure(load(f)); n = os.path.splitext(os.path.basename(f))[0]
        if m is None: print(f'-- {n}: silent' if a.luau else f'{n:40} silent'); continue
        if a.luau: print(f'\tt(0, {m["hit"]:.3f}, {m["loud"]:.3f}), -- {n}, id after the upload' + (f'. Second blow at {m["second"]} s: len at most {m["second"] - m["hit"] - .05:.2f}' if m['second'] else ''))
        else: print(f'{n[:40]:40} hit {m["hit"]:.3f}  loud {m["loud"]:.3f}  end {m["end"]:.2f}' + (f'  second {m["second"]}' if m['second'] else '') + (f'  silence in front {m["late"]}' if m['late'] > .03 else ''))
