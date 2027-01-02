"""show.py <work> <out.jpg> "style:level[:phone],..." [bg] [seconds]  -> pictures side by side; <work>/tex holds the sheets of ink3d.py"""
import sys, os, json, subprocess, shutil; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../tools/preview')
from strips import shoot, font; from concurrent.futures import ThreadPoolExecutor; import numpy as np; from PIL import Image, ImageDraw
V = 'r=7&yaw=20&pitch=5&at=0,4.1,0'
def one(W, st, lv, ph, t, bg, w=560, h=600, tag=''):
    n = f'{W}/m/{st}_{lv}_{int(ph)}{tag}'; os.makedirs(W + '/m', exist_ok=True); new = st[-1] in 'AB'
    json.dump(dict(name=st, color='#9a3cff', dark='#08000f', phone=ph, blocks=[dict(block='aura' if new else 'rim', style=st, level=lv)]), open(n + '.r', 'w')); shutil.rmtree(n + 'x', 1)
    r = subprocess.run([sys.executable, H + ('/proto.py' if new else '/../../tools/vfx_recipe.py'), n + '.r', n + '.json', '--tex', n + 'x'], capture_output=True, text=True, env={**os.environ, 'SHADOW_TEX': W + '/tex'})
    if r.returncode: sys.exit(r.stderr[-900:] + r.stdout[-300:])
    return shoot(n + '.json', n + 'x', n, t, w, h, V, bg=bg, cyc=1)
if __name__ == '__main__':
    W, out, L = sys.argv[1:4]; bg = sys.argv[4] if len(sys.argv) > 4 else '22,27,40'; t = float(sys.argv[5]) if len(sys.argv) > 5 else 4.
    Q = [q.split(':') for q in L.split(',')]
    with ThreadPoolExecutor(4) as X: P = list(X.map(lambda q: one(W, q[1][0], q[1][1], len(q[1]) > 2, [t], bg, tag=str(q[0]))[0], enumerate(Q)))
    c = min(5, len(P)); Image.fromarray(np.vstack([np.hstack(P[i:i + c] + [np.zeros_like(P[0])] * (c - len(P[i:i + c]))) for i in range(0, len(P), c)])[:, :, ::-1]).save(out, quality=90)
