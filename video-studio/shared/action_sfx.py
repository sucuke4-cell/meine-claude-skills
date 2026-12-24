#!/usr/bin/env python3
"""Sound for a fight without words. action_sfx.py frames_dir fps events.json sfx_dir out.mp4 [--at second]
events.json: {"bed":["fogair",0.35], "duck":[[from,to,gain],...], "events":[[second,"hit|big|block|whoosh|slow|throw|land|crash|dust|cloth|sparkle|step", gain], ...]}
One word = a stack of layers with their own delay, so every hit sounds like whoosh + body + low boom. No two hits are the same (pitch changes, and body_1.wav, body_2.wav ... take turns).
Layers marked RICH come on top when the folder has them; swing/charge/swell are placed by their LOUDEST moment, everything else by its start.
The bed steps back under hits, a big hit gets a short hole before it, the mix ends at about -16 LUFS."""
import json, subprocess, sys, numpy as np, glob, os, tempfile, wave
SR = 48000
STACK = { 'hit': [('swing', -.13, .55, 1.15), ('punch', 0, 1.3, 1), ('boom', 0, .35, 1.4)], 'big': [('swing', -.16, .8, .85), ('punch', 0, 1.6, .85), ('punch', .012, .9, .6), ('boom', 0, 1.5, .9), ('bits', .30, .35, 1)],
  'block': [('swing', -.12, .6, 1), ('stomp', 0, .9, 1.5), ('punch', 0, .7, 1.4), ('boom', 0, .4, 1.5)], 'whoosh': [('swing', -.05, .75, 1)], 'slow': [('slow', 0, .8, 1)], 'throw': [('swing', 0, .6, .7)], 'land': [('stomp', 0, .9, .9), ('cloth', .02, .4, 1)], 'crash': [('crash', 0, 1.4, 1), ('boom', 0, .8, 1.1), ('bits', .40, .6, 1)],
  'dust': [('bits', 0, .5, .8)], 'cloth': [('cloth', 0, .5, 1)], 'fire': [('fire', 0, .7, 1), ('boom', .02, .35, 1.2)], 'rise': [('rise', 0, .8, 1)], 'stir': [('stir', 0, .4, 1)], 'sparkle': [('sparkle', 0, .35, 1)], 'step': [('stomp', 0, .30, 1.3)],
  'splash': [('splash', 0, 1.3, .8), ('boom', 0, .4, 1.2)], 'cheer': [('cheer', 0, .6, 1)], 'gull': [('gull', 0, .35, 1)], 'waves': [('waves', 0, .5, 1)], 'slide': [('snowstep', i * .06, .35, .8) for i in range(9)], 'powder': [('powder', 0, 1.0, .5), ('snowstep', .03, .6, .6), ('stomp', 0, .7, .7)], 'pace': [('snowstep', 0, .6, .9)] }
RICH = { 'hit': [('body', 0, .95, 1), ('snap', 0, .42, 1)], 'big': [('swingbig', -.05, .8, 1), ('body', 0, 1.1, .85), ('snap', 0, .5, .9), ('blast', 0, .95, 1), ('sub', 0, .8, 1), ('rocks', .05, .45, 1)], 'block': [('snap', 0, .5, 1.1), ('body', 0, .7, 1.2)],
  'land': [('body', 0, .7, .8), ('boom', 0, .35, 1.1), ('poof', .02, .25, .8)], 'throw': [('swingbig', .10, .7, .95)], 'crash': [('rocks', 0, .6, 1.1), ('body', 0, .6, .8)], 'fire': [('fire', 0, .5, .8)], 'rise': [('charge', .75, .55, 1)], 'dust': [('poof', 0, .3, .7)], 'splash': [('sub', 0, .4, 1.2)] }
