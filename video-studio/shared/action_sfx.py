#!/usr/bin/env python3
"""Sound for a fight without words. action_sfx.py frames_dir fps events.json sfx_dir out.mp4 [--at second]
events.json: {"bed":["fogair",0.35], "duck":[[from,to,gain],...], "events":[[second,"hit|big|block|whoosh|slow|throw|land|crash|dust|cloth|sparkle|step", gain], ...]}
One word = a stack of layers with their own delay, so every hit sounds like whoosh + body + low boom. No two hits are the same (pitch changes)."""
import json, subprocess, sys, numpy as np, glob, os, tempfile, wave
SR = 48000
STACK = { 'hit': [('swing', -.13, .55, 1.15), ('punch', 0, 1.3, 1), ('boom', 0, .35, 1.4)], 'big': [('swing', -.16, .8, .85), ('punch', 0, 1.6, .85), ('punch', .012, .9, .6), ('boom', 0, 1.5, .9), ('bits', .30, .35, 1)],
  'block': [('swing', -.12, .6, 1), ('stomp', 0, .9, 1.5), ('punch', 0, .7, 1.4), ('boom', 0, .4, 1.5)], 'whoosh': [('swing', -.05, .75, 1)], 'slow': [('slow', 0, .8, 1)], 'throw': [('swing', 0, .6, .7)], 'land': [('stomp', 0, .9, .9), ('cloth', .02, .4, 1)], 'crash': [('crash', 0, 1.4, 1), ('boom', 0, .8, 1.1), ('bits', .40, .6, 1)],
  'dust': [('bits', 0, .5, .8)], 'cloth': [('cloth', 0, .5, 1)], 'fire': [('fire', 0, .7, 1), ('boom', .02, .35, 1.2)], 'rise': [('rise', 0, .8, 1)], 'stir': [('stir', 0, .4, 1)], 'sparkle': [('sparkle', 0, .35, 1)], 'step': [('stomp', 0, .30, 1.3)],
  'splash': [('splash', 0, 1.3, .8), ('boom', 0, .4, 1.2)], 'cheer': [('cheer', 0, .6, 1)], 'gull': [('gull', 0, .35, 1)], 'waves': [('waves', 0, .5, 1)], 'slide': [('snowstep', i * .06, .35, .8) for i in range(9)], 'powder': [('powder', 0, 1.0, .5), ('snowstep', .03, .6, .6), ('stomp', 0, .7, .7)], 'pace': [('snowstep', 0, .6, .9)] }
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, 'f4').copy(); m = np.abs(x).max() or 1; x /= m; i = np.argmax(np.abs(x) > .06); return x[max(0, i - 60):]
def main():
    fr, fps, ev, sd, out = sys.argv[1:6]; fps = float(fps); E = json.load(open(ev)); n = len(glob.glob(f'{fr}/f*.jpg')); T = n / fps; mix = np.zeros((int(T * SR) + SR, 2), 'f4'); C = {}; get = lambda k: C.setdefault(k, load(f'{sd}/{k}.wav')); rng = np.random.default_rng(4)
    for t, kind, g in E['events']:
        for name, d, v, sp in STACK[kind]:
            x = get(name); sp *= rng.uniform(.93, 1.08); x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x); k = min(len(x), 2400); x[-k:] *= np.linspace(1, 0, k); a = int((t + d) * SR)
            if a < 0: x = x[-a:]; a = 0
            x = x[:max(0, len(mix) - a)]; pan = rng.uniform(-.25, .25); mix[a:a + len(x), 0] += x * g * v * (1 - pan) * .5; mix[a:a + len(x), 1] += x * g * v * (1 + pan) * .5
    if E.get('bed'): b = get(E['bed'][0]); b = np.tile(b, int(len(mix) / len(b)) + 1)[:len(mix)]; mix += (b * E['bed'][1] * .5)[:, None]
    tt = np.arange(len(mix)) / SR
    for a, b, g in E.get('duck', []): mix *= (1 - (1 - g) * np.clip(np.minimum((tt - a) / .08, (b - tt) / .03), 0, 1))[:, None]
    mix = np.tanh(mix[:int(T * SR)] * 1.1) * .74; mix[-4800:] *= np.linspace(1, 0, 4800)[:, None]; w = tempfile.mktemp('.wav')
    with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', f'{fr}/f%05d.jpg', '-i', w, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(w); print(out, f'{T:.2f}s', len(E['events']), 'events')
main()
