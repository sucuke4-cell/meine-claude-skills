"""rbxfight1 audio: earshot SFX on the hit cues of scene.js (scene time → real time with the same slow-motion window).
No voice, no music (preview of the new Roblox + Blender + three.js workflow). Writes audio/final.wav (stereo 48 kHz)."""
import os, numpy as np, soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
SR, DUR = 48000, 15.0
SLOW0, SLOW1, SLOW = 9.55, 10.6, 0.45


def real(s):  # same as realTime() in scene.js
    if s < SLOW0: return s
    if s < SLOW1: return SLOW0 + (s - SLOW0) / SLOW
    return s + (SLOW1 - SLOW0) / SLOW - (SLOW1 - SLOW0)


CUES = [('dash', 2.25, .6), ('whoosh', 2.45, .5), ('block', 2.6, .8), ('whoosh', 3.15, .5), ('whoosh', 3.72, .45), ('punch', 3.8, .85),
        ('whoosh_big', 4.6, .7), ('kick_hit', 4.85, 1.0), ('body_land', 5.7, .8), ('dash', 7.5, .7), ('punch', 8.02, .75), ('punch', 8.27, .8),
        ('punch', 8.52, .9), ('uppercut', 9.02, 1.0), ('jump', 9.6, .6), ('whoosh_big', 10.38, .7), ('kick_hit', 10.5, 1.0), ('slam', 10.8, 1.0), ('land', 10.95, .55)]
# earshot reports the loudest moment inside each file → start earlier so the peak lands on the hit
PEAK = {'whoosh_big': 0.45, 'uppercut': 0.73, 'punch': 0.15, 'whoosh': 0.1, 'block': 0.05, 'body_land': 0.6, 'jump': 0.15}


def load(name):
    d, sr = sf.read(os.path.join(HERE, 'sfx', name + '.wav'), always_2d=True)
    d = d.mean(axis=1)
    if sr != SR: d = resample_poly(d, SR, sr)
    return d / (np.max(np.abs(d)) or 1.0)


mix = np.zeros(int(DUR * SR))
for name, s, g in CUES:
    x = load(name); i = max(0, int((real(s) - PEAK.get(name, 0)) * SR)); n = min(len(x), len(mix) - i)
    if n > 0: mix[i:i + n] += x[:n] * g * 0.55
fire = np.resize(load('fire'), len(mix)) * 0.08; f = int(0.5 * SR); fire[:f] *= np.linspace(0, 1, f); fire[-f:] *= np.linspace(1, 0, f)
mix += fire
mix *= 0.89 / max(np.max(np.abs(mix)), 1e-6)
os.makedirs(os.path.join(HERE, 'audio'), exist_ok=True)
sf.write(os.path.join(HERE, 'audio', 'final_raw.wav'), np.stack([mix, mix], 1), SR, subtype='PCM_16')
print('cues (real s):', ', '.join(f'{n}@{real(s):.2f}' for n, s, _ in CUES))
