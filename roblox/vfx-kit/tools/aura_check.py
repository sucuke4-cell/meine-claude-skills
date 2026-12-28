#!/usr/bin/env python3
"""aura_check.py <model.json> <texture folder> [sheet.jpg] [--at 0,2.9,0 --r 4.4]: is an aura too bright, does it hide the figure, is it too heavy for a phone?
Films the model in the Studio-like view (studio=1, tuned on real Studio pictures) at night and by day, front and back, and measures against the same picture without particles:
  white     share of the lit area that is burnt to white (above 12 % at night = glaring; colour is gone)
  figure    share of the body that the effect paints over (above 30 % = the player cannot be seen)
  seen      size of the lit area against the body (below .13 = nobody notices it, a rare one may be small, .15 to .3, a secret one .7 to 1; above 4 = it hides the neighbours)
  by day    how much of the aura is left on a bright background (below 45 % = only works at night: give it a dark or covering layer)
  alive     particles at the same time (phone: 150 and less per player; PC 350)
The numbers find mistakes, they do not make beauty: open the sheet."""
import json, subprocess, sys, os, tempfile, numpy as np
from PIL import Image
A = sys.argv[1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d; m, tx = A[:2]; sheet = A[2] if len(A) > 2 and not A[2].startswith('--') else ''; at, r = opt('--at', '0,2.9,0'), opt('--r', '4.4'); here = os.path.dirname(os.path.abspath(__file__)); tmp = tempfile.mkdtemp(); T = '.9,1.4,2.1,2.7'; bgs = dict(night='22,27,40', day='150,185,215')
def shot(tag, q): return subprocess.Popen(['node', f'{here}/preview/play.mjs', m, tx, f'{tmp}/{tag}', f'studio=1&w=360&h=400&r={r}&at={at}&pitch=6&floory=0&{q}', T], stdout=subprocess.DEVNULL)
load = lambda tag: np.stack([np.asarray(Image.open(f'{tmp}/{tag}/f000{k}.jpg').convert('RGB'), float) / 255 for k in range(4)])
jobs = [shot(f'{b}{y}{h}', f'bg={c}&yaw={y}' + ('&hide=.' if h else '')) for b, c in bgs.items() for y in (20, 200) for h in (0, 1)]; [j.wait() for j in jobs]; f = lambda b, y: (load(f'{b}{y}0'), load(f'{b}{y}1'))
# the body = what differs between two pictures without particles, with and without the figure
subprocess.run(['node', f'{here}/preview/play.mjs', m, tx, f'{tmp}/none', f'studio=1&w=360&h=400&r={r}&at={at}&pitch=6&floory=0&bg={bgs["night"]}&yaw=20&hide=.&parts=0', T], stdout=subprocess.DEVNULL); out = {}
for b in bgs:
    on, off = f(b, 20); body = np.abs(load('night201') - load('none')).max(-1) > .06; d = np.abs(on - off).max(-1); lit = d > .10; around = lit & ~body; out[b] = dict(white=((on.min(-1) > .93) & (off.min(-1) < .9) & lit).sum() / max(1, lit.sum()), figure=(lit & body).sum() / max(1, body.sum()), seen=around.sum() / max(1, body.sum()), strength=d[around].mean() if around.any() else 0)
E = [v['props'] for v in json.load(open(m))['inst'].values() if v['cls'] == 'ParticleEmitter' and v['props'].get('Enabled') is not False]; alive = sum(min(400, p['Rate']) * sum(p['Lifetime']) / 2 for p in E); n, d = out['night'], out['day']; keep = d['seen'] * d['strength'] / max(1e-6, n['seen'] * n['strength']); W = []
if n['white'] > .12: W.append('glaring: lower LightEmission of the big layers to .3, fewer particles, darker colour; do NOT only lower Brightness')
if n['figure'] > .30: W.append('figure hidden: ZOffset -2 for the big layers, only thin things in front')
if n['seen'] < .13: W.append('hardly seen: more or bigger pieces')
if n['seen'] > 4: W.append('very wide: smaller pieces')
if keep < .45: W.append('weak by day: add a covering layer (LightEmission below .3) or a dark one')
if alive > 350: W.append('heavy even for a PC')
print(f"{os.path.basename(m)}: white {n['white'] * 100:.0f} %, figure {n['figure'] * 100:.0f} %, seen {n['seen']:.2f}, by day {keep * 100:.0f} %, alive {alive:.0f}{' (phone ok)' if alive <= 150 else ''}" + (''.join('\n   FIX ' + w for w in W) or '  -> ok'))
if sheet: Image.fromarray((np.concatenate([np.concatenate([load('night200')[1], load('night2000')[2]], 1), np.concatenate([load('day200')[1], load('day2000')[2]], 1)], 1) * 255).astype(np.uint8)).save(sheet, quality=92)
