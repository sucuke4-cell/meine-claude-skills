#!/usr/bin/env python3
"""All seven aura styles side by side in one picture, with a verdict: python3 aura_styles.py <out.jpg> [rare|epic|legendary|mythic|secret|all] [--phone] [--bg 150,190,225 = day] [--tex folder with extra pictures] [--time 1.3] [--color "#ff5ad0"]
all = every level, seven wide and five high. Says which styles look too much alike, which one is burnt out, which one hides the figure and whether a higher level really shows more. --color gives every style the same colour: then only the shape tells them apart.
One level about 3 s, all about 12 s."""
import argparse, itertools, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from strips import shoot, numbers, empty_picture, font, H
STY = dict(fire=('#ff7a18', '#3a0800'), shadow=('#9a3cff', '#08000f'), tendrils=('#9a3cff', '#08000f'), storm=('#ffc21a', '#5a3000'), star=('#7a5cff', '#0a0626'), frost=('#5cc4ff', '#0a2a5a'), holy=('#ffcf52', '#6a4300')); LEV = ['rare', 'epic', 'legendary', 'mythic', 'secret']
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('out'); a.add_argument('level', nargs='?', default='legendary', choices=LEV + ['all']); a.add_argument('--phone', action='store_true'); a.add_argument('--tex'); a.add_argument('--time', type=float, default=1.3); a.add_argument('--color'); a.add_argument('--bg', default='22,27,40'); a = a.parse_args()
D = tempfile.mkdtemp(); L = LEV if a.level == 'all' else [a.level]; w, h = (300, 345) if len(L) > 1 else (400, 460); view = 'r=5.4&yaw=20&pitch=5&at=0,3.5,0'; bg = a.bg
def one(q):
    l, s = q; c, d = STY[s]; f = f'{D}/{l}_{s}'; x = f'{D}/tex_{l}_{s}'; shutil.copytree(a.tex, x) if a.tex else os.makedirs(x)
    json.dump(dict(name=s, color=a.color or c, dark=d, phone=a.phone, blocks=[dict(block='rim', style=s, level=l)]), open(f + '.r', 'w')); r = subprocess.run([sys.executable, H + '/../vfx_recipe.py', f + '.r', f + '.json', '--tex', x], capture_output=True, text=True)
    if r.returncode: sys.exit(f'{s}: {(r.stdout + r.stderr)[-200:]}')
    T = [a.time - .35, a.time, a.time + .35]; return q, shoot(f + '.json', x, f, T, w, h, view, bg=bg, cyc=1), f + '.json', x
try:
    with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as W: R = list(W.map(one, itertools.product(L, STY)))
    E = json.load(open(R[0][2])); drop = {i for i, v in E['inst'].items() if v['cls'] in ('ParticleEmitter', 'Beam', 'Trail', 'PointLight')}; E['inst'] = {i: v for i, v in E['inst'].items() if i not in drop}; json.dump(E, open(D + '/e.json', 'w')); em = shoot(D + '/e.json', R[0][3], D + '/e', [1], w, h, view, bg=bg, cyc=1)[0].astype(int)
finally: shutil.rmtree(D, ignore_errors=True)
body = (np.abs(em - np.array([99, 84, 78])).max(2) < 45).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(body); body = lab == (1 + st[1:, 4].argmax()) if n > 1 else body > 0
num, look = {}, {}
for q, P, *_ in R: x = np.mean([numbers(p, em) for p in P], 0); num[q] = (x[0], x[1], float(np.mean([(np.abs(p.astype(int) - em).max(2) > 40)[body].mean() for p in P]))); look[q] = np.mean([cv2.GaussianBlur((np.abs(p.astype(int) - em).max(2) / 255).astype(np.float32), (0, 0), 3) for p in P], 0)
B = Image.new('RGB', ((7 if len(L) > 1 else 4) * (w + 4), (len(L) if len(L) > 1 else 2) * (h + 34)), (12, 16, 32)); d = ImageDraw.Draw(B); C = 7 if len(L) > 1 else 4; say = []
for i, (q, P, *_) in enumerate(R):
    x, y = i % C * (w + 4), i // C * (h + 34); c, wh, hid = num[q]; bad = [t for t, b in (('burnt out', wh > .05), ('hides the figure', hid > .35), ('hardly there', c < .02)) if b]; B.paste(Image.fromarray(P[1][:, :, ::-1]), (x, y)); d.text((x + w // 2, y + h + 4), f"{q[1]}{' ' + q[0] if len(L) > 1 else ''}  {c:.0%}", font=font(18), fill=(255, 130, 110) if bad else (255, 255, 255), anchor='ma'); say += [f'{q[0]} {q[1]}: {b}' for b in bad]
for l in L:
    for s, t in itertools.combinations(STY, 2):
        u, v = look[l, s].ravel(), look[l, t].ravel(); r = float(np.corrcoef(u, v)[0, 1])
        if r > .93: say.append(f'{l}: {s} and {t} have nearly the same shape ({r:.2f}), only the colour tells them apart')
for s in STY:
    for l, m in zip(L, L[1:]):
        if num[m, s][0] < num[l, s][0] * 1.02: say.append(f'{s}: {m} shows no more than {l} ({num[l, s][0]:.0%} -> {num[m, s][0]:.0%})')
B.save(a.out, quality=88); print(f'{a.out}  {len(R)} auras, phone: {a.phone}'); print(*(say or ['no complaints']), sep='\n')