TAIL = {'blast': .55, 'sub': .5, 'rocks': .5, 'boom': .35}   # long recordings die away fast, so the next sound (the landing!) is heard
PEAK = {'swing', 'swingbig', 'charge', 'swell'}   # placed by their loudest moment (synth folder: swing.wav keeps its old place)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, 'f4').copy(); m = np.abs(x).max() or 1; x /= m; i = np.argmax(np.abs(x) > .06); return x[max(0, i - 60):]
def lufs(m):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=m.astype('<f4').tobytes(), capture_output=True).stderr.decode(); return float(p.split('I:')[-1].split('LUFS')[0])
def loudest(x): n = 960; e = [float((x[i:i + n] ** 2).mean()) for i in range(0, max(1, len(x) - n), n)]; return (int(np.argmax(e)) * n + n // 2) if e else 0
def main():
    fr, fps, ev, sd, out = sys.argv[1:6]; fps = float(fps); E = json.load(open(ev)); n = len(glob.glob(f'{fr}/f*.jpg')); T = n / fps; mix = np.zeros((int(T * SR) + SR, 2), 'f4'); C = {}; turn = {}; last = -1; rng = np.random.default_rng(4)
    files = lambda k: sorted(glob.glob(f'{sd}/{k}_[0-9]*.wav')) or [f for f in [f'{sd}/{k}.wav'] if os.path.exists(f)]; rich = bool(glob.glob(f'{sd}/body_[0-9]*.wav'))
    def get(k):
        F = files(k)
        if not F: return None, False
        i = turn[k] = (turn.get(k, -1) + 1) % len(F)
        if F[i] not in C: C[F[i]] = load(F[i])
        return C[F[i]], F[i][-5].isdigit()
    for t, kind, g in sorted(E['events'], key=lambda e: e[0]):
        if rich and kind in ('hit', 'big', 'block', 'land', 'crash', 'splash') and t > last + .09:   # a new impact pushes the tails of the older ones down, so none drowns
            last = t; a = max(0, int((t - .05) * SR)); r = min(1200, len(mix) - a); mix[a:a + r] *= np.linspace(1, .35, r)[:, None]; mix[a + r:] *= .35
        for name, d, v, sp in STACK[kind] + (RICH.get(kind, []) if rich else []):
            x, real = get(name)
            if x is None: continue
            sp *= rng.uniform(.93, 1.08); x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x); k = min(len(x), 2400); x[-k:] *= np.linspace(1, 0, k); x = x * np.exp(-np.arange(len(x)) / SR / TAIL[name]) if real and name in TAIL else x; a = int((t + d) * SR)
            if real and name in PEAK: a = int((t + (d if name in ('charge', 'swell', 'swingbig') else -.035 if kind in ('hit', 'big', 'block') else .06)) * SR) - loudest(x)
            if a < 0: x = x[-a:]; a = 0
            if rich: x = x * {'hit': .55, 'block': .5, 'whoosh': .6, 'throw': .6, 'big': 1.25}.get(kind, .8)   # small hits stay clearly under the big one
            x = x[:max(0, len(mix) - a)]; pan = rng.uniform(-.25, .25); mix[a:a + len(x), 0] += x * g * v * (1 - pan) * .5; mix[a:a + len(x), 1] += x * g * v * (1 + pan) * .5
    tt = np.arange(len(mix)) / SR
    if rich:   # hole of 60 ms before a big hit: the ear gets a contrast, the hit feels bigger
        for t, kind, g in E['events']:
            if kind == 'big': mix *= (1 - .8 * np.clip(np.minimum((tt - t + .075) / .03, (t - .004 - tt) / .004), 0, 1))[:, None]
    if E.get('bed'):
        b, _ = get(E['bed'][0]); b = np.tile(b, int(len(mix) / len(b)) + 1)[:len(mix)]; w = np.sqrt(np.convolve(mix[::48].mean(1) ** 2, np.ones(120) / 120, 'same')); w = np.interp(np.arange(len(mix)), np.arange(len(w)) * 48, w); mix += (b * E['bed'][1] * .5 / (1 + 5 * w))[:, None]
    for a, b, g in E.get('duck', []): mix *= (1 - (1 - g) * np.clip(np.minimum((tt - a) / .08, (b - tt) / .03), 0, 1))[:, None]
    mix = mix[:int(T * SR)]
    if rich:   # throw away the inaudible rumble under 32 Hz (it would make everything flutter), then one fixed gain to the wanted loudness
        f = np.fft.rfft(mix, axis=0); q = np.fft.rfftfreq(len(mix), 1 / SR); mix = np.fft.irfft(f * (1 / (1 + (32 / np.maximum(q, .1)) ** 8) ** .5)[:, None], len(mix), axis=0).astype('f4'); mix *= .9 / (np.abs(mix).max() + 1e-6); want = E.get('lufs', -16); g = 1.
        for _ in range(4): i = lufs(np.tanh(mix * g) * .78); g *= 10 ** ((want - i) / 20); g = min(g, 2.6)
        mix = np.tanh(mix * g) * .78
    else: mix = np.tanh(mix * 1.1) * .74
    mix[-4800:] *= np.linspace(1, 0, 4800)[:, None]; w = tempfile.mktemp('.wav')
    with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', f'{fr}/f%05d.jpg', '-i', w, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(w); print(out, f'{T:.2f}s', len(E['events']), 'events')
main()
