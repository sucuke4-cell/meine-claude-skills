#!/usr/bin/env python3
"""Auras from the front, the side and from BEHIND (the player sees his own figure from behind): python3 aura_sides.py <out.jpg> style:level[:phone] ... [--bg 150,190,225 = day] [--time 4.3] [--color "#ff5ad0"]
Every aura is one row. A picture that leans with Rotation only points the wrong way from behind: use Orientation 2 and lie(direction) in vfx_recipe.py."""
import sys, os, json, subprocess, tempfile, shutil; from concurrent.futures import ThreadPoolExecutor
import numpy as np; from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from strips import shoot, font, H
COL = dict(fire=('#ff7a18', '#3a0800'), storm=('#ffc21a', '#5a3000'), star=('#7a5cff', '#0a0626'), frost=('#5cc4ff', '#0a2a5a'), holy=('#ffcf52', '#6a4300'))
A = sys.argv[1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d; bg, T, col = opt('--bg', '22,27,40'), float(opt('--time', 4.3)), opt('--color', None); out = A[0]; L = [a.split(':') for a in A[1:] if ':' in a]; D = tempfile.mkdtemp(); w, h = 460, 500
def one(q):
    a, y = q; s, l = a[:2]; c, d = COL.get(s, ('#9a3cff', '#08000f')); f = f"{D}/{'_'.join(a)}_{y}"; json.dump(dict(name=s, color=col or c, dark=d, phone=len(a) > 2, blocks=[dict(block='rim', style=s, level=l)]), open(f + '.r', 'w'))
    r = subprocess.run([sys.executable, H + '/../vfx_recipe.py', f + '.r', f + '.json', '--tex', f + 'x'], capture_output=True, text=True); r.returncode and sys.exit((r.stdout + r.stderr)[-500:]); m = json.load(open(f + '.json'))
    for v in m['inst'].values():   # a person instead of a grey doll
        p = v['props']
        if v['cls'] == 'Part' and p.get('Transparency', 0) < .5: p['Color3uint8'] = [.86, .66, .52] if p['Name'] == 'Head' else [.11, .12, .16] if 'Leg' in p['Name'] else [.17, .20, .28]; p['size'] = [1.25] * 3 if p['Name'] == 'Head' else p['size']
    json.dump(m, open(f + '.json', 'w')); return shoot(f + '.json', f + 'x', f + 'p', [T], w, h, f'r=7.4&yaw={y}&pitch=6&at=0,4.5,0&studio=1', bg=bg, cyc=1)[0]
try:
    with ThreadPoolExecutor(4) as X: P = list(X.map(one, [(a, y) for a in L for y in (20, 100, 200)]))
finally: shutil.rmtree(D, ignore_errors=True)
B = Image.new('RGB', (3 * w, len(L) * (h + 40)), (12, 16, 32)); d = ImageDraw.Draw(B)
for i, p in enumerate(P): x, y = i % 3 * w, i // 3 * (h + 40); B.paste(Image.fromarray(p[:, :, ::-1]), (x, y)); d.text((x + w // 2, y + h + 6), ' '.join(L[i // 3]) + '  ' + ('front', 'side', 'behind')[i % 3], font=font(22), fill='white', anchor='ma')
B.save(out, quality=90); print(out, len(L), 'auras')
